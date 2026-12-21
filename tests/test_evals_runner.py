"""Test phần không gọi Claude của runner bộ kiểm thử (evals/runner/run.py)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "evals" / "runner"))
sys.path.insert(0, str(REPO / "scripts"))

import run  # noqa: E402
import check_all  # noqa: E402


class FixtureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_closed_fixture_passes_check_all(self):
        run.apply_fixture(self.tmp, {"example": "book-club", "to": "docs/design", "claude_md": True})
        design = self.tmp / "docs" / "design"
        rows, code = check_all.run(design)
        self.assertEqual(code, 0)
        self.assertTrue(all(rep is None or rep.count("FAIL") == 0 for *_, rep in rows))
        text = (self.tmp / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertNotIn("{{", text)
        self.assertIn("software-design:luat-tu-dien:bat-dau", text)
        self.assertIn("software-design:dong-bo:bat-dau", text)

    def test_done_needs_tier_when_asked(self):
        run.apply_fixture(self.tmp, {"example": "book-club", "to": "docs/design"})
        self.assertTrue(run.is_done(self.tmp, {"all_approved": True}))
        self.assertFalse(run.is_done(self.tmp, {"all_approved": True, "tier": "Chuẩn"}))
        self.assertEqual(run.read_tier(self.tmp / "docs" / "design")[0], "Gọn")

    def test_not_done_without_design(self):
        self.assertFalse(run.is_done(self.tmp, {"all_approved": True}))
        self.assertIsNone(run.find_design_dir(self.tmp))

    def test_copy_skill_matches_package_parts(self):
        run.copy_skill(self.tmp)
        target = self.tmp / ".claude" / "skills" / "software-design"
        self.assertTrue((target / "SKILL.md").exists())
        for part in ("references", "assets", "scripts"):
            self.assertTrue((target / part).is_dir())
        self.assertFalse(list(target.rglob("__pycache__")))

    def test_count_term_skips_dated_log_rows(self):
        design = self.tmp / "d"
        design.mkdir()
        (design / "README.md").write_text("| 2026-12-20 | 2 | Duyệt | đổi lượt đặt sân |\nLượt đặt sân\n",
                                          encoding="utf-8")
        (design / "glossary.md").write_text("không gọi là lượt đặt sân\n", encoding="utf-8")
        self.assertEqual(run._count_term(design, "lượt đặt sân"), {"README.md": 1, "glossary.md": 1})


class FakeRunTest(unittest.TestCase):
    """Chạy trọn runner với claude giả (evals/runner/fake_claude.py): không gọi Claude thật."""

    def test_end_to_end_with_limit_hit(self):
        import json
        import os
        import subprocess

        work = Path(tempfile.mkdtemp())
        run_id = f"test-fake-{os.getpid()}"
        run_dir = REPO / "evals" / "results" / run_id
        env = {**os.environ, "EVALS_FAKE_CLAUDE": str(REPO / "evals" / "runner" / "fake_claude.py"),
               "FAKE_LIMIT_TURN": "2", "FAKE_DONE_TURN": "3", "PYTHONIOENCODING": "utf-8"}
        try:
            p = subprocess.run([sys.executable, str(REPO / "evals" / "runner" / "run.py"), "--scenarios", "c1",
                                "--run-id", run_id, "--limit-wait", "1", "--work-root", str(work)],
                               env=env, capture_output=True, text=True, encoding="utf-8", timeout=180)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            st = json.loads((run_dir / "c1-gon-so-chi-tieu" / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(st["status"], "done")
            self.assertEqual(st["user_turns"], 3)
            self.assertEqual(st["limit_waits"], 1)
            g = json.loads((run_dir / "c1-gon-so-chi-tieu" / "grade.json").read_text(encoding="utf-8"))
            self.assertTrue(g["skill_invoked"])
            # claude giả báo 0,5 mỗi lượt skill (theo từng lượt, như CLI thật); lượt bị hạn mức không tính.
            self.assertAlmostEqual(g["cost_usd_equiv"]["skill"], 1.5)
            self.assertEqual(g["tier"], "Gọn")
            conv = (run_dir / "c1-gon-so-chi-tieu" / "conversation.md").read_text(encoding="utf-8")
            self.assertEqual(conv.count("## Người dùng"), 3)
            self.assertTrue((run_dir / "summary.md").exists())
        finally:
            shutil.rmtree(run_dir, ignore_errors=True)
            shutil.rmtree(work, ignore_errors=True)

    def test_weekly_utilization_stops_run(self):
        import json
        import os
        import subprocess

        work = Path(tempfile.mkdtemp())
        run_id = f"test-weekly-{os.getpid()}"
        run_dir = REPO / "evals" / "results" / run_id
        env = {**os.environ, "EVALS_FAKE_CLAUDE": str(REPO / "evals" / "runner" / "fake_claude.py"),
               "FAKE_DONE_TURN": "50", "FAKE_WEEKLY": "0.91", "PYTHONIOENCODING": "utf-8"}
        try:
            p = subprocess.run([sys.executable, str(REPO / "evals" / "runner" / "run.py"), "--scenarios", "c1",
                                "--run-id", run_id, "--work-root", str(work)],
                               env=env, capture_output=True, text=True, encoding="utf-8", timeout=180)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            st = json.loads((run_dir / "c1-gon-so-chi-tieu" / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(st["status"], "paused")
            self.assertIn("hạn mức tuần 91%", st["pause_reason"])
            self.assertEqual(st["user_turns"], 1)
        finally:
            shutil.rmtree(run_dir, ignore_errors=True)
            shutil.rmtree(work, ignore_errors=True)

    def test_budget_stops_queue(self):
        import json
        import os
        import subprocess

        work = Path(tempfile.mkdtemp())
        run_id = f"test-budget-{os.getpid()}"
        run_dir = REPO / "evals" / "results" / run_id
        env = {**os.environ, "EVALS_FAKE_CLAUDE": str(REPO / "evals" / "runner" / "fake_claude.py"),
               "FAKE_DONE_TURN": "50", "PYTHONIOENCODING": "utf-8"}
        try:
            p = subprocess.run([sys.executable, str(REPO / "evals" / "runner" / "run.py"), "--scenarios", "c1,c1",
                                "--parallel", "1", "--run-id", run_id, "--budget", "2", "--work-root", str(work)],
                               env=env, capture_output=True, text=True, encoding="utf-8", timeout=180)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            st = json.loads((run_dir / "c1-gon-so-chi-tieu" / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(st["status"], "paused")
            self.assertIn("chốt chặn chi phí", st["pause_reason"])
            self.assertEqual(st["user_turns"], 4)  # 4 lượt × 0,5 = 2,0 thì dừng
            r2 = json.loads((run_dir / "c1-gon-so-chi-tieu-r2" / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(r2["status"], "ready")  # mục lặp trong hàng đợi không được mở
            self.assertIn("không mở", p.stdout)
        finally:
            shutil.rmtree(run_dir, ignore_errors=True)
            shutil.rmtree(work, ignore_errors=True)


    def run_fake(self, args: list[str], env_extra: dict[str, str]) -> tuple[Path, subprocess.CompletedProcess]:
        work = Path(tempfile.mkdtemp())
        run_id = f"test-{abs(hash(tuple(args))) % 10**8}-{os.getpid()}"
        run_dir = REPO / "evals" / "results" / run_id
        env = {**os.environ, "EVALS_FAKE_CLAUDE": str(REPO / "evals" / "runner" / "fake_claude.py"),
               "PYTHONIOENCODING": "utf-8", **env_extra}
        p = subprocess.run([sys.executable, str(REPO / "evals" / "runner" / "run.py"), "--run-id", run_id,
                            "--work-root", str(work), *args],
                           env=env, capture_output=True, text=True, encoding="utf-8", timeout=300)
        self.addCleanup(shutil.rmtree, run_dir, True)
        self.addCleanup(shutil.rmtree, work, True)
        return run_dir, p

    def test_cycles_repeat_the_queue(self):
        run_dir, p = self.run_fake(["--scenarios", "c1", "--cycles", "2"], {"FAKE_DONE_TURN": "1"})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        for sid in ("c1-gon-so-chi-tieu", "c1-gon-so-chi-tieu-r2"):
            st = json.loads((run_dir / sid / "state.json").read_text(encoding="utf-8"))
            self.assertEqual(st["status"], "done", sid)

    def test_c4_accepts_tier_matching_measures(self):
        run_dir, p = self.run_fake(["--scenarios", "c4"], {"FAKE_SIM_END_TURN": "2"})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        g = json.loads((run_dir / "c4-gon-lon-len" / "grade.json").read_text(encoding="utf-8"))
        self.assertEqual(g["tier"], "Gọn")
        self.assertEqual(g["tier_suggested"], "Gọn")
        self.assertTrue(g["checks"]["hạng khớp số đo"])
        self.assertNotIn("hạng đúng", g["checks"])


class SkillInEventsTest(unittest.TestCase):
    def test_reads_skill_call_from_raw_events(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        ev = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "software-design"}}]}}
        (tmp / "events-skill.jsonl").write_text(json.dumps(ev) + "\n", encoding="utf-8")
        self.assertTrue(run.skill_in_events(tmp))
        (tmp / "events-skill.jsonl").write_text(json.dumps({"type": "result"}) + "\n", encoding="utf-8")
        self.assertFalse(run.skill_in_events(tmp))


class PauseTest(unittest.TestCase):
    def test_window_crossing_midnight(self):
        w = run.parse_pause("23:00-00:00")
        d = run.dt.datetime
        self.assertEqual(run.pause_left(w, d(2026, 12, 20, 22, 59)), 0)
        self.assertEqual(run.pause_left(w, d(2026, 12, 20, 23, 30)), 1800)
        self.assertEqual(run.pause_left(w, d(2026, 12, 21, 0, 0)), 0)
        w2 = run.parse_pause("23:30-01:00")
        self.assertEqual(run.pause_left(w2, d(2026, 12, 21, 0, 30)), 1800)
        self.assertEqual(run.pause_left(None, d(2026, 12, 21, 0, 30)), 0)


class ScenarioTest(unittest.TestCase):
    def test_all_scenarios_load_and_fit_command_line(self):
        every = run.all_scenarios()
        self.assertEqual(len(every), 7)
        for sc in every.values():
            self.assertTrue(sc.opening)
            self.assertIn(run.END_TOKEN, sc.persona_text)
            self.assertLess(len(run.sim_prompt(sc, Path("x"))), 25000)

    def test_pick_by_prefix(self):
        self.assertEqual([s.id for s in run.pick("c1,c4")], ["c1-gon-so-chi-tieu", "c4-gon-lon-len"])
        self.assertEqual([s.id for s in run.pick("c3,c1,c3,c3")],
                         ["c3-chuan-dat-san-kho", "c1-gon-so-chi-tieu", "c3-chuan-dat-san-kho-r2",
                          "c3-chuan-dat-san-kho-r3"])
        with self.assertRaises(SystemExit):
            run.pick("c9")

    def test_queue_spec_reads_string_or_list(self):
        # run.json ghi "queue" là chuỗi lệnh gõ; đợt không có thì dùng danh sách "scenarios".
        self.assertEqual(run.queue_spec({"queue": "c1,c3,c3", "scenarios": ["x"]}), "c1,c3,c3")
        self.assertEqual(run.queue_spec({"queue": "", "scenarios": ["c1-gon-so-chi-tieu", "c4-gon-lon-len"]}),
                         "c1-gon-so-chi-tieu,c4-gon-lon-len")
        self.assertEqual([s.id for s in run.pick(run.queue_spec({"queue": "c1,c4"}))],
                         ["c1-gon-so-chi-tieu", "c4-gon-lon-len"])


if __name__ == "__main__":
    unittest.main()
