import json
import os
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory

from app.content import ROOT
from runner.host import OUTPUT_LIMIT, payload_for
from runner.sandbox import START, TESTS_PASSED, TIMED_OUT

from .http_support import try_source
from .support import LISTS

SANDBOX = ROOT / "runner" / "sandbox.py"


def worker_count():
    try:
        chosen = int(os.environ.get("CS_ACADEMY_TEST_WORKERS", ""))
    except ValueError:
        chosen = 0
    if chosen > 0:
        return chosen
    cpus = os.cpu_count() or 2
    return min(4, cpus) if running_in_ci() else max(1, min(3, cpus // 3))


def running_in_ci():
    return os.environ.get("CI", "").lower() in ("1", "true", "yes")


WORKERS = worker_count()


def parallel(function, jobs):
    with ThreadPoolExecutor(WORKERS) as pool:
        return list(pool.map(lambda job: function(*job), jobs))


def run_local(payload):
    with TemporaryDirectory(prefix="academy-local-") as work:
        env = {"PATH": os.environ.get("PATH", os.defpath), "CS_ACADEMY_SANDBOX_DIR": work,
               "HOME": work, "TMPDIR": work}
        process = subprocess.Popen([sys.executable, "-I", "-B", str(SANDBOX)], cwd=work, env=env,
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, start_new_session=True)
        try:
            out, err = process.communicate(_json(payload), timeout=20)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.communicate()
            return {"status": "timeout", "stdout": "", "stderr": "", "truncated": False}
    done = subprocess.CompletedProcess(process.args, process.returncode, out, err)
    stdout = done.stdout.decode("utf-8", "replace")
    stderr = done.stderr.decode("utf-8", "replace").replace(START + "\n", "", 1)
    if done.returncode == TIMED_OUT:
        status = "timeout"
    else:
        success = TESTS_PASSED if payload.get("test_body") else 0
        status = "passed" if done.returncode == success else "failed"
    return {"status": status, "stdout": stdout[:OUTPUT_LIMIT], "stderr": stderr[:OUTPUT_LIMIT],
            "truncated": len(stdout) > OUTPUT_LIMIT}


def _json(payload):
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


def output_jobs(catalog, units):
    for uid in units:
        for key in catalog.play[uid]:
            step = catalog.steps[key]
            if step["type"] == "predict":
                yield key, step["code"], step["choices"][step["answer"]]["text"].rstrip()
            elif step["type"] == "parsons":
                yield key, "\n".join(step["lines"]), step["expected_stdout"].rstrip()


def check_outputs(case, jobs, results):
    for (key, _, expected), result in zip(jobs, results, strict=True):
        with case.subTest(step=key):
            if key == f"{LISTS}/st05":
                case.assertEqual(result["status"], "failed", result)
                case.assertEqual(result["stderr"].splitlines()[-1], expected)
                continue
            if key == f"{LISTS}/st12":
                case.assertEqual(expected, "0 1 2 (on three lines)")
                expected = "0\n1\n2"
            case.assertEqual(result["status"], "passed", result)
            case.assertEqual(result["stdout"].rstrip(), expected)


def journey_runs(catalog, units):
    for uid in units:
        attempt = 0
        for key in catalog.play[uid]:
            kind = catalog.steps[key]["type"]
            problem = catalog.problems.get(key)
            if kind == "try" and uid != LISTS:
                source, stdin = try_source(uid, {"starter": problem.starter}, attempt)
                yield key, source, stdin, catalog.steps[key]["check"]["stdout_line"]
                attempt += 1
            elif kind in ("fix", "code"):
                yield key, problem.starter, None, "failed"
                yield key, problem.solution, None, "passed"
            elif kind == "boss":
                for idx, _ in enumerate(catalog.steps[key].get("plus", ())):
                    plus_key = f"{key}/plus-{idx}"
                    plus_prob = catalog.problems[plus_key]
                    if plus_prob.solution:
                        yield plus_key, plus_prob.starter, None, "failed"
                        yield plus_key, plus_prob.solution, None, "passed"


def check_journey(case, runs, results):
    for (key, _, stdin, expected), result in zip(runs, results, strict=True):
        with case.subTest(step=key, expected=expected):
            if stdin is None:
                case.assertEqual(result["status"], expected, result)
            else:
                case.assertEqual(result["status"], "passed", result)
                case.assertIn(expected, result["stdout"].splitlines(), result)


def local_journey(catalog, runs):
    jobs = [(payload_for(catalog.problems[key], source, stdin),) for key, source, stdin, _ in runs]
    return parallel(run_local, jobs)
