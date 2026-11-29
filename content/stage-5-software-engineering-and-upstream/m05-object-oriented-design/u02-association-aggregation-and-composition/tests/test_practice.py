import unittest
from pathlib import Path
from types import MemberDescriptorType, SimpleNamespace

PRACTICE = Path(__file__).resolve().parents[1] / "exercises" / "practice.py"


def load(name, **given):
    namespace = dict(given)
    exec(compile(PRACTICE.read_text(encoding="utf-8"), str(PRACTICE), "exec"), namespace)
    return namespace[name]


class Recorder:
    def __init__(self):
        self.sent = []

    def send(self, text):
        self.sent.append(text)


def boom():
    raise RuntimeError("step failed")


class DeployJobTests(unittest.TestCase):
    def test_all_steps_pass(self):
        DeployJob = load("DeployJob")
        calls = []
        notifier = Recorder()
        job = DeployJob("web", [lambda: calls.append(1), lambda: calls.append(2)])
        self.assertIs(job.run(notifier), True)
        self.assertEqual(calls, [1, 2])
        self.assertEqual(notifier.sent, ["web started", "web done"])

    def test_empty_steps(self):
        DeployJob = load("DeployJob")
        notifier = Recorder()
        self.assertIs(DeployJob("db", []).run(notifier), True)
        self.assertEqual(notifier.sent, ["db started", "db done"])

    def test_failure_stops_and_reports_step_number(self):
        DeployJob = load("DeployJob")
        calls = []
        notifier = Recorder()
        job = DeployJob("web", [lambda: calls.append(1), boom, lambda: calls.append(3)])
        self.assertIs(job.run(notifier), False)
        self.assertEqual(calls, [1])
        self.assertEqual(notifier.sent, ["web started", "web failed at step 2"])

    def test_notifier_is_not_stored(self):
        DeployJob = load("DeployJob")
        first = Recorder()
        second = Recorder()
        job = DeployJob("web", [lambda: None])
        job.run(first)
        for value in getattr(job, "__dict__", {}).values():
            self.assertIsNot(value, first)
        for cls in type(job).__mro__:
            for descriptor in vars(cls).values():
                if isinstance(descriptor, MemberDescriptorType):
                    try:
                        value = descriptor.__get__(job, type(job))
                    except AttributeError:
                        continue
                    self.assertIsNot(value, first)
        job.run(second)
        self.assertEqual(first.sent, ["web started", "web done"])
        self.assertEqual(second.sent, ["web started", "web done"])

    def test_steps_are_copied(self):
        DeployJob = load("DeployJob")
        steps = [lambda: None]
        job = DeployJob("web", steps)
        steps.append(boom)
        notifier = Recorder()
        self.assertIs(job.run(notifier), True)
        self.assertEqual(len(steps), 2)


class TeamTests(unittest.TestCase):
    def setUp(self):
        self.Team = load("Team")
        self.web = SimpleNamespace(name="web01")
        self.db = SimpleNamespace(name="db01")

    def test_add_and_query(self):
        team = self.Team("blue")
        self.assertEqual(team.size(), 0)
        self.assertEqual(team.servers(), [])
        self.assertIsNone(team.find("web01"))
        team.add(self.web)
        team.add(self.db)
        self.assertEqual(team.size(), 2)
        self.assertIs(team.servers()[0], self.web)
        self.assertIs(team.find("db01"), self.db)
        self.assertIsNone(team.find("nope"))

    def test_same_object_once_but_equal_objects_are_different_members(self):
        team = self.Team("blue")
        twin = SimpleNamespace(name="web01")
        team.add(self.web)
        team.add(self.web)
        self.assertEqual(team.size(), 1)
        team.add(twin)
        self.assertEqual(team.size(), 2)
        self.assertIs(team.find("web01"), self.web)

    def test_remove_by_identity_keeps_server_alive(self):
        team = self.Team("blue", [self.web, self.db])
        twin = SimpleNamespace(name="web01")
        self.assertIs(team.remove(twin), False)
        self.assertIs(team.remove(self.web), True)
        self.assertIs(team.remove(self.web), False)
        self.assertEqual(team.servers(), [self.db])
        self.assertEqual(self.web.name, "web01")

    def test_servers_returns_fresh_list_and_constructor_copies(self):
        given = [self.web]
        blue = self.Team("blue", given)
        green = self.Team("green", given)
        given.append(self.db)
        blue.servers().append(self.db)
        self.assertEqual(blue.size(), 1)
        self.assertEqual(green.size(), 1)
        blue.add(self.db)
        self.assertEqual(green.size(), 1)

    def test_two_teams_share_the_same_server(self):
        blue = self.Team("blue", [self.web])
        green = self.Team("green", [self.web])
        blue.servers()[0].name = "web99"
        self.assertEqual(green.find("web99"), self.web)
        self.assertIs(blue.servers()[0], green.servers()[0])


class StubCheck:
    def __init__(self, results):
        self.results = list(results)

    def run(self):
        return self.results.pop(0) if self.results else False


class ServiceTests(unittest.TestCase):
    def test_alert_once_then_recovery(self):
        Service = load("Service")
        notifier = Recorder()
        service = Service("api", StubCheck([False, False, False, False, True, True]), notifier)
        statuses = [service.poll() for _ in range(6)]
        self.assertEqual(statuses, ["degraded", "degraded", "down", "down", "up", "up"])
        self.assertEqual(notifier.sent, ["api is down", "api recovered"])
        self.assertEqual(service.failures, 0)

    def test_a_pass_resets_the_count(self):
        Service = load("Service")
        notifier = Recorder()
        service = Service("api", StubCheck([False, True, False]), notifier)
        self.assertEqual([service.poll(), service.poll(), service.poll()], ["degraded", "up", "degraded"])
        self.assertEqual(service.failures, 1)
        self.assertEqual(notifier.sent, [])

    def test_limit_of_one(self):
        Service = load("Service")
        notifier = Recorder()
        service = Service("db", StubCheck([False, True]), notifier, max_failures=1)
        self.assertEqual(service.poll(), "down")
        self.assertEqual(notifier.sent, ["db is down"])
        self.assertEqual(service.poll(), "up")
        self.assertEqual(notifier.sent, ["db is down", "db recovered"])

    def test_second_outage_alerts_again(self):
        Service = load("Service")
        notifier = Recorder()
        service = Service("db", StubCheck([False, True, False]), notifier, max_failures=1)
        for _ in range(3):
            service.poll()
        self.assertEqual(notifier.sent, ["db is down", "db recovered", "db is down"])

    def test_services_can_share_one_notifier_and_keep_own_counts(self):
        Service = load("Service")
        shared = Recorder()
        api = Service("api", StubCheck([False]), shared, max_failures=1)
        db = Service("db", StubCheck([True, False]), shared, max_failures=2)
        api.poll()
        db.poll()
        db.poll()
        self.assertEqual(shared.sent, ["api is down"])
        self.assertEqual((api.failures, db.failures), (1, 1))

    def test_failures_is_read_only_and_limit_is_validated(self):
        Service = load("Service")
        service = Service("api", StubCheck([]), Recorder())
        with self.assertRaises(AttributeError):
            service.failures = 5
        with self.assertRaises(ValueError):
            Service("api", StubCheck([]), Recorder(), max_failures=0)


if __name__ == "__main__":
    unittest.main()
