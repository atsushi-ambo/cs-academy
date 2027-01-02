import json
import random
from datetime import date, timedelta

from runner.host import with_setup

from .ai import (
    DIFFICULTIES,
    DRILL_KINDS,
    PROVIDER_META,
    SUPPLEMENT_KINDS,
    AIBridge,
    AIError,
    build_ask_prompt,
    build_drill_prompt,
    build_review_prompt,
    build_supplement_prompt,
    extract_json_object,
    load_raw_settings,
    now_iso,
    provider_statuses,
    resolve_provider,
    sanitize_settings,
    save_settings,
    unit_context_block,
    validate_drill,
)
from .content import SOURCE_LIMIT, STDIN_LIMIT, is_parsons_order
from .execution import run_inline, run_problem, run_sql, run_trace
from .fsrs import Grade, Memory, answer_grade, due_date, update
from .lab import (
    CAREER_TRACKS,
    PYTHON_PRESETS,
    SQL_DATASETS,
    SQL_QUESTS,
    SYSTEM_DESIGN_PROMPTS,
    grade_sql_quest,
)

DAILY_REVIEW_LIMIT = 10
CARDS_PER_DAY = 2
LEVEL_STEP_XP = 50
WEEK_LABELS = ("月", "火", "水", "木", "金", "土", "日")


def split_lesson_slides(lesson):
    slides = []
    heading = ""
    buf = []
    in_fence = False
    for line in (lesson or "").splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        if not in_fence and line.startswith("## "):
            body = "\n".join(buf).strip()
            if heading or body:
                slides.append({"heading": heading or "Overview", "body": body})
            heading = line[3:].strip()
            buf = []
            continue
        if not in_fence and line.startswith("# ") and not heading and not buf:
            heading = line[2:].strip()
            continue
        buf.append(line)
    body = "\n".join(buf).strip()
    if heading or body:
        slides.append({"heading": heading or "Overview", "body": body})
    return slides


class RequestError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def expect(condition, message, status=400):
    if not condition:
        raise RequestError(message, status)


def fields(body, *keys):
    expect(set(body) == set(keys), "Invalid request fields")


def allow_fields(body, required, optional=()):
    keys = set(body)
    req = set(required)
    expect(req <= keys <= (req | set(optional)), "Invalid request fields")


def positive_int(value, label="id"):
    expect(type(value) is int and value > 0, f"Invalid {label}")
    return value


def text(value, limit):
    expect(isinstance(value, str), "Expected text")
    try:
        size = len(value.encode("utf-8"))
    except UnicodeError as error:
        raise RequestError("Invalid UTF-8 text") from error
    expect(size <= limit, "Text is too long")
    return value


def choice_index(value, choices):
    expect(type(value) is int and 0 <= value < len(choices), "Invalid choice")
    return value


def progress(db, day, kind, count=1):
    db.execute(
        """INSERT INTO daily_quest VALUES (?, ?, ?) ON CONFLICT(day, kind) DO UPDATE
           SET progress=progress+excluded.progress""", (day, kind, count),
    )


def award(db, key, day, points):
    db.execute("INSERT INTO xp_events VALUES (?, ?, ?) ON CONFLICT(event_key) DO NOTHING",
               (key, day, points))


def streak(db, today):
    active = [date.fromisoformat(row[0]) for row in db.execute(
        "SELECT DISTINCT day FROM xp_events WHERE day <= ? ORDER BY day DESC", (today.isoformat(),)
    )]
    cursor = today - timedelta(days=1) if today not in active else today
    missed = {}
    count = 0
    for learned in active:
        while cursor > learned:
            week = cursor.isocalendar()[:2]
            missed[week] = missed.get(week, 0) + 1
            if missed[week] > 2:
                return count
            cursor -= timedelta(days=1)
        count += 1
        cursor = learned - timedelta(days=1)
    return count


def calendar_days(db, today, span=35):
    start = today - timedelta(days=span - 1)
    totals = {
        row[0]: row[1] for row in db.execute(
            "SELECT day, COALESCE(SUM(points), 0) FROM xp_events "
            "WHERE day >= ? AND day <= ? GROUP BY day",
            (start.isoformat(), today.isoformat()),
        )
    }
    days = []
    for offset in range(span):
        day = (start + timedelta(days=offset)).isoformat()
        points = totals.get(day, 0)
        level = 0 if points <= 0 else 1 if points < 15 else 2 if points < 40 else 3
        days.append({"date": day, "xp": points, "level": level})
    return days


