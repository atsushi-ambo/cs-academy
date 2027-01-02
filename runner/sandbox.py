import io
import json
import os
import runpy
import sqlite3
import subprocess
import sys
import traceback
import unittest
from pathlib import Path

START = "CS_ACADEMY_RUN_STARTED"
RESULTS_MARKER = "CS_ACADEMY_TEST_RESULTS:"
TESTS_PASSED = 42
TESTS_FAILED = 43
TIMED_OUT = 124
MAX_TRACE_STEPS = 160
MAX_SQL_ROWS = 200
MAX_TRACE_STDOUT = 4000
MAX_FINAL_STDOUT = 16000
UNIT = Path(os.environ.get("CS_ACADEMY_SANDBOX_DIR", "/tmp")) / "unit"


class _TraceLimit(BaseException):
    pass


def _short_message(err):
    tb_text = "".join(traceback.format_exception(*err))
    lines = [line.strip() for line in tb_text.splitlines() if line.strip()]
    if not lines:
        return ""
    return lines[-1][:300]


class RecordingTestResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.records.append({"name": test._testMethodName, "status": "passed", "message": ""})

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.records.append({
            "name": test._testMethodName,
            "status": "failed",
            "message": _short_message(err),
        })

    def addError(self, test, err):
        super().addError(test, err)
        self.records.append({
            "name": test._testMethodName,
            "status": "error",
            "message": _short_message(err),
        })


def _emit_results(records):
    print(f"\n{RESULTS_MARKER}{json.dumps(records, ensure_ascii=True)}", file=sys.stderr, flush=True)


def grade():
    unit = UNIT
    if sys.argv[2:] == ["inline"]:
        try:
            variables = runpy.run_path(str(unit / "submission.py"), run_name="__academy_submission__")
            test_file = unit / "test_submission.py"
            exec(compile(test_file.read_bytes(), str(test_file), "exec"), variables)
        except BaseException as exc:
            if isinstance(exc, KeyboardInterrupt):
                raise
            traceback.print_exc()
            _emit_results([{
                "name": "assertions",
                "status": "failed",
                "message": f"{type(exc).__name__}: {exc}"[:300],
            }])
            return TESTS_FAILED
        _emit_results([{"name": "assertions", "status": "passed", "message": ""}])
        return TESTS_PASSED
    test_name, test_class = sys.argv[2:]
    tests = runpy.run_path(str(unit / "tests" / f"test_{test_name}.py"))
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(tests[test_class])
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordingTestResult).run(suite)
    _emit_results(result.records)
    return TESTS_PASSED if result.testsRun and result.wasSuccessful() else TESTS_FAILED


def _safe_repr(value):
    try:
        text = repr(value)
    except Exception:
        text = f"<{type(value).__name__}>"
    return text if len(text) <= 120 else text[:117] + "..."


def _is_trackable_ref(value):
    if isinstance(value, (list, dict, set, bytearray)):
        return True
    mod = getattr(type(value), "__module__", "")
    return not isinstance(value, (type, type(None), bool, int, float, complex, str, bytes, tuple, frozenset)) \
        and mod not in ("builtins", "") and not callable(value)


