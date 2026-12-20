import ast
import json
import os
import selectors
import subprocess
import sys
import time
from io import StringIO
from tempfile import TemporaryDirectory
from uuid import uuid4

from app.content import SOURCE_LIMIT, STDIN_LIMIT, load_catalog

from .sandbox import START, TESTS_PASSED, TIMED_OUT

IMAGE = "cs-academy-runner:p0"
WALL_TIMEOUT = 10
OUTPUT_LIMIT = 16 * 1024


def command(name):
    return [
        "docker", "run", "--rm", "--name", name, "--pull", "never", "-i",
        "--network", "none", "--user", "65532:65532", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges", "--pids-limit", "32",
        "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777",
        "--memory", "128m", "--memory-swap", "128m", "--cpus", "0.5",
        "--log-driver", "none", IMAGE,
    ]


def unavailable(message):
    return {"status": "unavailable", "stdout": "", "stderr": message, "truncated": False}


def collect(process, data, deadline):
    output = {"stdout": bytearray(), "stderr": bytearray()}
    truncated = False
    pending = memoryview(data)
    with selectors.DefaultSelector() as selector:
        for name in ("stdin", "stdout", "stderr"):
            stream = getattr(process, name)
            os.set_blocking(stream.fileno(), False)
            selector.register(stream, selectors.EVENT_WRITE if name == "stdin"
                              else selectors.EVENT_READ, name)
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return output, truncated, True
            for key, _ in selector.select(remaining):
                fd, name = key.fd, key.data
                if name == "stdin":
                    try:
                        pending = pending[os.write(fd, pending):]
                    except BlockingIOError:
                        continue
                    except BrokenPipeError:
                        pending = pending[len(pending):]
                    if not pending:
                        selector.unregister(fd)
                        key.fileobj.close()
                    continue

                try:
                    chunk = os.read(fd, 8192)
                except BlockingIOError:
                    continue
                if chunk:
                    room = OUTPUT_LIMIT - len(output[name])
                    truncated |= len(chunk) > room
                    output[name].extend(chunk[:room])
                else:
                    selector.unregister(fd)
        try:
            process.wait(timeout=max(0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            return output, truncated, True
    return output, truncated, False


def docker_endpoint():
    context = os.environ.get("DOCKER_CONTEXT")
    endpoint = os.environ.get("DOCKER_HOST") if not context else None
    if not endpoint:
        arguments = ["docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"]
        if context:
            arguments.extend(["--", context])
        result = subprocess.run(arguments, capture_output=True, text=True, timeout=2, check=True)
        endpoint = result.stdout.strip()
    if not endpoint.startswith("unix:///") or "\n" in endpoint:
        raise ValueError("The runner requires a local Unix Docker socket.")
    return endpoint


def cleanup(name, environment):
    try:
        subprocess.run(["docker", "rm", "-f", name], env=environment,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=3, check=False)
    except (OSError, subprocess.TimeoutExpired):
        pass


def run_container(payload, environment):
    name = f"cs-academy-{uuid4().hex}"
    deadline = time.monotonic() + WALL_TIMEOUT
    try:
        process = subprocess.Popen(command(name), env=environment, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError:
        return unavailable("Docker CLI could not start. Install Docker and start its engine.")

    with process:
        timed_out = True
        try:
            output, truncated, timed_out = collect(
                process, json.dumps(payload, ensure_ascii=False).encode("utf-8"), deadline,
            )
        except OSError:
            return unavailable("Docker I/O failed. Check that the Docker engine is ready.")
        finally:
            if timed_out:
                if process.poll() is None:
                    process.kill()
                cleanup(name, environment)

    stdout = output["stdout"].decode("utf-8", "replace")
    stderr = output["stderr"].decode("utf-8", "replace")
    startup, marker, stderr_after = stderr.partition(START + "\n")
    if not marker:
        if "no such image" in stderr.lower() or "unable to find image" in stderr.lower():
            return unavailable("Runner image is missing. Run make runner-image.")
        return unavailable("Docker did not start the runner. Check the engine and make runner-image.")

    if timed_out or process.returncode == TIMED_OUT:
        status = "timeout"
    else:
        success = TESTS_PASSED if payload.get("test_body") else 0
        status = "passed" if process.returncode == success else "failed"
    return {"status": status, "stdout": stdout, "stderr": startup + stderr_after,
            "truncated": truncated}


def with_setup(source, setup):
    setup = f"{setup.rstrip()}\n\n"
    try:
        module = ast.parse(source)
    except (SyntaxError, RecursionError):
        return setup + source

    first = 1 if ast.get_docstring(module, clean=False) is not None else 0
    last = first
    for statement in module.body[first:]:
        if not isinstance(statement, ast.ImportFrom) or statement.module != "__future__" or statement.level:
            break
        last += 1
    if last == first:
        return setup + source

    lines = StringIO(source, newline="").readlines()
    future = module.body[last - 1]
    end_line = future.end_lineno
    # AST columns count UTF-8 bytes. A semicolon can join the import and the next statement.
    after_import = lines[end_line - 1].encode("utf-8")[future.end_col_offset:].lstrip()
    while end_line < len(lines) and after_import.removeprefix(b";").lstrip().startswith(b"\\"):
        end_line += 1
        after_import = lines[end_line - 1].encode("utf-8").lstrip()
    if last < len(module.body) and module.body[last].lineno == end_line:
        statement = module.body[last]
        line = lines[end_line - 1].encode("utf-8")
        column = statement.col_offset
        lines[end_line - 1:end_line] = [line[:column].decode() + "\n", line[column:].decode()]
    prefix = "".join(lines[:end_line])
    if not prefix.endswith(("\n", "\r")):
        prefix += "\n"
    return prefix + setup + "".join(lines[end_line:])


def execute(problem_id, source, stdin=None):
    if not isinstance(problem_id, str):
        raise ValueError("Unknown problem")
    problems = load_catalog(only=problem_id.partition("/")[0]).problems
    if problem_id not in problems:
        raise ValueError("Unknown problem")
    if not isinstance(source, str) or len(source.encode("utf-8")) > SOURCE_LIMIT:
        raise ValueError("Invalid source")
    return run_payload(payload_for(problems[problem_id], source, stdin))


def execute_inline(source, test_body=None, stdin=None):
    if not isinstance(source, str) or len(source.encode("utf-8")) > SOURCE_LIMIT:
        raise ValueError("Invalid source")
    if test_body is not None:
        if not isinstance(test_body, str) or not test_body.strip() or len(test_body.encode("utf-8")) > SOURCE_LIMIT:
            raise ValueError("Invalid test suite")
        return run_payload({
            "source": source, "stdin": "",
            "test_body": test_body, "test_class": "", "module": "",
        })
    raw_stdin = "" if stdin is None else stdin
    if not isinstance(raw_stdin, str) or len(raw_stdin.encode("utf-8")) > STDIN_LIMIT:
        raise ValueError("Invalid stdin")
    return run_payload({"source": source, "stdin": raw_stdin})


def payload_for(problem, source, stdin=None):
    tests = stdin is None
    if tests and not problem.test_body:
        raise ValueError("This problem has no test suite")
    if not tests and (not isinstance(stdin, str) or len(stdin.encode("utf-8")) > STDIN_LIMIT):
        raise ValueError("Invalid stdin")

    payload = {"source": with_setup(source, problem.setup) if problem.setup else source,
               "stdin": stdin if not tests else ""}
    if tests:
        payload.update(test_body=problem.test_body, test_class=problem.test_class,
                       module=problem.module)
    return payload


def run_payload(payload):
    try:
        endpoint = docker_endpoint()
    except ValueError as error:
        return unavailable(str(error))
    except (OSError, subprocess.SubprocessError):
        return unavailable("Docker CLI or context is unavailable. Check the local Docker engine.")
    with TemporaryDirectory(prefix="academy-docker-") as config:
        # Docker client proxy settings are injected into containers as environment variables.
        environment = {"PATH": os.environ.get("PATH", os.defpath), "DOCKER_HOST": endpoint,
                       "DOCKER_CONFIG": config}
        return run_container(payload, environment)


def main():
    request = json.loads(sys.stdin.buffer.read(6 * (SOURCE_LIMIT + STDIN_LIMIT) + 1024))
    if not isinstance(request, dict):
        raise ValueError("Invalid runner request")
    if request.get("inline") is True:
        allowed = ({"inline", "source"}, {"inline", "source", "test_body"}, {"inline", "source", "stdin"})
        if set(request) not in allowed:
            raise ValueError("Invalid inline runner request")
        result = execute_inline(request["source"], test_body=request.get("test_body"),
                                stdin=request.get("stdin"))
        print(json.dumps(result, ensure_ascii=True))
        return
    if set(request) not in ({"problem_id", "source"}, {"problem_id", "source", "stdin"}):
        raise ValueError("Invalid runner request")
    if "stdin" in request and not isinstance(request["stdin"], str):
        raise ValueError("Invalid stdin")
    print(json.dumps(execute(**request), ensure_ascii=True))


if __name__ == "__main__":
    main()
