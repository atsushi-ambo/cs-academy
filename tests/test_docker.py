import os
import subprocess
from tempfile import TemporaryDirectory
from unittest import SkipTest

from app.execution import run_problem
from runner.host import IMAGE, OUTPUT_LIMIT, docker_endpoint, run_container

from .content_runs import (
    check_outputs,
    journey_runs,
    local_journey,
    output_jobs,
    parallel,
    running_in_ci,
)
from .http_support import play_path, tcp_api
from .support import FOR, LISTS, PLACEMENT_SOURCE, RECURSION, SOLUTIONS, AcademyCase

PLACEMENT_SOLUTIONS = {
    FOR: "def even_slots(stop):\n    return list(range(0, stop, 2))\n",
    LISTS: PLACEMENT_SOURCE,
    "s1.m03.u02": "def swap_host_port(pairs):\n    return [(port, host) for host, port in pairs]\n",
    "s1.m03.u03": (
        "def combine_counts(first, second):\n"
        "    merged = dict(first)\n"
        "    for key, value in second.items():\n"
        "        merged[key] = merged.get(key, 0) + value\n"
        "    return merged\n"
    ),
    "s1.m03.u04": "def common_tags(first, second):\n    return sorted(set(first) & set(second))\n",
    "s1.m03.u05": "def squared_evens(nums):\n    return [n * n for n in nums if n % 2 == 0]\n",
    RECURSION: (
        "def scan_pages(n):\n"
        "    if n == 0:\n"
        "        return 0\n"
        "    return 2 * n + scan_pages(n - 1)\n"
    ),
}


def docker_units(catalog):
    if running_in_ci() or os.environ.get("CS_ACADEMY_DOCKER_ALL"):
        return list(catalog.play)
    return [uid for uid in (LISTS, FOR, RECURSION) if uid in catalog.play]


def docker_runner(catalog, units):
    in_docker = list(dict.fromkeys((key, source, stdin)
                                   for key, source, stdin, _ in journey_runs(catalog, units)))
    others = [uid for uid in catalog.play if uid not in units]
    on_host = list(dict.fromkeys((key, source, stdin)
                                 for key, source, stdin, _ in journey_runs(catalog, others)))
    results = dict(zip(in_docker, parallel(run_problem, in_docker), strict=True))
    results.update(zip(on_host, local_journey(catalog, [(*run, None) for run in on_host]), strict=True))

    def runner(key, source, stdin=None):
        found = results.get((key, source, stdin))
        if found is not None:
            return found
        if key.partition("/")[0] in units:
            return run_problem(key, source, stdin)
        raise AssertionError(f"Unexpected run outside Docker: {key}")

    return runner


class DockerIntegrationTest(AcademyCase):
    lists_only = False

    @classmethod
    def setUpClass(cls):
        try:
            subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"],
                           capture_output=True, timeout=30, check=True)
        except (OSError, subprocess.SubprocessError) as error:
            if os.environ.get("CS_ACADEMY_REQUIRE_DOCKER"):
                raise AssertionError("Docker is required for this test run") from error
            raise SkipTest("Docker is unavailable") from error
        try:
            subprocess.run(["docker", "image", "inspect", IMAGE],
                           capture_output=True, timeout=30, check=True)
        except (OSError, subprocess.SubprocessError) as error:
            raise AssertionError("Runner image is missing. Run make runner-image.") from error

    def test_solution_starter_and_user_stdin(self):
        key = f"{LISTS}/st14"
        accepted = run_problem(key, SOLUTIONS)
        self.assertEqual(accepted["status"], "passed", accepted)
        self.assertIn("test_empty", accepted["stderr"])
        rejected = run_problem(key, self.store.catalog.problems[key].starter)
        self.assertEqual(rejected["status"], "failed", rejected)
        self.assertIn("NotImplementedError", rejected["stderr"])
        premature_exit = run_problem(key, "raise SystemExit(0)")
        self.assertEqual(premature_exit["status"], "failed", premature_exit)
        echo = run_problem(key, "print(input())", "hello from stdin\n")
        self.assertEqual(echo["stdout"], "hello from stdin\n")
        self.assertEqual(echo["status"], "passed")

    def test_predictions_and_parsons_match_python(self):
        catalog = self.store.catalog
        endpoint = docker_endpoint()
        with TemporaryDirectory(prefix="academy-test-docker-") as config:
            env = {"PATH": os.environ.get("PATH", os.defpath), "DOCKER_HOST": endpoint,
                   "DOCKER_CONFIG": config}
            jobs = list(output_jobs(catalog, docker_units(catalog)))
            results = parallel(lambda _, source, __: run_container({"source": source, "stdin": ""}, env),
                               jobs)
            check_outputs(self, jobs, results)

    def test_limits(self):
        key = f"{LISTS}/st02"
        hanging = run_problem(key, "while True:\n    pass", "")
        self.assertEqual(hanging["status"], "timeout", hanging)
        net = run_problem(key, """
import socket
try:
    socket.create_connection(("192.0.2.1", 80), timeout=1)
except OSError:
    print("network unavailable")
else:
    raise SystemExit(1)
""", "")
        self.assertEqual(net["status"], "passed", net)
        self.assertEqual(net["stdout"], "network unavailable\n")
        large = run_problem(key, 'print("x" * 200000)', "")
        self.assertEqual(large["status"], "passed", large)
        self.assertTrue(large["truncated"])
        self.assertEqual(len(large["stdout"]), OUTPUT_LIMIT)

    def test_path_journey_over_tcp_and_docker(self):
        self.learning.runner = docker_runner(self.store.catalog, docker_units(self.store.catalog))
        with tcp_api(self) as api:
            for uid, spec in self.store.catalog.placements.items():
                with self.subTest(placement=uid):
                    problem = self.store.catalog.problems[spec["problem"]]
                    questions = spec["questions"]
                    answers = [self.store.catalog.steps[key]["answer"] for key in questions]
                    body = {"unit": uid, "answers": answers}
                    trial = api.post("/api/placement", {**body, "source": problem.starter})
                    self.assertFalse(trial["passed"], trial)
                    self.assertEqual(trial["execution"]["status"], "failed", trial)
                    trial = api.post("/api/placement", {**body, "source": PLACEMENT_SOLUTIONS[uid]})
                    self.assertTrue(trial["passed"], trial)
            play_path(self, api)
