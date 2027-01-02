from datetime import timedelta
from urllib.parse import urlencode

from app.content import SOURCE_LIMIT, STDIN_LIMIT, load_catalog
from app.learning import Learning
from app.server import MAX_BODY, TEST_PORT
from app.storage import Store

from .http_support import play_lists, play_path, socketpair_api, tcp_api
from .support import FIX, FOR, LISTS, PLACEMENT_SOURCE, RECURSION, WHILE, AcademyCase, result

CONDITIONALS = "s1.m02.u01"
VARIABLES = "s1.m01.u03"


class HTTPTest(AcademyCase):
    def setUp(self):
        super().setUp()
        self.api = socketpair_api(self.learning)

    def test_security_headers_and_api_guards(self):
        for host in ["evil.example", "127.0.0.1", "127.0.0.1:4350"]:
            with self.subTest(host=host):
                status, _, _ = self.api.request("/api/today", host=host)
                self.assertEqual(status, 403)
        status, html, headers = self.api.request("/", host=f"localhost:{TEST_PORT}")
        self.assertEqual(status, 200)
        self.assertIn(b'src="/app.js"', html)
        self.assertIn("script-src 'self'", headers["Content-Security-Policy"])
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(headers["Referrer-Policy"], "no-referrer")

        action = {"unit": LISTS, "step": f"{LISTS}/st01", "action": "continue"}
        for kwargs, expected in [
            ({"origin": "http://evil.example"}, 403),
            ({"origin": f"http://localhost:{TEST_PORT}"}, 403),
            ({"origin": None}, 403),
            ({"token": None}, 403),
            ({"raw": b"["}, 400),
            ({"raw": b'{"step": 1, "step": 2}'}, 400),
            ({"raw": b"[]"}, 400),
            ({"raw": b"", "extra": {"Content-Length": str(MAX_BODY + 1)}}, 413),
            ({"extra": {"Content-Type": "text/plain"}}, 415),
        ]:
            with self.subTest(expected=expected, keys=list(kwargs)):
                status, _, _ = self.api.request("/api/play", method="POST", body=action, **kwargs)
                self.assertEqual(status, expected)
        self.assertEqual(self.api.request("/api/backup")[0], 405)
        self.assertEqual(self.api.request("/api/placement/skip")[0], 405)
        self.assertEqual(self.api.request(f"/api/play?unit={LISTS}&step={LISTS}/st01")[0], 404)
        self.assertEqual(self.api.request(f"/api/play?unit={LISTS}&step=x&step=y")[0], 400)
        self.assertEqual(self.api.get("/api/today")["unit"]["completed"], 0)
        self.assertFalse(self.store.backups.exists())
        self.assertTrue(self.api.post("/api/play", action)["complete"])

    def test_solution_lock_and_execution_counts(self):
        def post(step, action, **fields):
            return self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/{step}", "action": action, **fields})

        post("st01", "continue")
        step2 = {"unit": LISTS, "step": f"{LISTS}/st02", "action": "run"}
        for source, stdin in [("日" * (SOURCE_LIMIT // 3 + 1), ""), ("", "a" * (STDIN_LIMIT + 1))]:
            status, _, _ = self.api.request(
                "/api/play", method="POST", body={**step2, "source": source, "stdin": stdin},
            )
            self.assertEqual(status, 400)
        post("st02", "run", source="print(4)", stdin="input")
        post("st03", "continue")
        post("st04", "answer", choice=2)
        post("st05", "answer", choice=0)
        post("st06", "continue")
        post("st07", "order", order=[2, 1, 0])
        post("st08", "continue")
        post("st09", "answer", choice=3)
        key = f"{LISTS}/st10"
        tests = {"unit": LISTS, "step": key, "action": "tests", "source": "unavailable"}
        status, _, _ = self.api.request("/api/play", method="POST", body={**tests, "tests": "foo"})
        self.assertEqual(status, 400)
        status, data, _ = self.api.request("/api/play", method="POST", body=tests)
        self.assertEqual(status, 503)
        self.assertEqual(data["failures"], 0)
        solution = {"unit": LISTS, "step": key, "action": "solution"}
        self.assertEqual(self.api.request("/api/play", method="POST", body=solution)[0], 409)
        baseline = self.api.get("/api/today")["xp"]
        for i in range(1, 4):
            run = post("st10", "run", source=FIX, stdin="")
            self.assertFalse(run["complete"])
            failed = post("st10", "tests", source="starter")
            self.assertEqual(failed["failures"], i)
            self.assertEqual(failed["can_open_solution"], i == 3)
        self.assertEqual(self.api.get("/api/today")["xp"], baseline)
        self.assertEqual(post("st10", "solution")["solution"], FIX)
        for level in range(1, 4):
            self.assertTrue(post("st10", "hint", level=level)["hint"])
        self.assertTrue(post("st10", "tests", source=FIX)["complete"])
        self.assertEqual(self.api.get("/api/today")["xp"], baseline + 6)
        with self.store.transaction() as db:
            self.assertEqual(db.execute(
                "SELECT COUNT(*) FROM attempts WHERE step_id=? AND action='tests'", (key,),
            ).fetchone()[0], 4)

    def test_lists_journey_over_http_handler(self):
        play_lists(self, self.api)
        self.assertEqual(self.api.get("/api/today")["streak"], 1)

    def test_placement_and_restore_over_http(self):
        pre = self.api.post("/api/backup", {})["backup"]
        self.assertIn(pre, self.api.get("/api/backups")["backups"])
        self.assertFalse(self.api.get(f"/api/placement?unit={LISTS}")["can_skip"])
        unavailable, _, _ = self.api.request(
            "/api/placement", method="POST", body={"unit": LISTS, "answers": [2, 0, 3, 2], "source": "unavailable"},
        )
        self.assertEqual(unavailable, 503)
        passed = self.api.post("/api/placement", {"unit": LISTS, "answers": [2, 0, 3, 2], "source": PLACEMENT_SOURCE})
        self.assertTrue(passed["passed"])
        self.assertTrue(self.api.get(f"/api/placement?unit={LISTS}")["can_skip"])
        self.assertEqual(self.api.get("/api/today")["unit"]["completed"], 0)
        self.assertEqual(len(self.api.get("/api/reviews")["due"]), 0)
        self.api.post("/api/placement/skip", {"unit": LISTS})
        due = self.api.get("/api/reviews")["due"]
        self.assertEqual(len(due), 2)
        self.assertEqual(due[0]["id"], f"{LISTS}/st04")
        self.assertIsNone(self.api.get("/api/today")["unit"])
        self.assertTrue(self.api.get(f"/api/placement?unit={LISTS}")["skipped"])
        self.date += timedelta(days=1)
        self.assertEqual(len(self.api.get("/api/reviews")["due"]), 4)
        status, _, _ = self.api.request("/api/restore", method="POST",
                                        body={"backup": pre, "confirm": False})
        self.assertEqual(status, 400)
        self.assertIsNotNone(self.api.post("/api/restore", {"backup": pre, "confirm": True})[
            "saved_previous"
        ])
        self.assertFalse(self.api.get("/api/today")["unit"]["skipped"])
        self.assertIsNone(self.api.get(f"/api/placement?unit={LISTS}")["result"])

    def test_tailscale_allowed_hosts_pwa_and_calendar(self):
        ts_host = "macbook.tail1234.ts.net"
        ts_api = socketpair_api(self.learning, extra_hosts=(ts_host,))
        status, manifest, headers = ts_api.request("/manifest.webmanifest", host=ts_host)
        self.assertEqual(status, 200)
        self.assertIn(b'"CS Academy"', manifest)
        self.assertIn("manifest-src 'self'", headers["Content-Security-Policy"])
        self.assertEqual(ts_api.request("/icon.svg", host=ts_host)[0], 200)
        self.assertEqual(ts_api.request("/api/today", host="other.tail9999.ts.net")[0], 403)

        action = {"unit": LISTS, "step": f"{LISTS}/st01", "action": "continue"}
        self.assertEqual(
            ts_api.request("/api/play", method="POST", body=action,
                           host=ts_host, origin="https://evil.example")[0], 403,
        )
        status, payload, _ = ts_api.request(
            "/api/play", method="POST", body=action, host=ts_host, origin=f"https://{ts_host}",
        )
        self.assertEqual(status, 200)
        self.assertTrue(payload["complete"])

        # Tailscale Serve reverse proxy may rewrite Host to 127.0.0.1:PORT while preserving browser Origin.
        status, _, _ = ts_api.request(
            "/api/play", method="POST", body={"unit": LISTS, "action": "start"},
            host=f"127.0.0.1:{TEST_PORT}", origin=f"https://{ts_host}",
        )
        self.assertEqual(status, 200)

        today = ts_api.get("/api/today")
        self.assertEqual(len(today["calendar"]), 35)
        self.assertEqual(today["calendar"][-1]["date"], self.date.isoformat())
        vocab = ts_api.get("/api/vocab")
        self.assertGreater(len(vocab["terms"]), 0)

    def test_loopback_lists_journey_on_port_4356(self):
        with tcp_api(self) as api:
            play_lists(self, api)


class MultiUnitHTTPTest(AcademyCase):
    lists_only = False

    def setUp(self):
        super().setUp()
        self.learning.runner = self.runner
        self.api = socketpair_api(self.learning)

    def runner(self, key, source, stdin=None):
        problem = self.store.catalog.problems[key]
        if stdin is not None:
            check = self.store.catalog.steps[key]["check"]
            return result("passed", stdout=f"{stdin.strip()}\n{check['stdout_line']}\n")
        return result("failed" if source == problem.starter else "passed")

    def units(self):
        return [unit for stage in self.api.get("/api/path")["stages"]
                for module in stage["modules"] for unit in module["units"]]

    def seed_completed_units(self, *unit_ids):
        catalog = self.store.catalog
        with self.store.transaction() as db:
            db.executemany(
                "INSERT INTO step_progress (step_id, unit_version, complete) VALUES (?, ?, 1)",
                ((key, catalog.units[uid]["version"]) for uid in unit_ids for key in catalog.play[uid]),
            )

    def test_all_playable_units_over_http_handler(self):
        play_path(self, self.api)
        units = self.units()
        self.assertEqual([unit["id"] for unit in units if unit["status"] == "completed"],
                         [uid for uid in self.store.catalog.units if uid in self.store.catalog.play])

    def test_loopback_path_over_tcp(self):
        with tcp_api(self) as api:
            play_path(self, api)

    def test_unit_validation_and_prerequisites(self):
        outline = "s1.m04.u03"
        if outline in self.store.catalog.play:
            self.store.catalog.play.pop(outline)
            self.store.catalog.units[outline]["status"] = "outline"
            self.store.catalog.units[outline]["prerequisites"] = ()
        units = {unit["id"]: unit for unit in self.units()}
        self.assertEqual(units[outline]["status"], "outline")
        self.assertEqual([blocker["id"] for blocker in units[FOR]["blockers"]], [CONDITIONALS])
        self.assertEqual([blocker["id"] for blocker in units[WHILE]["blockers"]], [FOR])
        self.assertEqual(self.api.request(f"/api/play?unit={FOR}")[0], 409)
        self.seed_completed_units(CONDITIONALS)
        units = {unit["id"]: unit for unit in self.units()}
        self.assertFalse(units[FOR]["blockers"])
        self.assertEqual(self.api.request(f"/api/play?unit={FOR}")[0], 200)
        for route in ("play", "reference", "placement"):
            for uid in ("../data", "unknown", outline):
                self.assertEqual(self.api.request(f"/api/{route}?" + urlencode({"unit": uid}))[0], 404)
        for uid in ([], {}, "unknown"):
            status, _, _ = self.api.request("/api/play", method="POST", body={"unit": uid, "action": "start"})
            self.assertEqual(status, 404)
        self.assertEqual(self.api.request(f"/api/play?unit={WHILE}")[0], 409)
        status, _, _ = self.api.request("/api/play", method="POST",
                                        body={"unit": WHILE, "action": "start"})
        self.assertEqual(status, 409)
        self.assertIn("while", self.api.get(f"/api/reference?unit={WHILE}")["lesson"].lower())
        self.assertTrue(self.api.post("/api/play", {"unit": WHILE, "action": "unlock"})["unlocked"])
        self.assertEqual(self.api.request(f"/api/play?unit={WHILE}")[0], 200)
        status, _, _ = self.api.request("/api/play", method="POST",
                                        body={"unit": FOR, "step": f"{WHILE}/st01", "action": "continue"})
        self.assertEqual(status, 404)
        self.assertEqual(self.api.request(f"/api/play?unit={FOR}&unit={WHILE}")[0], 400)
        self.assertIn("loop", self.api.get(f"/api/reference?unit={FOR}")["lesson"])
        self.assertEqual(self.api.request(f"/api/placement?unit={WHILE}")[0], 404)

    def test_lists_resumes_after_prerequisites_become_playable(self):
        self.assertEqual(self.api.request(f"/api/play?unit={LISTS}")[0], 409)
        catalog = self.store.catalog
        old_catalog = load_catalog()
        newly_playable = (FOR, VARIABLES)
        for uid in newly_playable:
            old_catalog.units[uid]["status"] = "outline"
            del old_catalog.play[uid]
        old_catalog.steps = {key: step for key, step in old_catalog.steps.items()
                             if key.split("/", 1)[0] not in newly_playable}
        old_catalog.cards = {key: card for key, card in old_catalog.cards.items()
                             if card["unit"] not in newly_playable}
        steps = old_catalog.play[LISTS]
        half = len(steps) // 2
        for history in ("attempt", "hint", "half-complete"):
            with self.subTest(history=history):
                old_store = Store(self.store.path.with_name(f"{history}.sqlite3"),
                                  self.store.backups, old_catalog)
                old_store.initialize()
                old_api = socketpair_api(Learning(old_store, clock=lambda: self.date))
                count = half if history == "half-complete" else 0
                if history == "attempt":
                    old_api.post("/api/play", {"unit": LISTS, "action": "start"})
                else:
                    with old_store.transaction() as db:
                        version = old_catalog.units[LISTS]["version"]
                        db.executemany(
                            "INSERT INTO step_progress (step_id, unit_version, complete) VALUES (?, ?, 1)",
                            ((key, version) for key in steps[:count]),
                        )
                        if history == "hint":
                            code_step = next(key for key in steps if key in old_catalog.problems
                                             and old_catalog.problems[key].hints)
                            db.execute(
                                "INSERT INTO step_progress (step_id, unit_version, hints) VALUES (?, ?, 1)",
                                (code_step, version),
                            )

                upgraded = Store(old_store.path, old_store.backups, catalog)
                upgraded.initialize()
                api = socketpair_api(Learning(upgraded, clock=lambda: self.date))
                summary = api.get("/api/today")["unit"]
                self.assertEqual((summary["id"], summary["completed"], summary["blockers"]),
                                 (LISTS, count, []))
                self.assertEqual(api.get(f"/api/play?unit={LISTS}")["step"]["id"], steps[count])
                self.assertTrue(api.post("/api/play", {"unit": LISTS, "action": "start"})["started"])
                self.assertEqual(api.get(f"/api/reference?unit={LISTS}")["title"], summary["title"])
                self.assertEqual(api.request(f"/api/play?unit={WHILE}")[0], 409)

    def test_skipped_unit_resumes_after_reopening_and_making_progress(self):
        self.seed_completed_units(CONDITIONALS)
        self.api.post("/api/play", {"unit": FOR, "step": f"{FOR}/st01", "action": "continue"})
        self.pass_placement(FOR)
        self.api.post("/api/placement/skip", {"unit": FOR})
        self.assertNotEqual(self.api.get("/api/today")["unit"]["id"], FOR)

        self.api.post("/api/play", {"unit": FOR, "action": "start"})
        self.assertNotEqual(self.api.get("/api/today")["unit"]["id"], FOR)
        view = self.api.get(f"/api/play?unit={FOR}")
        self.assertEqual(view["step"]["id"], f"{FOR}/st02")
        answer = self.store.catalog.steps[f"{FOR}/st02"]["answer"]
        self.api.post("/api/play", {"unit": FOR, "step": view["step"]["id"],
                                    "action": "answer", "choice": answer})
        summary = self.api.get("/api/today")["unit"]
        self.assertEqual((summary["id"], summary["completed"], summary["skipped"]), (FOR, 2, True))
        self.assertEqual(self.api.get(f"/api/play?unit={summary['id']}")["step"]["id"], f"{FOR}/st03")
        self.assertEqual(self.api.get(f"/api/play?unit={WHILE}")["step"]["id"], f"{WHILE}/st01")

    def pass_placement(self, uid):
        catalog = self.store.catalog
        questions = catalog.placements[uid]["questions"]
        answers = [catalog.steps[key]["answer"] for key in questions]
        placement = self.api.post("/api/placement", {"unit": uid, "answers": answers, "source": "solution"})
        self.assertTrue(placement["passed"])
        self.assertTrue(self.api.get(f"/api/placement?unit={uid}")["can_skip"])

    def test_placement_recency_and_cross_unit_review(self):
        self.seed_completed_units(VARIABLES)
        self.pass_placement(FOR)
        self.assertEqual(self.api.request(f"/api/play?unit={WHILE}")[0], 409)
        self.api.post("/api/placement/skip", {"unit": FOR})
        self.assertEqual(self.api.request(f"/api/play?unit={WHILE}")[0], 200)
        self.assertIsNone(self.api.get(f"/api/placement?unit={RECURSION}")["result"])
        self.pass_placement(RECURSION)
        self.api.post("/api/placement/skip", {"unit": RECURSION})
        for uid in (WHILE, LISTS):
            self.api.post("/api/play", {"unit": uid, "action": "start"})
            self.assertEqual(self.api.get("/api/today")["unit"]["id"], uid)
        self.api.post("/api/play", {"unit": WHILE, "step": f"{WHILE}/st01", "action": "continue"})
        summary = self.api.get("/api/today")
        self.assertEqual((summary["unit"]["id"], summary["unit"]["completed"]), (WHILE, 1))
        self.assertEqual(summary["quests"]["step"]["progress"], 1)
        due = self.api.get("/api/reviews")["due"]
        self.assertEqual({card["id"].split("/")[0] for card in due}, {RECURSION, FOR})
        card = next(card for card in due if card["id"].startswith(RECURSION + "/"))
        wrong = (self.store.catalog.steps[card["id"]]["answer"] + 1) % 4
        self.api.post("/api/review", {"card": card["id"], "choice": wrong, "retry": False})
        self.assertEqual([unit["id"] for unit in self.api.get("/api/today")["recommended"]], [RECURSION])
        self.assertEqual(self.api.get("/api/today")["quests"]["review"]["progress"], 1)

    def test_bookmarks_notes_mock_quiz_and_stage_progress(self):
        # Toggle bookmark on & verify in path, today, reference
        bm_on = self.api.post("/api/bookmark", {"unit": LISTS})
        self.assertEqual(bm_on, {"unit": LISTS, "bookmarked": True})
        today = self.api.get("/api/today")
        self.assertEqual([b["id"] for b in today["bookmarks"]], [LISTS])
        self.assertEqual(len(today["stage_progress"]), 8)
        ref = self.api.get(f"/api/reference?unit={LISTS}")
        self.assertTrue(ref["bookmarked"])
        self.assertEqual(ref["note"], "")

        # Save personal note & verify backup/restore preserves both
        saved = self.api.post("/api/note", {"unit": LISTS, "body": "## My Note\n- O(1) append"})
        self.assertIn("O(1) append", saved["body"])
        self.assertIn("O(1) append", self.api.get(f"/api/reference?unit={LISTS}")["note"])
        snap = self.api.post("/api/backup", {})["backup"]
        self.assertEqual(self.api.post("/api/bookmark", {"unit": LISTS})["bookmarked"], False)
        self.assertEqual(self.api.post("/api/note", {"unit": LISTS, "body": "   "})["body"], "")
        self.api.post("/api/restore", {"backup": snap, "confirm": True})
        restored_ref = self.api.get(f"/api/reference?unit={LISTS}")
        self.assertTrue(restored_ref["bookmarked"])
        self.assertIn("O(1) append", restored_ref["note"])

        # Mock quiz endpoint returns random predict questions & rejects invalid params
        mock_all = self.api.get("/api/mock?stage=all&count=5")
        self.assertEqual(len(mock_all["questions"]), 5)
        mock_s1 = self.api.get("/api/mock?stage=1&count=3")
        self.assertEqual(len(mock_s1["questions"]), 3)
        self.assertTrue(all(q["stage"] == 1 for q in mock_s1["questions"]))
        self.assertEqual(self.api.request("/api/mock?stage=99&count=5")[0], 400)
        self.assertEqual(self.api.request("/api/mock?stage=all&count=50")[0], 400)
        self.assertEqual(self.api.request("/api/bookmark")[0], 405)
        self.assertEqual(self.api.request("/api/note")[0], 405)

    def test_today_level_week_in_progress_and_slide_search(self):
        self.api.post("/api/play", {"unit": LISTS, "action": "unlock"})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st01", "action": "continue"})
        summary = self.api.get("/api/today")
        self.assertGreaterEqual(summary["level"], 1)
        self.assertEqual(summary["level_target"], 50)
        self.assertEqual(summary["level_xp"], summary["xp"] % 50)
        self.assertEqual(len(summary["week_days"]), 7)
        self.assertEqual(sum(1 for d in summary["week_days"] if d["is_today"]), 1)
        self.assertTrue(any(item["id"] == LISTS and item["completed"] == 1 for item in summary["in_progress"]))
        self.assertGreaterEqual(summary["total_completed_steps"], 1)

        slides_all = self.api.get("/api/slides?q=Big-O&stage=all")
        self.assertGreater(slides_all["total"], 0)
        self.assertTrue(slides_all["slides"][0]["heading"])
        slides_s2 = self.api.get("/api/slides?q=Big-O&stage=2")
        self.assertTrue(all(s["stage"] == 2 for s in slides_s2["slides"]))
        self.assertEqual(self.api.request("/api/slides?q=x&stage=99")[0], 400)
        self.assertEqual(self.api.request("/api/slides", method="POST", body={})[0], 405)

    def test_submissions_metadata_analytics_interviews_and_lab(self):
        # Reference metadata exposed from unit.yaml
        ref = self.api.get(f"/api/reference?unit={LISTS}")
        self.assertGreater(ref["estimated_minutes"], 0)
        self.assertTrue(ref["objectives"])
        self.assertTrue(ref["skills"])
        self.assertTrue(ref["references"])
        self.assertTrue(all(r["url"].startswith(("https://", "http://")) for r in ref["references"]))

        # Passing submission persisted and restored via backup
        self.learning.trace_runner = lambda src, stdin="": {
            "status": "passed", "steps": [{"line": 1, "event": "line", "func": "<module>", "stack": [], "stdout": "", "error": None}],
            "truncated": False, "stdout": "", "error": None, "elapsed_ms": 12,
        }
        self.learning.sql_runner = lambda sql, setup_sql="", explain=False: {
            "status": "passed", "elapsed_ms": 18, "error": None,
            "results": [{"sql": sql, "columns": ["name"], "rows": [["Ken"]], "rowcount": -1, "truncated": False, "plan": []}],
        }
        self.learning.inline_runner = lambda src, test_body=None, stdin=None: result("passed", stdout="hi\n")

        self.api.post("/api/play", {"unit": LISTS, "action": "unlock"})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st01", "action": "continue"})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st02", "action": "run", "source": "print(4)", "stdin": ""})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st03", "action": "continue"})
        wrong = (self.store.catalog.steps[f"{LISTS}/st04"]["answer"] + 1) % 4
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st04", "action": "answer", "choice": wrong})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st05", "action": "answer",
                                    "choice": self.store.catalog.steps[f"{LISTS}/st05"]["answer"]})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st06", "action": "continue"})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st07", "action": "order", "order": [2, 1, 0]})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st08", "action": "continue"})
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st09", "action": "answer",
                                    "choice": self.store.catalog.steps[f"{LISTS}/st09"]["answer"]})
        fix_src = "def add_server(servers, name):\n    servers.append(name)\n    return servers  # saved\n"
        self.api.post("/api/play", {"unit": LISTS, "step": f"{LISTS}/st10", "action": "tests", "source": fix_src})
        reopened = self.api.get(f"/api/play?unit={LISTS}&step={LISTS}/st10")["step"]
        self.assertEqual(reopened["submitted_source"], fix_src)

        snap = self.api.post("/api/backup", {})["backup"]
        self.assertIsNotNone(self.api.post("/api/restore", {"backup": snap, "confirm": True})["saved_previous"])
        self.assertEqual(self.api.get(f"/api/play?unit={LISTS}&step={LISTS}/st10")["step"]["submitted_source"], fix_src)

        # Analytics & Today mastery/tracks/weak_spots
        analytics = self.api.get("/api/analytics")
        today = self.api.get("/api/today")
        self.assertEqual(analytics["mastery"]["predict_accuracy"], 67)
        self.assertEqual(today["mastery"]["code_pass_rate"], 100)
        self.assertEqual(len(today["tracks"]), 11)
        self.assertEqual(today["tracks"][0]["id"], "cs-starter")
        self.assertEqual(today["tracks"][0]["group"], "foundation_path")
        self.assertEqual(today["tracks"][0]["next_track_id"], "python-pro")
        track_ids = [t["id"] for t in today["tracks"]]
        self.assertIn("cs-core-deep-dive", track_ids)
        self.assertIn("gpu-k8s-infra", track_ids)
        self.assertIn("k8s-cloud-sre", track_ids)
        self.assertIn("ai-llm-eng", track_ids)
        self.assertIn("coding-interview-prep", track_ids)
        self.assertIn("system-design-prep", track_ids)
        self.assertTrue(any(w["unit_id"] == LISTS for w in today["weak_spots"]))

        # Mistake drill picks st04
        mistakes = self.api.get("/api/mock?stage=all&count=5&mode=mistakes")
        self.assertEqual([q["id"] for q in mistakes["questions"]], [f"{LISTS}/st04"])
        self.assertEqual(self.api.request("/api/mock?mode=invalid")[0], 400)

        # Mock interview endpoints & non-mutating mock/run
        coding = self.api.get("/api/mock/interview?kind=coding&stage=1")
        self.assertEqual(coding["time_limit_minutes"], 30)
        self.assertTrue(coding["problems"])
        sd = self.api.get("/api/mock/interview?kind=system_design")
        self.assertEqual(sd["time_limit_minutes"], 45)
        self.assertEqual(len(sd["scenarios"]), 12)
        exp = self.api.get("/api/mock/interview?kind=explain&stage=1")
        self.assertTrue(exp["prompts"])
        mock_pid = coding["problems"][0]["id"]
        with self.store.transaction() as db:
            before_prog = db.execute("SELECT COUNT(*) FROM step_progress").fetchone()[0]
        mrun = self.api.post("/api/mock/run", {"problem_id": mock_pid, "action": "tests", "source": "def x(): return 1"})
        self.assertTrue(mrun["complete"])
        with self.store.transaction() as db:
            after_prog = db.execute("SELECT COUNT(*) FROM step_progress").fetchone()[0]
        self.assertEqual(before_prog, after_prog)

        # Lab endpoints & validation
        lab = self.api.get("/api/lab")
        self.assertEqual(len(lab["datasets"]), 5)
        self.assertEqual(len(lab["quests"]), 16)
        self.assertEqual(len(lab["python_presets"]), 19)
        self.assertEqual(self.api.post("/api/lab/python", {"source": "print('hi')"})["execution"]["stdout"], "hi\n")
        self.assertEqual(self.api.post("/api/lab/trace", {"source": "x = 1"})["status"], "passed")
        sql_res = self.api.post("/api/lab/sql", {
            "dataset": "ecommerce", "sql": "SELECT name FROM users;", "quest_id": "ec-no-orders",
        })
        self.assertTrue(sql_res["quest_passed"])
        self.assertEqual(self.api.request("/api/lab/sql", method="POST", body={"dataset": "nope", "sql": "SELECT 1"})[0], 400)
        self.assertEqual(self.api.request("/api/lab/sql")[0], 405)

        # Play endpoint exposes unit intro metadata for lecture-first onboarding
        self.api.post("/api/play", {"unit": "s6.m05.u00", "action": "unlock"})
        gpu_intro = self.api.get("/api/play?unit=s6.m05.u00")
        self.assertEqual(gpu_intro["stage"], 6)
        self.assertIn("GPU", gpu_intro["stage_title"])
        self.assertTrue(gpu_intro["module"])
        self.assertTrue(gpu_intro["resources"]["objectives"])
        self.assertGreater(gpu_intro["resources"]["estimated_minutes"], 0)
        self.assertTrue(gpu_intro["resources"]["skills"])
        self.assertTrue(gpu_intro["resources"]["references"])