def run_trace_child(script_path):
    target = str(Path(script_path).resolve())
    source = Path(target).read_text(encoding="utf-8")
    real_stdout = sys.stdout
    buf = io.StringIO()
    sys.stdout = buf
    steps = []
    truncated = False
    final_error = None
    obj_ids = {}
    pinned_refs = []

    def obj_id_for(value):
        if not _is_trackable_ref(value):
            return None
        key = id(value)
        if key not in obj_ids:
            obj_ids[key] = len(obj_ids) + 1
            pinned_refs.append(value)
        return obj_ids[key]

    def snapshot_stack(top_frame):
        frames = []
        cursor = top_frame
        while cursor is not None:
            if cursor.f_code.co_filename == target:
                vars_list = []
                for name, value in list(cursor.f_locals.items())[:24]:
                    if name.startswith("__") and name.endswith("__"):
                        continue
                    tname = type(value).__name__
                    if tname in ("module", "function", "builtin_function_or_method", "type"):
                        continue
                    vars_list.append({
                        "name": str(name)[:40],
                        "type": tname[:32],
                        "value": _safe_repr(value),
                        "id": obj_id_for(value),
                    })
                frames.append({
                    "func": cursor.f_code.co_name,
                    "line": cursor.f_lineno,
                    "vars": vars_list,
                })
            cursor = cursor.f_back
        frames.reverse()
        return frames

    def tracer(frame, event, arg):
        nonlocal truncated
        if frame.f_code.co_filename != target:
            return None
        if event in ("call", "line", "return", "exception"):
            if len(steps) >= MAX_TRACE_STEPS:
                truncated = True
                sys.settrace(None)
                raise _TraceLimit()
            err_text = None
            if event == "exception" and isinstance(arg, tuple) and len(arg) >= 2:
                err_text = f"{arg[0].__name__}: {arg[1]}"[:200]
            steps.append({
                "line": frame.f_lineno,
                "event": event,
                "func": frame.f_code.co_name,
                "stack": snapshot_stack(frame),
                "stdout": buf.getvalue()[:MAX_TRACE_STDOUT],
                "error": err_text,
            })
        return tracer

    try:
        code = compile(source, target, "exec")
        globs = {"__name__": "__main__", "__file__": target}
        sys.settrace(tracer)
        exec(code, globs)
    except _TraceLimit:
        pass
    except SystemExit as exc:
        if exc.code not in (None, 0):
            final_error = f"SystemExit: {exc.code}"[:300]
    except BaseException as exc:
        if isinstance(exc, KeyboardInterrupt):
            raise
        final_error = f"{type(exc).__name__}: {exc}"[:300]
    finally:
        sys.settrace(None)
        sys.stdout = real_stdout

    payload = {
        "steps": steps,
        "truncated": truncated,
        "stdout": buf.getvalue()[:MAX_FINAL_STDOUT],
        "error": final_error,
    }
    real_stdout.write(json.dumps(payload, ensure_ascii=True))
    real_stdout.flush()
    return 0


def split_sql_statements(sql):
    statements = []
    buf = []
    i = 0
    n = len(sql)
    in_single = False
    in_double = False
    in_line_comment = False
    in_block_comment = False
    while i < n:
        ch = sql[i]
        nxt = sql[i + 1] if i + 1 < n else ""
        if in_line_comment:
            buf.append(ch)
            if ch == "\n":
                in_line_comment = False
            i += 1
            continue
        if in_block_comment:
            buf.append(ch)
            if ch == "*" and nxt == "/":
                buf.append(nxt)
                in_block_comment = False
                i += 2
                continue
            i += 1
            continue
        if in_single:
            buf.append(ch)
            if ch == "'":
                if nxt == "'":
                    buf.append(nxt)
                    i += 2
                    continue
                in_single = False
            i += 1
            continue
        if in_double:
            buf.append(ch)
            if ch == '"':
                if nxt == '"':
                    buf.append(nxt)
                    i += 2
                    continue
                in_double = False
            i += 1
            continue
        if ch == "-" and nxt == "-":
            buf.append("--")
            in_line_comment = True
            i += 2
            continue
        if ch == "/" and nxt == "*":
            buf.append("/*")
            in_block_comment = True
            i += 2
            continue
        if ch == "'":
            buf.append(ch)
            in_single = True
            i += 1
            continue
        if ch == '"':
            buf.append(ch)
            in_double = True
            i += 1
            continue
        if ch == ";":
            buf.append(ch)
            candidate = "".join(buf).strip()
            if candidate and candidate != ";":
                statements.append(candidate)
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        statements.append(tail)
    return [stmt for stmt in statements if _has_sql_code(stmt)]


def _has_sql_code(stmt):
    lines = []
    for line in stmt.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        lines.append(stripped)
    joined = " ".join(lines).strip()
    return bool(joined and joined != ";")


