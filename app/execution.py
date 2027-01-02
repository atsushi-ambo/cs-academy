import json
import subprocess
import sys

from .content import ROOT


def _run_host(request):
    try:
        child = subprocess.run(
            [sys.executable, "-m", "runner.host"], cwd=ROOT,
            input=json.dumps(request, ensure_ascii=False).encode("utf-8"),
            capture_output=True, timeout=17, check=True,
        )
        return json.loads(child.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return {"status": "unavailable", "stdout": "", "stderr": "Runner process failed.",
                "truncated": False}


def run_problem(problem_id, source, stdin=None):
    request = {"problem_id": problem_id, "source": source}
    if stdin is not None:
        request["stdin"] = stdin
    return _run_host(request)


def run_inline(source, test_body=None, stdin=None):
    request = {"inline": True, "source": source}
    if test_body is not None:
        request["test_body"] = test_body
    elif stdin is not None:
        request["stdin"] = stdin
    return _run_host(request)


def run_trace(source, stdin=""):
    return _run_host({"trace": True, "source": source, "stdin": stdin})


def run_sql(sql_source, setup_sql="", explain=False):
    return _run_host({
        "sql": True, "sql_source": sql_source, "setup_sql": setup_sql, "explain": bool(explain),
    })