class Learning:
    def __init__(self, store, *, clock=date.today, runner=run_problem,
                 inline_runner=run_inline, trace_runner=run_trace, sql_runner=run_sql,
                 ai_invoker=None):
        self.store = store
        self.catalog = store.catalog
        self.clock = clock
        self.runner = runner
        self.inline_runner = inline_runner
        self.trace_runner = trace_runner
        self.sql_runner = sql_runner
        self.ai = AIBridge(invoker=ai_invoker)

    def playable(self, uid):
        expect(isinstance(uid, str) and uid in self.catalog.play, "Unit not found", 404)
        return self.catalog.units[uid]

    def version(self, uid):
        return self.catalog.units[uid]["version"]

    def completed(self, db):
        return {row["step_id"] for row in db.execute(
            """SELECT p.step_id FROM step_progress AS p
               JOIN steps AS s ON s.id=p.step_id
               JOIN units AS u ON u.id=s.unit_id AND u.version=p.unit_version
               WHERE p.complete=1"""
        )}

    def current(self, uid, done):
        return next((key for key in self.catalog.play[uid] if key not in done), None)

    def skips(self, db):
        return dict(db.execute(
            """SELECT s.unit_id, s.recommend FROM unit_skips AS s
               JOIN units AS u ON u.id=s.unit_id AND u.version=s.unit_version"""
        ))

    def activity(self, db):
        return dict(db.execute(
            """SELECT unit_id, MAX(resumed) FROM (
                   SELECT a.unit_id, a.id AS attempt_id, a.action='resume' AS resumed
                   FROM attempts AS a
                   JOIN units AS u ON u.id=a.unit_id AND u.version=a.unit_version
                   UNION ALL
                   SELECT s.unit_id, NULL, 0 FROM step_progress AS p
                   JOIN steps AS s ON s.id=p.step_id
                   JOIN units AS u ON u.id=s.unit_id AND u.version=p.unit_version
               ) GROUP BY unit_id ORDER BY MAX(attempt_id) DESC, unit_id"""
        ))

    def blockers(self, uid, done, skips, activity):
        if uid in skips or uid in activity:
            return []
        return [key for key in self.catalog.units[uid]["prerequisites"]
                if key in self.catalog.play and key not in skips and self.current(key, done)]

    def require_open(self, db, uid, done):
        blocked = self.blockers(uid, done, self.skips(db), self.activity(db))
        if blocked:
            names = ", ".join(self.catalog.units[key]["title"] for key in blocked)
            raise RequestError(f"Complete or skip first: {names}", 409)

    def reviewed_units(self, db):
        return {row[0] for row in db.execute(
            """SELECT DISTINCT c.unit_id FROM review_logs AS l
               JOIN review_cards AS c ON c.id=l.card_id
               WHERE l.event='due' AND l.grade >= ?""", (Grade.GOOD,),
        )}

    def unit_summary(self, uid, done, skips, activity, reviewed=None):
        sequence = self.catalog.play.get(uid, [])
        count = sum(key in done for key in sequence)
        unit = self.catalog.units[uid]
        is_complete = bool(sequence and count == len(sequence))
        stars = 0
        if is_complete:
            stars = 1
            if reviewed is not None and uid in reviewed:
                has_evidence = any(
                    self.catalog.steps[k]["type"] in {"terminal", "boss", "explain"} and k in done
                    for k in sequence
                )
                stars = 3 if has_evidence else 2
        next_star = {
            0: "ユニットを修了すると ★1",
            1: "Review Arena で復習に正解すると ★2",
            2: "ハンズオンまたは説明を完了すると ★3",
            3: "マスター済み",
        }[stars]
        return {
            "id": uid, "title": unit["title"],
            "total": len(sequence), "completed": count,
            "status": "completed" if is_complete else unit["status"],
            "skipped": uid in skips, "recommend": bool(skips.get(uid)),
            "stars": stars, "next_star": next_star,
            "estimated_minutes": unit.get("estimated_minutes", 0),
            "skills": list(unit.get("skills", [])),
            "blockers": [{"id": key, "title": self.catalog.units[key]["title"]}
                         for key in self.blockers(uid, done, skips, activity)] if sequence else [],
            "placement": uid in self.catalog.placements,
        }

    def bookmarked_units(self, db):
        return {row[0] for row in db.execute("SELECT unit_id FROM unit_bookmarks")}

    def unit_note(self, db, uid):
        row = db.execute("SELECT body FROM unit_notes WHERE unit_id=?", (uid,)).fetchone()
        return row["body"] if row else ""

    def path(self, db):
        done, skips, activity = self.completed(db), self.skips(db), self.activity(db)
        reviewed = self.reviewed_units(db)
        bookmarks = self.bookmarked_units(db)
        stages = {number: {"number": number, "title": title, "modules": [],
                           "completed_units": 0, "playable_units": 0, "remaining_minutes": 0}
                  for number, title in self.catalog.stages.items()}
        modules = {}
        for mid, module in self.catalog.modules.items():
            modules[mid] = {"id": mid, "title": module["title"], "units": []}
            stages[module["stage"]]["modules"].append(modules[mid])
        for uid, unit in self.catalog.units.items():
            summary = self.unit_summary(uid, done, skips, activity, reviewed)
            summary["bookmarked"] = uid in bookmarks
            modules[unit["module_id"]]["units"].append(summary)
            if summary["total"]:
                stage = stages[self.catalog.modules[unit["module_id"]]["stage"]]
                stage["playable_units"] += 1
                if summary["status"] == "completed":
                    stage["completed_units"] += 1
                else:
                    stage["remaining_minutes"] += summary["estimated_minutes"]
        return {"stages": list(stages.values())}

    def reference(self, db, uid):
        unit = self.playable(uid)
        return {
            "title": unit["title"],
            **self.catalog.resources[uid],
            "bookmarked": uid in self.bookmarked_units(db),
            "note": self.unit_note(db, uid),
            "supplements": self.unit_supplements(db, uid),
            "drills": self.unit_drills(db, uid),
        }

    def toggle_bookmark(self, db, body, today):
        fields(body, "unit")
        uid = body["unit"]
        self.playable(uid)
        exists = db.execute("SELECT 1 FROM unit_bookmarks WHERE unit_id=?", (uid,)).fetchone()
        if exists:
            db.execute("DELETE FROM unit_bookmarks WHERE unit_id=?", (uid,))
            return {"unit": uid, "bookmarked": False}
        db.execute("INSERT INTO unit_bookmarks (unit_id, created_at) VALUES (?, ?)", (uid, now_iso()))
        return {"unit": uid, "bookmarked": True}

    def save_unit_note(self, db, body, today):
        fields(body, "unit", "body")
        uid = body["unit"]
        self.playable(uid)
        content = text(body["body"], SOURCE_LIMIT)
        if not content.strip():
            db.execute("DELETE FROM unit_notes WHERE unit_id=?", (uid,))
            return {"unit": uid, "body": ""}
        db.execute(
            "INSERT INTO unit_notes (unit_id, body, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(unit_id) DO UPDATE SET body=excluded.body, updated_at=excluded.updated_at",
            (uid, content, now_iso()),
        )
        return {"unit": uid, "body": content}

    def mock_quiz(self, db, stage="all", count="5", mode="random"):
        stage_filter = None
        if stage != "all":
            expect(isinstance(stage, str) and stage.isdigit() and int(stage) in self.catalog.stages,
                   "Invalid stage filter")
            stage_filter = int(stage)
        expect(isinstance(count, str) and count.isdigit() and 1 <= int(count) <= 15,
               "Invalid question count")
        expect(mode in ("random", "mistakes"), "Invalid quiz mode")
        limit = int(count)
        mistake_scores = {}
        if mode == "mistakes":
            for sid, cnt in db.execute(
                "SELECT step_id, COUNT(*) FROM attempts "
                "WHERE action='answer' AND result='wrong' GROUP BY step_id"
            ):
                mistake_scores[sid] = mistake_scores.get(sid, 0) + cnt
            for cid, cnt in db.execute(
                "SELECT card_id, COUNT(*) FROM review_logs WHERE grade=1 GROUP BY card_id"
            ):
                mistake_scores[cid] = mistake_scores.get(cid, 0) + cnt
        pool = []
        for uid, step_ids in self.catalog.play.items():
            unit = self.catalog.units[uid]
            stage_num = self.catalog.modules[unit["module_id"]]["stage"]
            if stage_filter is not None and stage_num != stage_filter:
                continue
            for sid in step_ids:
                if mode == "mistakes" and sid not in mistake_scores:
                    continue
                step = self.catalog.steps[sid]
                if step["type"] == "predict":
                    pool.append({
                        "id": sid,
                        "unit_id": uid,
                        "unit_title": unit["title"],
                        "stage": stage_num,
                        "title": step.get("title", "What will Python print?"),
                        "code": step.get("code"),
                        "choices": [item["text"] for item in step["choices"]],
                        "why": [item["why"] for item in step["choices"]],
                        "answer": step["answer"],
                    })
        if mode == "mistakes":
            pool.sort(key=lambda item: (-mistake_scores.get(item["id"], 0), item["id"]))
            picked = pool[:limit]
        else:
            picked = random.sample(pool, min(limit, len(pool))) if pool else []
        return {"stage": stage, "mode": mode, "total_available": len(pool), "questions": picked}

    def mock_interview(self, db, kind="coding", stage="all"):
        expect(kind in ("coding", "system_design", "explain"), "Invalid interview kind")
        stage_filter = None
        if stage != "all":
            expect(isinstance(stage, str) and stage.isdigit() and int(stage) in self.catalog.stages,
                   "Invalid stage filter")
            stage_filter = int(stage)
        if kind == "system_design":
            return {"kind": kind, "time_limit_minutes": 45, "scenarios": SYSTEM_DESIGN_PROMPTS}
        if kind == "explain":
            pool = []
            for uid, step_ids in self.catalog.play.items():
                unit = self.catalog.units[uid]
                snum = self.catalog.modules[unit["module_id"]]["stage"]
                if stage_filter is not None and snum != stage_filter:
                    continue
                for sid in step_ids:
                    step = self.catalog.steps[sid]
                    if step["type"] == "explain":
                        pool.append({
                            "id": sid, "unit_id": uid, "unit_title": unit["title"], "stage": snum,
                            "title": self.step_title(sid), "prompt": step["prompt"],
                            "rubric": list(step["rubric"]),
                        })
            picked = random.sample(pool, min(3, len(pool))) if pool else []
            return {"kind": kind, "time_limit_minutes": 15, "prompts": picked}
        pool = []
        for uid, step_ids in self.catalog.play.items():
            unit = self.catalog.units[uid]
            snum = self.catalog.modules[unit["module_id"]]["stage"]
            if stage_filter is not None:
                if snum != stage_filter:
                    continue
            elif snum not in (1, 2):
                continue
            for sid in step_ids:
                step = self.catalog.steps[sid]
                if step["type"] == "code" and sid in self.catalog.problems:
                    prob = self.catalog.problems[sid]
                    if prob.test_body:
                        pool.append({
                            "id": sid, "unit_id": uid, "unit_title": unit["title"], "stage": snum,
                            "title": self.step_title(sid), "task": step.get("task", ""),
                            "starter": prob.starter, "hints": list(prob.hints),
                        })
        picked = random.sample(pool, min(2, len(pool))) if pool else []
        return {"kind": kind, "time_limit_minutes": 30, "problems": picked}

    def mock_run(self, db, body, today):
        allow_fields(body, ("problem_id", "action", "source"), ("stdin",))
        pid = body["problem_id"]
        action = body["action"]
        expect(isinstance(pid, str) and pid in self.catalog.problems, "Problem not found", 404)
        expect(action in ("run", "tests"), "Invalid mock action")
        source = text(body["source"], SOURCE_LIMIT)
        if action == "tests":
            expect(bool(self.catalog.problems[pid].test_body), "This problem has no test suite")
            res = self.runner(pid, source)
        else:
            stdin = text(body.get("stdin", ""), STDIN_LIMIT)
            res = self.runner(pid, source, stdin)
        return {"execution": res, "complete": action == "tests" and res.get("status") == "passed"}

    def lab_info(self, db):
        datasets = [
            {k: v for k, v in ds.items() if k != "setup_sql"}
            for ds in SQL_DATASETS.values()
        ]
        quests = [
            {
                "id": q["id"], "dataset": q["dataset"], "title": q["title"],
                "difficulty": q["difficulty"], "prompt": q["prompt"],
                "hint": q["hint"], "solution_sql": q["solution_sql"],
                "expected_columns": q["expected_columns"],
            }
            for q in SQL_QUESTS
        ]
        return {"datasets": datasets, "quests": quests, "python_presets": PYTHON_PRESETS}

    def lab_python(self, db, body, today):
        allow_fields(body, ("source",), ("stdin",))
        source = text(body["source"], SOURCE_LIMIT)
        stdin = text(body.get("stdin", ""), STDIN_LIMIT)
        res = self.inline_runner(source, stdin=stdin)
        return {"execution": res}

    def lab_trace(self, db, body, today):
        allow_fields(body, ("source",), ("stdin", "step"))
        source = text(body["source"], SOURCE_LIMIT)
        stdin = text(body.get("stdin", ""), STDIN_LIMIT)
        step_id = body.get("step")
        if step_id is not None:
            expect(isinstance(step_id, str), "Invalid step ID")
            problem = self.catalog.problems.get(step_id)
            if problem and problem.setup:
                source = with_setup(source, problem.setup)
        return self.trace_runner(source, stdin=stdin)

    def lab_sql(self, db, body, today):
        allow_fields(body, ("dataset", "sql"), ("explain", "quest_id"))
        ds_id = body["dataset"]
        expect(isinstance(ds_id, str) and ds_id in SQL_DATASETS, "Invalid SQL dataset")
        sql_source = text(body["sql"], SOURCE_LIMIT)
        explain = bool(body.get("explain", False))
        quest_id = body.get("quest_id")
        quest = None
        if quest_id is not None:
            quest = next((q for q in SQL_QUESTS if q["id"] == quest_id), None)
            expect(quest is not None, "SQL quest not found", 404)
            expect(quest["dataset"] == ds_id, "Quest does not match dataset")
        res = self.sql_runner(sql_source, setup_sql=SQL_DATASETS[ds_id]["setup_sql"], explain=explain)
        if quest is not None and res.get("status") == "passed":
            passed, message = grade_sql_quest(quest, res.get("results", []))
            res = {**res, "quest_id": quest["id"], "quest_passed": passed, "quest_feedback": message}
        elif quest is not None:
            res = {**res, "quest_id": quest["id"], "quest_passed": False,
                   "quest_feedback": res.get("error") or "SQL の実行に失敗しました。"}
        return res

    def _compute_analytics(self, db, units, done):
        total_steps = sum(len(seq) for seq in self.catalog.play.values())
        total_minutes = sum(u.get("estimated_minutes", 0) for u in units.values())
        completed_minutes = sum(
            u.get("estimated_minutes", 0) for u in units.values() if u["status"] == "completed"
        )
        p_total, p_ok = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(result='correct'), 0) FROM attempts WHERE action='answer'"
        ).fetchone()
        c_total, c_ok = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(result='passed'), 0) FROM attempts WHERE action='tests'"
        ).fetchone()
        r_total, r_ok = db.execute(
            "SELECT COUNT(*), COALESCE(SUM(grade>=3), 0) FROM review_logs WHERE event='due'"
        ).fetchone()
        mastery = {
            "completed_steps": len(done),
            "total_steps": total_steps,
            "completed_minutes": completed_minutes,
            "total_minutes": total_minutes,
            "predict_accuracy": round(100 * p_ok / p_total) if p_total else None,
            "predict_attempts": p_total,
            "code_pass_rate": round(100 * c_ok / c_total) if c_total else None,
            "code_attempts": c_total,
            "review_retention": round(100 * r_ok / r_total) if r_total else None,
            "review_attempts": r_total,
        }
        struggle = {}
        for uid, cnt in db.execute(
            "SELECT s.unit_id, COALESCE(SUM(p.failures), 0) FROM step_progress AS p "
            "JOIN steps AS s ON s.id=p.step_id WHERE p.failures > 0 GROUP BY s.unit_id"
        ):
            if uid in units:
                entry = struggle.setdefault(uid, {"failures": 0, "wrong": 0})
                entry["failures"] += cnt
        for uid, cnt in db.execute(
            "SELECT unit_id, COUNT(*) FROM attempts WHERE action='answer' AND result='wrong' GROUP BY unit_id"
        ):
            if uid in units:
                entry = struggle.setdefault(uid, {"failures": 0, "wrong": 0})
                entry["wrong"] += cnt
        for uid, cnt in db.execute(
            "SELECT c.unit_id, COUNT(*) FROM review_logs AS l "
            "JOIN review_cards AS c ON c.id=l.card_id WHERE l.grade=1 GROUP BY c.unit_id"
        ):
            if uid in units:
                entry = struggle.setdefault(uid, {"failures": 0, "wrong": 0})
                entry["wrong"] += cnt
        weak_spots = []
        for uid, counts in sorted(
            struggle.items(),
            key=lambda pair: (-(pair[1]["failures"] * 2 + pair[1]["wrong"]), pair[0]),
        )[:8]:
            reasons = []
            if counts["failures"]:
                reasons.append(f"テスト失敗 {counts['failures']}回")
            if counts["wrong"]:
                reasons.append(f"四択/復習ミス {counts['wrong']}回")
            weak_spots.append({
                "unit_id": uid,
                "unit_title": units[uid]["title"],
                "stage": self.catalog.modules[self.catalog.units[uid]["module_id"]]["stage"],
                "failures": counts["failures"],
                "wrong_answers": counts["wrong"],
                "reason": " · ".join(reasons),
            })
        tracks_by_id = {track["id"]: track for track in CAREER_TRACKS}
        tracks = []
        for track in CAREER_TRACKS:
            valid = [u for u in track["units"] if u in units]
            done_count = sum(1 for u in valid if units[u]["status"] == "completed")
            next_uid = next((u for u in valid if units[u]["status"] != "completed"),
                            valid[0] if valid else None)
            next_tid = track.get("next_track_id")
            next_track = tracks_by_id.get(next_tid) if next_tid else None
            tracks.append({
                "id": track["id"],
                "group": track.get("group", "specialist"),
                "badge": track.get("badge", ""),
                "prereq_note": track.get("prereq_note", ""),
                "next_track_id": next_tid,
                "next_track_title": next_track["title"] if next_track else None,
                "title": track["title"],
                "subtitle": track["subtitle"],
                "completed": done_count,
                "total": len(valid),
                "percent": round(100 * done_count / len(valid)) if valid else 0,
                "next_unit_id": next_uid,
            })
        return mastery, weak_spots, tracks

    def analytics(self, db, today):
        done, skips, activity = self.completed(db), self.skips(db), self.activity(db)
        reviewed_set = self.reviewed_units(db)
        units = {uid: self.unit_summary(uid, done, skips, activity, reviewed_set)
                 for uid in self.catalog.units if uid in self.catalog.play}
        mastery, weak_spots, tracks = self._compute_analytics(db, units, done)
        return {"mastery": mastery, "weak_spots": weak_spots, "tracks": tracks}

    def slides_search(self, db, q="", stage="all"):
        stage_filter = None
        if stage != "all":
            expect(isinstance(stage, str) and stage.isdigit() and int(stage) in self.catalog.stages,
                   "Invalid stage filter")
            stage_filter = int(stage)
        query = text(q, 200).strip()
        needle = query.lower()
        matches = []
        for uid in self.catalog.play:
            unit = self.catalog.units[uid]
            stage_num = self.catalog.modules[unit["module_id"]]["stage"]
            if stage_filter is not None and stage_num != stage_filter:
                continue
            res = self.catalog.resources.get(uid, {})
            slides = split_lesson_slides(res.get("lesson", ""))
            vocab_hay = " ".join(f"{v['en']} {v['ja']}" for v in res.get("vocab", [])).lower()
            unit_hay = f"{uid} {unit['title']}".lower()
            for idx, slide in enumerate(slides):
                hay = f"{unit_hay} {slide['heading']} {slide['body']} {vocab_hay}".lower()
                if not needle or needle in hay:
                    matches.append({
                        "unit_id": uid,
                        "unit_title": unit["title"],
                        "stage": stage_num,
                        "slide_index": idx,
                        "total_slides": len(slides),
                        "heading": slide["heading"],
                        "body": slide["body"][:260],
                    })
        return {"query": query, "stage": stage, "total": len(matches), "slides": matches[:40]}

    def vocab(self, db):
        entries = []
        stages = [{"number": num, "title": title} for num, title in self.catalog.stages.items()]
        for uid in self.catalog.play:
            unit = self.catalog.units[uid]
            stage_num = self.catalog.modules[unit["module_id"]]["stage"]
            for term in self.catalog.resources.get(uid, {}).get("vocab", []):
                entries.append({
                    "stage": stage_num,
                    "unit_id": uid,
                    "unit_title": unit["title"],
                    "en": term["en"],
                    "ja": term["ja"],
                })
        return {"stages": stages, "terms": entries}

    def rank_for(self, units):
        by_stage = {}
        for uid, unit in units.items():
            stage = self.catalog.modules[self.catalog.units[uid]["module_id"]]["stage"]
            by_stage.setdefault(stage, []).append(unit["status"] == "completed")
        cleared = sum(1 for statuses in by_stage.values() if statuses and all(statuses))
        if cleared >= 7:
            return "Staff"
        if cleared >= 5:
            return "Senior"
        if cleared >= 3:
            return "Mid"
        if cleared >= 1:
            return "Junior"
        return "Intern"

    def today(self, db, today):
        day = today.isoformat()
        done, skips, activity = self.completed(db), self.skips(db), self.activity(db)
        reviewed_set = self.reviewed_units(db)
        units = {uid: self.unit_summary(uid, done, skips, activity, reviewed_set)
                 for uid in self.catalog.units if uid in self.catalog.play}
        open_units = {uid: unit for uid, unit in units.items() if not unit["blockers"]}
        unfinished = {uid: unit for uid, unit in open_units.items()
                      if unit["status"] != "completed" and (uid not in skips or activity.get(uid))}
        candidates = [*activity, *unfinished]
        selected = next((unfinished[uid] for uid in candidates if uid in unfinished), None)
        if selected is None:
            selected = next((open_units[uid] for uid in [*activity, *open_units]
                             if uid in open_units and uid not in skips), None)
        remaining = [key for uid in unfinished for key in self.catalog.play[uid] if key not in done]
        code_remaining = sum(self.catalog.steps[key]["type"] in {"fix", "code"} for key in remaining)
        quest = dict(db.execute("SELECT kind, progress FROM daily_quest WHERE day=?", (day,)))
        due = len(self.due(db, day))
        reviewed = min(DAILY_REVIEW_LIMIT, quest.get("review", 0))
        steps = quest.get("step", 0)
        code = quest.get("code", 0)
        completed_units = sum(1 for unit in units.values() if unit["status"] == "completed")
        stage_progress = {
            num: {"number": num, "title": title, "completed": 0, "playable": 0}
            for num, title in self.catalog.stages.items()
        }
        for uid, unit in units.items():
            snum = self.catalog.modules[self.catalog.units[uid]["module_id"]]["stage"]
            stage_progress[snum]["playable"] += 1
            if unit["status"] == "completed":
                stage_progress[snum]["completed"] += 1
        bookmarks = [
            {
                "id": row[0],
                "title": self.catalog.units[row[0]]["title"],
                "stage": self.catalog.modules[self.catalog.units[row[0]]["module_id"]]["stage"],
                "status": units[row[0]]["status"],
            }
            for row in db.execute("SELECT unit_id FROM unit_bookmarks ORDER BY created_at DESC, unit_id")
            if row[0] in units
        ]
        xp_total = db.execute("SELECT COALESCE(SUM(points), 0) FROM xp_events").fetchone()[0]
        monday = today - timedelta(days=today.weekday())
        week_totals = {
            row[0]: row[1] for row in db.execute(
                "SELECT day, COALESCE(SUM(points), 0) FROM xp_events WHERE day >= ? AND day <= ? GROUP BY day",
                (monday.isoformat(), (monday + timedelta(days=6)).isoformat()),
            )
        }
        week_days = []
        for offset, label in enumerate(WEEK_LABELS):
            day_obj = monday + timedelta(days=offset)
            day_iso = day_obj.isoformat()
            pts = week_totals.get(day_iso, 0)
            week_days.append({
                "label": label,
                "date": day_iso,
                "xp": pts,
                "done": pts > 0,
                "is_today": day_obj == today,
            })
        in_progress_order = list(dict.fromkeys([*activity, *units]))
        in_progress = [
            {
                "id": uid,
                "title": units[uid]["title"],
                "stage": self.catalog.modules[self.catalog.units[uid]["module_id"]]["stage"],
                "completed": units[uid]["completed"],
                "total": units[uid]["total"],
                "percent": round(100 * units[uid]["completed"] / units[uid]["total"]),
            }
            for uid in in_progress_order
            if uid in units and 0 < units[uid]["completed"] < units[uid]["total"]
        ][:6]
        mastery, weak_spots, tracks = self._compute_analytics(db, units, done)
        return {
            "unit": selected, "recommended": [unit for unit in open_units.values() if unit["recommend"]],
            "xp": xp_total,
            "level": 1 + xp_total // LEVEL_STEP_XP,
            "level_xp": xp_total % LEVEL_STEP_XP,
            "level_target": LEVEL_STEP_XP,
            "total_completed_steps": len(done),
            "week_days": week_days,
            "in_progress": in_progress,
            "mastery": mastery,
            "weak_spots": weak_spots,
            "tracks": tracks,
            "rank": self.rank_for(units),
            "completed_units": completed_units, "playable_units": len(units),
            "stage_progress": list(stage_progress.values()),
            "bookmarks": bookmarks,
            "streak": streak(db, today), "due": due, "date": day,
            "calendar": calendar_days(db, today),
            "quests": {
                "step": {"progress": steps, "target": min(3, steps + len(remaining))},
                "code": {"progress": code, "target": min(1, code + code_remaining)},
                "review": {"progress": reviewed, "target": min(DAILY_REVIEW_LIMIT, due + reviewed)},
            },
        }

    def step_view(self, db, uid, selected=None):
        unit = self.playable(uid)
        done = self.completed(db)
        self.require_open(db, uid, done)
        sequence = self.catalog.play[uid]
        current = self.current(uid, done)
        completed = [
            {"id": key, "title": f"{index}. {self.step_title(key)}"}
            for index, key in enumerate(sequence, 1) if key in done
        ]
        expect(selected is None or (selected in sequence and selected in done),
               "This step is not completed", 404)
        key = current if selected is None else selected
        steps_overview = [
            {
                "id": sid,
                "index": idx,
                "type": self.catalog.steps[sid]["type"],
                "title": self.step_title(sid),
                "complete": sid in done,
                "current": sid == current,
            }
            for idx, sid in enumerate(sequence, 1)
        ]
        res = self.catalog.resources.get(uid, {})
        module_info = self.catalog.modules[unit["module_id"]]
        stage_num = module_info["stage"]
        result = {
            "step": None,
            "unit": unit["title"],
            "stage": stage_num,
            "stage_title": self.catalog.stages.get(stage_num, ""),
            "module": module_info["title"],
            "completed_steps": completed,
            "steps": steps_overview,
            "total": len(sequence),
            "resources": {
                "lesson": res.get("lesson", ""),
                "handson": res.get("handson", ""),
                "vocab": res.get("vocab", []),
                "objectives": res.get("objectives", []),
                "estimated_minutes": res.get("estimated_minutes", unit.get("estimated_minutes", 0)),
                "skills": res.get("skills", []),
                "references": res.get("references", []),
            },
        }
        if key is None:
            return result
        raw = self.catalog.steps[key]
        view = {key: raw[key] for key in ("type", "body", "code", "task", "prompt", "rubric") if key in raw}
        view.update(id=key, title=self.step_title(key), complete=key in done)
        state = self.state(db, uid, key)
        if "choices" in raw:
            view["choices"] = [item["text"] for item in raw["choices"]]
            if view["complete"]:
                view["feedback"] = self.feedback(raw, True)
        if raw["type"] == "parsons":
            view["lines"] = raw["lines"] if view["complete"] else list(reversed(raw["lines"]))
        if raw["type"] == "explain":
            view["response"] = self.step_note(db, uid, key)
        if raw["type"] == "terminal":
            view["guide"] = self.catalog.resources[uid].get("handson", "")
            view["check"] = raw["check"]
            view["notes"] = self.step_note(db, uid, key)
        if raw["type"] == "boss":
            spec = self.boss_spec(uid, raw)
            view.update(
                time_limit_minutes=spec["time_limit_minutes"],
                pass_rule=spec["pass_rule"],
                minimum_correct=spec["minimum_correct"],
                questions=[self.question(q) for q in spec["questions"]],
                problems=spec["problems"],
            )
        if raw["type"] == "try" and "check" in raw:
            view["check"] = raw["check"]
        if key in self.catalog.problems:
            problem = self.catalog.problems[key]
            view.update(starter=problem.starter, tests=bool(problem.test_body),
                        submitted_source=self.step_submission(db, uid, key),
                        can_open_solution=bool(
                            problem.solution and (view["complete"] or state["failures"] >= 3)
                        ),
                        failures=state["failures"])
        hints = self.hints(key)
        view.update(hints=list(hints[:state["hints"]]), max_hints=len(hints))
        return {**result, "step": view, "index": sequence.index(key) + 1}

    def step_note(self, db, uid, key):
        row = db.execute(
            "SELECT body FROM step_notes WHERE step_id=? AND unit_version=?",
            (key, self.version(uid)),
        ).fetchone()
        return row["body"] if row else ""

    def step_submission(self, db, uid, key):
        row = db.execute(
            "SELECT source FROM step_submissions WHERE step_id=? AND unit_version=?",
            (key, self.version(uid)),
        ).fetchone()
        return row["source"] if row else None

    def save_note(self, db, uid, key, day, body):
        db.execute(
            """INSERT INTO step_notes (step_id, unit_version, day, body) VALUES (?, ?, ?, ?)
               ON CONFLICT(step_id, unit_version) DO UPDATE SET day=excluded.day, body=excluded.body""",
            (key, self.version(uid), day, body),
        )

    def boss_spec(self, uid, raw):
        questions = []
        problems = []
        for ref in raw["draws_from"]:
            ref_key = f"{uid}/{ref}"
            ref_step = self.catalog.steps[ref_key]
            if ref_step["type"] == "predict":
                questions.append(ref_key)
            elif ref_step["type"] in {"fix", "code"}:
                problems.append({
                    "id": ref_key,
                    "title": self.step_title(ref_key),
                    "task": ref_step.get("task", ""),
                    "starter": self.catalog.problems[ref_key].starter,
                })
        for idx, item in enumerate(raw.get("plus", [])):
            plus_key = f"{uid}/{raw['id']}/plus-{idx}"
            problems.append({
                "id": plus_key,
                "title": item.get("title", f"Boss challenge {idx + 1}"),
                "task": item.get("task", ""),
                "starter": self.catalog.problems[plus_key].starter,
            })
        minimum = max(1, len(questions) - 1) if len(questions) >= 4 else len(questions)
        return {
            "questions": questions,
            "problems": problems,
            "minimum_correct": minimum,
            "time_limit_minutes": raw.get("time_limit_minutes", 15),
            "pass_rule": raw.get("pass_rule", ""),
        }

    def step_title(self, key):
        return self.catalog.steps[key].get("title", "What will Python print?")

    def state(self, db, uid, key):
        return db.execute(
            "SELECT * FROM step_progress WHERE step_id=? AND unit_version=?", (key, self.version(uid))
        ).fetchone() or {"complete": 0, "failures": 0, "hints": 0}

    def hints(self, key):
        if key in self.catalog.problems:
            return self.catalog.problems[key].hints
        return self.catalog.steps[key].get("hint_levels", ())

    def attempt(self, db, uid, key, day, action, result, answer=None):
        db.execute(
            """INSERT INTO attempts (unit_id, step_id, unit_version, day, action, result, answer)
               VALUES (?, ?, ?, ?, ?, ?, ?)""", (uid, key, self.version(uid), day, action, result, answer),
        )

    def record_resumed_progress(self, db, uid, key, day):
        db.execute(
            """INSERT INTO attempts (unit_id, step_id, unit_version, day, action, result)
               SELECT s.unit_id, ?, s.unit_version, ?, 'resume', 'progress'
               FROM unit_skips AS s WHERE s.unit_id=? AND s.unit_version=? AND NOT EXISTS (
                   SELECT 1 FROM attempts AS a WHERE a.unit_id=s.unit_id
                   AND a.unit_version=s.unit_version AND a.action='resume'
               )""", (key, day, uid, self.version(uid)),
        )

    def complete(self, db, uid, key, day, points):
        db.execute(
            """INSERT INTO step_progress (step_id, unit_version, complete) VALUES (?, ?, 1)
               ON CONFLICT(step_id, unit_version) DO UPDATE SET complete=1""", (key, self.version(uid)),
        )
        self.record_resumed_progress(db, uid, key, day)
        if points:
            award(db, f"step:{key}:{self.version(uid)}", day, points)
        progress(db, day, "step")
        if self.current(uid, self.completed(db)) is None:
            db.execute("UPDATE unit_skips SET recommend=0 WHERE unit_id=? AND unit_version=?",
                       (uid, self.version(uid)))
            vocab = [card_id for card_id, card in self.catalog.cards.items()
                     if card["unit"] == uid and card["kind"] == "vocab"]
            self.queue_cards(db, vocab, date.fromisoformat(day) + timedelta(days=1))

    def play(self, db, body, today):
        uid, action = body.get("unit"), body.get("action")
        self.playable(uid)
        done = self.completed(db)
        if action == "unlock":
            fields(body, "unit", "action")
            target = self.current(uid, done) or self.catalog.play[uid][0]
            self.attempt(db, uid, target, today.isoformat(), "start", "opened")
            return {"unlocked": True, "unit": uid}
        self.require_open(db, uid, done)
        current = self.current(uid, done)
        if action == "start":
            fields(body, "unit", "action")
            if current:
                self.attempt(db, uid, current, today.isoformat(), action, "opened")
            return {"started": current is not None}

        key = body.get("step")
        expect(isinstance(key, str) and key in self.catalog.play[uid], "Step not found", 404)
        expect(isinstance(action, str), "Invalid action")
        step = self.catalog.steps[key]
        kind, day = step["type"], today.isoformat()
        state = self.state(db, uid, key)
        problem = self.catalog.problems.get(key)

        if action == "solution":
            fields(body, "unit", "step", "action")
            expect(problem and problem.solution and (state["complete"] or state["failures"] >= 3),
                   "The solution is still locked", 409)
            return {"solution": problem.solution, "explanation": problem.explanation}

        expect(key == current, "Refresh Play to resume from the current step", 409)
        if action == "hint":
            fields(body, "unit", "step", "action", "level")
            hints, level = self.hints(key), body["level"]
            expect(type(level) is int and 1 <= level <= min(len(hints), state["hints"] + 1),
                   "Invalid hint level")
            db.execute(
                """INSERT INTO step_progress (step_id, unit_version, hints) VALUES (?, ?, ?)
                   ON CONFLICT(step_id, unit_version) DO UPDATE SET hints=MAX(hints, excluded.hints)
                """, (key, self.version(uid), level),
            )
            if level > state["hints"]:
                self.record_resumed_progress(db, uid, key, day)
            return {"hint": hints[level - 1]}

        if kind == "read" and action == "continue":
            fields(body, "unit", "step", "action")
            self.attempt(db, uid, key, day, action, "read")
            self.complete(db, uid, key, day, 2)
            return {"complete": True}
        if kind == "explain" and action == "explain":
            fields(body, "unit", "step", "action", "response", "self_checked")
            response = text(body["response"], STDIN_LIMIT)
            expect(bool(response.strip()), "Write your explanation first")
            expect(body["self_checked"] is True, "Check your explanation against the rubric")
            self.save_note(db, uid, key, day, response)
            self.attempt(db, uid, key, day, action, "self-checked")
            self.complete(db, uid, key, day, 2)
            return {"complete": True}
        if kind == "terminal" and action == "terminal":
            fields(body, "unit", "step", "action", "notes", "self_checked")
            notes = text(body["notes"], STDIN_LIMIT)
            expect(body["self_checked"] is True, "Confirm the hands-on check first")
            if notes.strip():
                self.save_note(db, uid, key, day, notes)
            self.attempt(db, uid, key, day, action, "self-checked")
            self.complete(db, uid, key, day, 10)
            return {"complete": True}
        if kind == "boss" and action == "boss":
            fields(body, "unit", "step", "action", "answers", "sources")
            spec = self.boss_spec(uid, step)
            answers = body["answers"]
            expect(isinstance(answers, list) and len(answers) == len(spec["questions"]),
                   "Answer every question")
            sources = body["sources"]
            expected_ids = [item["id"] for item in spec["problems"]]
            expect(isinstance(sources, dict) and set(sources) == set(expected_ids),
                   "Submit code for every boss problem")
            correct = 0
            for q_key, answer in zip(spec["questions"], answers, strict=True):
                q_step = self.catalog.steps[q_key]
                correct += choice_index(answer, q_step["choices"]) == q_step["answer"]
            executions = []
            for prob_id in expected_ids:
                result = self.runner(prob_id, text(sources[prob_id], SOURCE_LIMIT))
                if result["status"] == "unavailable":
                    return {"status": "unavailable", "execution": result}
                executions.append({"id": prob_id, **result})
            code_passed = all(item["status"] == "passed" for item in executions)
            passed = code_passed and correct >= spec["minimum_correct"]
            self.attempt(db, uid, key, day, action, "passed" if passed else "failed")
            if passed:
                self.complete(db, uid, key, day, 25)
                if expected_ids:
                    progress(db, day, "code")
            return {
                "complete": passed, "correct": correct, "questions": len(spec["questions"]),
                "minimum_correct": spec["minimum_correct"], "code_passed": code_passed,
                "executions": executions,
            }
        if kind == "predict" and action == "answer":
            fields(body, "unit", "step", "action", "choice")
            answer = choice_index(body["choice"], step["choices"])
            correct = answer == step["answer"]
            self.attempt(db, uid, key, day, action, "correct" if correct else "wrong", answer)
            if key in self.catalog.cards:
                self.schedule(db, key, today, "practice", answer_grade(correct, state["hints"]))
            self.complete(db, uid, key, day, max(1, 5 - state["hints"]) if correct else 2)
            return {"complete": True, **self.feedback(step, correct)}
        if kind == "parsons" and action == "order":
            fields(body, "unit", "step", "action", "order")
            order = body["order"]
            line_count = len(step["lines"])
            expect(is_parsons_order(order, line_count), "Use each line exactly once")
            authored_order = [line_count - 1 - index for index in order]
            correct = (authored_order == list(range(line_count))
                       or authored_order in step.get("accepted_orders", []))
            self.attempt(db, uid, key, day, action, "correct" if correct else "wrong")
            if correct:
                self.complete(db, uid, key, day, 5)
            return {"complete": correct, "stdout": step["expected_stdout"] if correct else ""}

        expect(problem is not None and (action == "run" or (action == "tests" and problem.test_body)),
               "Invalid action for this step")
        return self.run(db, body, uid, key, step, action, state, day)

    def run(self, db, body, uid, key, step, action, state, day):
        if action == "run":
            fields(body, "unit", "step", "action", "source", "stdin")
            source = text(body["source"], SOURCE_LIMIT)
            result = self.runner(key, source, text(body["stdin"], STDIN_LIMIT))
            complete = False
            if step["type"] == "try" and result["status"] == "passed":
                check = step["check"]
                stdout = result["stdout"]
                if "stdout_line" in check:
                    complete = check["stdout_line"] in stdout.splitlines()
                else:
                    complete = check["stdout_contains"] in stdout
            if result["status"] != "unavailable":
                self.attempt(db, uid, key, day, action, result["status"])
            if complete:
                self.complete(db, uid, key, day, 0)
            return {**result, "complete": complete}

        fields(body, "unit", "step", "action", "source")
        submitted_source = text(body["source"], SOURCE_LIMIT)
        result = self.runner(key, submitted_source)
        status = result["status"]
        failures = state["failures"]
        if status != "unavailable":
            self.attempt(db, uid, key, day, action, status)
            if status == "passed":
                db.execute(
                    """INSERT INTO step_submissions (step_id, unit_version, source, passed_at)
                       VALUES (?, ?, ?, ?)
                       ON CONFLICT(step_id, unit_version)
                       DO UPDATE SET source=excluded.source, passed_at=excluded.passed_at""",
                    (key, self.version(uid), submitted_source, now_iso()),
                )
                self.complete(db, uid, key, day, 15 - 3 * state["hints"])
                progress(db, day, "code")
            else:
                failures += 1
                db.execute(
                    """INSERT INTO step_progress (step_id, unit_version, failures) VALUES (?, ?, 1)
                       ON CONFLICT(step_id, unit_version) DO UPDATE SET failures=failures+1""",
                    (key, self.version(uid)),
                )
                self.record_resumed_progress(db, uid, key, day)
        return {**result, "complete": status == "passed", "failures": failures,
                "can_open_solution": status == "passed" or failures >= 3}

    @staticmethod
    def feedback(question, correct):
        return {"correct": correct, "answer": question["answer"],
                "why": [item["why"] for item in question["choices"]]}

    def schedule(self, db, key, today, event, grade):
        stored = db.execute("SELECT * FROM review_cards WHERE id=?", (key,)).fetchone()
        memory = None
        if stored["last_day"]:
            memory = Memory(stored["stability"], stored["difficulty"],
                            date.fromisoformat(stored["last_day"]))
        memory = update(memory, grade, today)
        day = today.isoformat()
        log = db.execute(
            """INSERT INTO review_logs (card_id, day, event, grade, stability, difficulty, revision)
               VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(card_id, day, event, revision) DO NOTHING""",
            (key, day, event, grade, memory.stability, memory.difficulty, stored["revision"]),
        )
        if log.rowcount:
            db.execute(
                """UPDATE review_cards SET due_day=?, last_day=?, stability=?, difficulty=?
                   WHERE id=?""",
                (due_date(memory).isoformat(), day, memory.stability, memory.difficulty, key),
            )

    def due(self, db, day):
        reviewed = db.execute(
            "SELECT COUNT(*) FROM review_logs WHERE day=? AND event='due'", (day,),
        ).fetchone()[0]
        room = max(0, DAILY_REVIEW_LIMIT - reviewed)
        rows = db.execute("SELECT id, due_day FROM review_cards WHERE due_day<=? ORDER BY due_day,id",
                          (day,))
        return [(row["id"], row["due_day"]) for row in rows if row["id"] in self.catalog.cards][:room]

    def retries(self, db, day):
        return [row[0] for row in db.execute(
            """SELECT missed.card_id FROM review_logs AS missed
               JOIN review_cards AS card ON card.id=missed.card_id AND card.revision=missed.revision
               WHERE missed.day=? AND missed.event='due' AND missed.grade=? AND NOT EXISTS (
                   SELECT 1 FROM review_logs AS retry
                   WHERE retry.card_id=missed.card_id AND retry.day=missed.day AND retry.event='retry'
                     AND retry.revision=missed.revision
               ) ORDER BY missed.id""", (day, Grade.AGAIN),
        ) if row[0] in self.catalog.cards]

    def card(self, key):
        card = self.catalog.cards[key]
        return self.catalog.steps[card["step"]] if card["kind"] == "predict" else card

    def question(self, key):
        card = self.card(key)
        return {"id": key, "code": card.get("code"),
                "title": card.get("title", "What will Python print?"),
                "choices": [item["text"] for item in card["choices"]]}

    def reviews(self, db, today):
        def review_question(key):
            uid = self.catalog.cards[key]["unit"]
            return {**self.question(key), "unit": self.catalog.units[uid]["title"]}

        day = today.isoformat()
        return {
            "due": [{**review_question(key), "due_day": due_day} for key, due_day in self.due(db, day)],
            "retries": [review_question(key) for key in self.retries(db, day)],
        }

    def review(self, db, body, today):
        fields(body, "card", "choice", "retry")
        key, retry = body["card"], body["retry"]
        expect(isinstance(key, str) and key in self.catalog.cards and type(retry) is bool,
               "Invalid review request")
        day = today.isoformat()
        due = self.due(db, day)
        if retry:
            available = not due and key in self.retries(db, day)
        else:
            available = any(key == card_id for card_id, _ in due)
        expect(available, "This review is no longer available", 409)
        question = self.card(key)
        answer = choice_index(body["choice"], question["choices"])
        correct = answer == question["answer"]
        self.schedule(db, key, today, "retry" if retry else "due", answer_grade(correct))
        if not retry:
            progress(db, day, "review")
            award(db, f"review:{key}:{day}", day, 5 if correct else 2)
        uid = self.catalog.cards[key]["unit"]
        if not correct and self.current(uid, self.completed(db)) is not None:
            db.execute(
                "UPDATE unit_skips SET recommend=1 WHERE unit_id=? AND unit_version=?",
                (uid, self.version(uid)),
            )
        return self.feedback(question, correct)

    def placement_spec(self, uid):
        self.playable(uid)
        expect(uid in self.catalog.placements, "Placement not found", 404)
        return self.catalog.placements[uid]

    def placement(self, db, uid):
        spec = self.placement_spec(uid)
        result = self.placement_result(db, uid)
        skipped = uid in self.skips(db)
        return {
            "unit": self.catalog.units[uid]["title"], "title": spec["title"],
            "questions": [self.question(key) for key in spec["questions"]],
            "starter": self.catalog.problems[spec["problem"]].starter,
            "minimum_correct": spec["minimum_correct"],
            "result": dict(result) if result else None,
            "skipped": skipped,
            "can_skip": bool(result and result["passed"] and not skipped
                             and self.current(uid, self.completed(db))),
        }

    def placement_result(self, db, uid):
        return db.execute(
            """SELECT correct, questions, code_passed, passed FROM placement_results
               WHERE unit_id=? AND unit_version=? ORDER BY id DESC LIMIT 1""", (uid, self.version(uid))
        ).fetchone()

    def place(self, db, body, today):
        fields(body, "unit", "answers", "source")
        uid = body["unit"]
        spec = self.placement_spec(uid)
        questions = spec["questions"]
        answers = body["answers"]
        expect(isinstance(answers, list) and len(answers) == len(questions),
               "Answer every question")
        correct = 0
        for key, answer in zip(questions, answers, strict=True):
            card = self.card(key)
            correct += choice_index(answer, card["choices"]) == card["answer"]
        result = self.runner(spec["problem"], text(body["source"], SOURCE_LIMIT))
        if result["status"] == "unavailable":
            return {"execution": result}
        code_passed = result["status"] == "passed"
        passed = code_passed and correct >= spec["minimum_correct"]
        summary = {"correct": correct, "questions": len(questions), "passed": passed,
                   "code_passed": code_passed}
        db.execute(
            """INSERT INTO placement_results
               (unit_id, unit_version, day, correct, questions, code_passed, passed)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (uid, self.version(uid), today.isoformat(), correct, len(questions), code_passed, passed),
        )
        return {**summary, "execution": result}

    @staticmethod
    def queue_cards(db, card_ids, start):
        unscheduled = [key for key in card_ids if db.execute(
            "SELECT due_day FROM review_cards WHERE id=?", (key,)
        ).fetchone()[0] is None]
        db.executemany(
            "UPDATE review_cards SET due_day=? WHERE id=?",
            (((start + timedelta(days=index // CARDS_PER_DAY)).isoformat(), key)
             for index, key in enumerate(unscheduled)),
        )

    def skip(self, db, body, today):
        fields(body, "unit")
        uid = body["unit"]
        self.placement_spec(uid)
        result = self.placement_result(db, uid)
        expect(result and result["passed"] and self.current(uid, self.completed(db)) is not None,
               "A passing placement result is required", 409)
        inserted = db.execute(
            """INSERT INTO unit_skips (unit_id, unit_version, day) VALUES (?, ?, ?)
               ON CONFLICT(unit_id, unit_version) DO NOTHING""",
            (uid, self.version(uid), today.isoformat()),
        )
        if inserted.rowcount:
            predictions = [key for key, card in self.catalog.cards.items()
                           if card["unit"] == uid and card["kind"] == "predict"]
            self.queue_cards(db, predictions, today)
        return {"skipped": True}

    def unit_messages(self, db, uid):
        rows = db.execute(
            "SELECT id, role, provider, body, created_at FROM ai_messages WHERE unit_id=? ORDER BY id",
            (uid,),
        ).fetchall()
        return [dict(row) for row in rows]

    def unit_supplements(self, db, uid):
        rows = db.execute(
            "SELECT id, unit_id, kind, title, body, provider, created_at "
            "FROM ai_supplements WHERE unit_id=? ORDER BY id DESC",
            (uid,),
        ).fetchall()
        return [dict(row) for row in rows]

    def unit_drills(self, db, uid):
        rows = db.execute(
            "SELECT id, unit_id, kind, title, difficulty, definition, completed, provider, created_at "
            "FROM ai_drills WHERE unit_id=? ORDER BY id DESC",
            (uid,),
        ).fetchall()
        return [self._serialize_drill(row) for row in rows]

    @staticmethod
    def _serialize_drill(row):
        return {
            "id": row["id"],
            "unit_id": row["unit_id"],
            "kind": row["kind"],
            "title": row["title"],
            "difficulty": row["difficulty"],
            "definition": json.loads(row["definition"]),
            "completed": bool(row["completed"]),
            "provider": row["provider"],
            "created_at": row["created_at"],
        }

    def _unit_ai_context(self, uid, *, step_id=None, code="", output=""):
        unit = self.playable(uid)
        res = self.catalog.resources.get(uid, {})
        step = self.catalog.steps.get(step_id) if isinstance(step_id, str) else None
        if step is not None and not step_id.startswith(uid + "/"):
            step = None
        return unit_context_block(
            unit["title"],
            res.get("lesson", ""),
            res.get("vocab", []),
            step=step,
            code=code,
            output=output,
        )

    def _ai_status_for(self, raw_settings):
        providers = provider_statuses(raw_settings)
        resolved = next((p["id"] for p in providers if p["available"]), None)
        chosen = raw_settings.get("provider", "auto")
        if chosen != "auto":
            resolved = chosen if any(p["id"] == chosen and p["available"] for p in providers) else None
        return {
            "settings": sanitize_settings(raw_settings),
            "providers": providers,
            "resolved_provider": resolved,
            "resolved_name": PROVIDER_META[resolved]["name"] if resolved else None,
        }

    def ai_status(self):
        with self.store.transaction() as db:
            raw = load_raw_settings(db)
        return self._ai_status_for(raw)

    def ai_save_settings(self, body):
        allow_fields(
            body, (),
            ("provider", "model", "base_url", "custom_cmd", "api_key", "clear_api_key", "language"),
        )
        with self.store.transaction() as db:
            save_settings(db, body)
            raw = load_raw_settings(db)
        return self._ai_status_for(raw)

    def ai_test(self, body):
        allow_fields(body, (), ("provider",))
        with self.store.transaction() as db:
            raw = load_raw_settings(db)
        return self.ai.test_connection(raw, requested_provider=body.get("provider"))

    def ai_unit(self, uid):
        unit = self.playable(uid)
        with self.store.transaction() as db:
            return {
                "unit": uid,
                "title": unit["title"],
                "messages": self.unit_messages(db, uid),
                "supplements": self.unit_supplements(db, uid),
                "drills": self.unit_drills(db, uid),
            }

    def ai_library(self):
        with self.store.transaction() as db:
            sups = [dict(row) for row in db.execute(
                "SELECT id, unit_id, kind, title, body, provider, created_at "
                "FROM ai_supplements ORDER BY id DESC"
            ).fetchall()]
            drills = [self._serialize_drill(row) for row in db.execute(
                "SELECT id, unit_id, kind, title, difficulty, definition, completed, provider, created_at "
                "FROM ai_drills ORDER BY id DESC"
            ).fetchall()]
        for item in sups:
            unit = self.catalog.units.get(item["unit_id"], {})
            item["unit_title"] = unit.get("title", item["unit_id"])
        for item in drills:
            unit = self.catalog.units.get(item["unit_id"], {})
            item["unit_title"] = unit.get("title", item["unit_id"])
        return {"supplements": sups, "drills": drills}

    def ai_ask(self, body):
        allow_fields(body, ("unit", "question"), ("step", "code", "output", "provider"))
        uid = body["unit"]
        self.playable(uid)
        question = text(body["question"], STDIN_LIMIT).strip()
        expect(bool(question), "質問を入力してください。")
        code = text(body.get("code", ""), SOURCE_LIMIT) if "code" in body else ""
        output = text(body.get("output", ""), SOURCE_LIMIT) if "output" in body else ""
        context = self._unit_ai_context(uid, step_id=body.get("step"), code=code, output=output)

        with self.store.transaction() as db:
            raw = load_raw_settings(db)
            history = self.unit_messages(db, uid)[-6:]

        provider_id = resolve_provider(raw, requested=body.get("provider"))
        prompt = build_ask_prompt(context, question, history, language=raw.get("language", "ja"))
        answer = self.ai.invoke(provider_id, prompt, raw)
        stamp = now_iso()

        with self.store.transaction() as db:
            db.execute(
                "INSERT INTO ai_messages (unit_id, role, provider, body, created_at) VALUES (?, ?, ?, ?, ?)",
                (uid, "user", provider_id, question, stamp),
            )
            db.execute(
                "INSERT INTO ai_messages (unit_id, role, provider, body, created_at) VALUES (?, ?, ?, ?, ?)",
                (uid, "assistant", provider_id, answer, stamp),
            )
            messages = self.unit_messages(db, uid)
        return {
            "provider": provider_id,
            "provider_name": PROVIDER_META[provider_id]["name"],
            "answer": answer,
            "messages": messages,
        }

    def ai_clear(self, body):
        fields(body, "unit")
        uid = body["unit"]
        self.playable(uid)
        with self.store.transaction() as db:
            db.execute("DELETE FROM ai_messages WHERE unit_id=?", (uid,))
        return {"cleared": True}

    def ai_supplement(self, body):
        allow_fields(body, ("unit", "kind"), ("focus", "provider"))
        uid, kind = body["unit"], body["kind"]
        self.playable(uid)
        expect(isinstance(kind, str) and kind in SUPPLEMENT_KINDS, "Unsupported supplement kind")
        focus = text(body.get("focus", ""), 600).strip() if "focus" in body else ""
        context = self._unit_ai_context(uid)

        with self.store.transaction() as db:
            raw = load_raw_settings(db)

        provider_id = resolve_provider(raw, requested=body.get("provider"))
        prompt = build_supplement_prompt(context, kind, focus=focus, language=raw.get("language", "ja"))
        body_md = self.ai.invoke(provider_id, prompt, raw)
        label, _ = SUPPLEMENT_KINDS[kind]
        title = f"{label}" + (f" · {focus[:40]}" if focus else "")
        stamp = now_iso()

        with self.store.transaction() as db:
            cur = db.execute(
                "INSERT INTO ai_supplements (unit_id, kind, title, body, provider, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (uid, kind, title, body_md, provider_id, stamp),
            )
            row = db.execute(
                "SELECT id, unit_id, kind, title, body, provider, created_at FROM ai_supplements WHERE id=?",
                (cur.lastrowid,),
            ).fetchone()
        return dict(row)

    def ai_delete_supplement(self, body):
        fields(body, "id")
        sid = positive_int(body["id"], "supplement id")
        with self.store.transaction() as db:
            cur = db.execute("DELETE FROM ai_supplements WHERE id=?", (sid,))
            expect(cur.rowcount > 0, "Supplement not found", 404)
        return {"deleted": True}

    def ai_generate_drill(self, body):
        allow_fields(body, ("unit", "kind"), ("difficulty", "focus", "provider"))
        uid, kind = body["unit"], body["kind"]
        self.playable(uid)
        expect(isinstance(kind, str) and kind in DRILL_KINDS, "Unsupported drill kind")
        difficulty = body.get("difficulty", "standard")
        expect(isinstance(difficulty, str) and difficulty in DIFFICULTIES, "Unsupported difficulty")
        focus = text(body.get("focus", ""), 600).strip() if "focus" in body else ""
        context = self._unit_ai_context(uid)

        with self.store.transaction() as db:
            raw = load_raw_settings(db)

        provider_id = resolve_provider(raw, requested=body.get("provider"))
        prompt = build_drill_prompt(
            context, kind, difficulty=difficulty, focus=focus, language=raw.get("language", "ja"),
        )
        raw_out = self.ai.invoke(provider_id, prompt, raw)
        try:
            validated = validate_drill(kind, extract_json_object(raw_out))
        except AIError as first_err:
            repair_prompt = (
                f"前回の出力は次の検証エラーになりました: {first_err}\n"
                "同じ内容で、指定された JSON スキーマに厳密に一致する **有効な JSON オブジェクト1つのみ** を出力してください。\n\n"
                f"前回の出力:\n{raw_out[:2000]}\n\n元の指示:\n{prompt}"
            )
            validated = validate_drill(kind, extract_json_object(self.ai.invoke(provider_id, repair_prompt, raw)))

        stamp = now_iso()
        with self.store.transaction() as db:
            cur = db.execute(
                "INSERT INTO ai_drills (unit_id, kind, title, difficulty, definition, completed, provider, created_at) "
                "VALUES (?, ?, ?, ?, ?, 0, ?, ?)",
                (uid, kind, validated["title"], difficulty, json.dumps(validated, ensure_ascii=False),
                 provider_id, stamp),
            )
            row = db.execute(
                "SELECT id, unit_id, kind, title, difficulty, definition, completed, provider, created_at "
                "FROM ai_drills WHERE id=?",
                (cur.lastrowid,),
            ).fetchone()
        return self._serialize_drill(row)

    def ai_complete_drill(self, body):
        fields(body, "id")
        did = positive_int(body["id"], "drill id")
        with self.store.transaction() as db:
            cur = db.execute("UPDATE ai_drills SET completed=1 WHERE id=?", (did,))
            expect(cur.rowcount > 0, "Drill not found", 404)
        return {"completed": True}

    def ai_delete_drill(self, body):
        fields(body, "id")
        did = positive_int(body["id"], "drill id")
        with self.store.transaction() as db:
            cur = db.execute("DELETE FROM ai_drills WHERE id=?", (did,))
            expect(cur.rowcount > 0, "Drill not found", 404)
        return {"deleted": True}

    def ai_run_drill(self, body):
        allow_fields(body, ("id", "action", "source"), ("stdin",))
        did = positive_int(body["id"], "drill id")
        action = body["action"]
        expect(action in ("run", "tests"), "Invalid drill action")
        source = text(body["source"], SOURCE_LIMIT)
        stdin = text(body.get("stdin", ""), STDIN_LIMIT) if action == "run" else None

        with self.store.transaction() as db:
            row = db.execute("SELECT kind, definition FROM ai_drills WHERE id=?", (did,)).fetchone()
            expect(row is not None, "Drill not found", 404)
            drill = self._serialize_drill({"id": did, "unit_id": "", "kind": row["kind"],
                                           "title": "", "difficulty": "", "definition": row["definition"],
                                           "completed": 0, "provider": "", "created_at": ""})
        expect(drill["kind"] == "code", "This drill cannot execute Python")
        defn = drill["definition"]

        if action == "tests":
            result = self.inline_runner(source, test_body=defn["tests"])
        else:
            result = self.inline_runner(source, stdin=stdin)
        passed = action == "tests" and result.get("status") == "passed"
        if passed:
            with self.store.transaction() as db:
                db.execute("UPDATE ai_drills SET completed=1 WHERE id=?", (did,))
        return {"execution": result, "complete": passed}

    def ai_review(self, body):
        allow_fields(body, ("unit", "prompt", "rubric", "response"), ("provider",))
        uid = body["unit"]
        self.playable(uid)
        prompt_text = text(body["prompt"], STDIN_LIMIT).strip()
        response_text = text(body["response"], STDIN_LIMIT).strip()
        expect(bool(prompt_text) and bool(response_text), "説明文を入力してください。")
        rubric = body["rubric"]
        expect(isinstance(rubric, list) and bool(rubric) and all(isinstance(r, str) and r.strip() for r in rubric),
               "Invalid rubric")
        context = self._unit_ai_context(uid)

        with self.store.transaction() as db:
            raw = load_raw_settings(db)

        provider_id = resolve_provider(raw, requested=body.get("provider"))
        full_prompt = build_review_prompt(
            f"{context}\n\nQuestion: {prompt_text}", rubric, response_text, language=raw.get("language", "ja"),
        )
        feedback = self.ai.invoke(provider_id, full_prompt, raw)
        return {
            "provider": provider_id,
            "provider_name": PROVIDER_META[provider_id]["name"],
            "feedback": feedback,
        }