def run_sql_child():
    payload = json.loads(sys.stdin.buffer.read())
    setup_sql = payload.get("setup_sql", "")
    user_sql = payload.get("sql", "")
    explain = bool(payload.get("explain", False))
    results = []
    try:
        conn = sqlite3.connect(":memory:")
        conn.execute("PRAGMA trusted_schema = OFF")
        conn.execute("PRAGMA foreign_keys = ON")
        if setup_sql.strip():
            conn.executescript(setup_sql)
        statements = split_sql_statements(user_sql)
        if not statements:
            raise sqlite3.ProgrammingError("No SQL statement provided.")
        for stmt in statements:
            cursor = conn.execute(stmt)
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            rows = []
            truncated = False
            if cursor.description:
                fetched = cursor.fetchmany(MAX_SQL_ROWS + 1)
                truncated = len(fetched) > MAX_SQL_ROWS
                rows = [
                    [v.decode("utf-8", "replace") if isinstance(v, (bytes, bytearray)) else v for v in row]
                    for row in fetched[:MAX_SQL_ROWS]
                ]
            plan = []
            head = stmt.lstrip("(\n\t ").upper()
            if explain and (head.startswith("SELECT") or head.startswith("WITH")):
                plan_stmt = stmt.rstrip().rstrip(";")
                plan_rows = conn.execute(f"EXPLAIN QUERY PLAN {plan_stmt}").fetchall()
                plan = [list(r) for r in plan_rows[:40]]
            results.append({
                "sql": stmt.strip(),
                "columns": columns,
                "rows": rows,
                "rowcount": cursor.rowcount,
                "truncated": truncated,
                "plan": plan,
            })
        conn.close()
    except sqlite3.Error as err:
        sys.stdout.write(json.dumps({"ok": False, "error": str(err)[:400], "results": results}, ensure_ascii=True))
        sys.stdout.flush()
        return 1
    sys.stdout.write(json.dumps({"ok": True, "error": None, "results": results}, ensure_ascii=True))
    sys.stdout.flush()
    return 0


def prepare(payload):
    unit = UNIT
    unit.mkdir()
    mode = payload.get("mode")
    if mode == "trace":
        program = unit / "submission.py"
        program.write_text(payload["source"], encoding="utf-8")
        return [__file__, "trace", str(program)], payload.get("stdin", "").encode("utf-8")
    if mode == "sql":
        return [__file__, "sql"], json.dumps(payload, ensure_ascii=False).encode("utf-8")
    test_body = payload.get("test_body")
    if not test_body:
        program = unit / "submission.py"
        program.write_text(payload["source"], encoding="utf-8")
        return [str(program)], payload["stdin"].encode("utf-8")

    module = payload.get("module")
    if module:
        (unit / "exercises").mkdir()
        (unit / "tests").mkdir()
        (unit / "exercises" / f"{module}.py").write_text(payload["source"], encoding="utf-8")
        (unit / "tests" / f"test_{module}.py").write_text(test_body, encoding="utf-8")
        return [__file__, "grade", module, payload["test_class"]], b""
    (unit / "submission.py").write_text(payload["source"], encoding="utf-8")
    (unit / "test_submission.py").write_text(test_body, encoding="utf-8")
    return [__file__, "grade", "inline"], b""


def main():
    if sys.argv[1:] and sys.argv[1] == "grade":
        return grade()
    if len(sys.argv) == 3 and sys.argv[1] == "trace":
        return run_trace_child(sys.argv[2])
    if sys.argv[1:] == ["sql"]:
        return run_sql_child()
    payload = json.loads(sys.stdin.buffer.read())
    argv, stdin = prepare(payload)
    print(START, file=sys.stderr, flush=True)
    try:
        result = subprocess.run([sys.executable, "-I", "-B", "-u", *argv], input=stdin, timeout=10)
    except subprocess.TimeoutExpired:
        return TIMED_OUT
    # Keep user exit statuses outside Docker's reserved 125–127 range.
    if payload.get("mode") in ("trace", "sql"):
        return 0 if result.returncode == 0 else 1
    if payload.get("test_body"):
        return TESTS_PASSED if result.returncode == TESTS_PASSED else TESTS_FAILED
    return 0 if result.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
