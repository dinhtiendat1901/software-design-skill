#!/usr/bin/env python3
"""Chạy các kịch bản nhiều lượt (lớp C) của bộ kiểm thử skill software-design.

Mỗi kịch bản: một phiên `claude -p` có skill (người được kiểm) nói chuyện với một phiên `claude -p`
đóng vai người dùng (người dùng mô phỏng, giữ bảng dữ kiện ẩn). Hai phiên giữ sống suốt kịch bản bằng
chế độ luồng JSON. Các kịch bản chạy song song, mỗi kịch bản một thư mục dự án riêng ngoài repo.
Dùng phiên đăng nhập gói của Claude Code CLI (`claude auth login`), không dùng API key.

Ví dụ:
    python evals/runner/run.py --check                      # kiểm môi trường, không gọi Claude
    python evals/runner/run.py --dry-run                    # dựng thư mục mọi kịch bản, không gọi Claude
    python evals/runner/run.py --scenarios c1               # đợt đo: chỉ C1
    python evals/runner/run.py --scenarios c2,c3,c4         # đợt song song
    python evals/runner/run.py --resume-run 20261220-2130   # nối tiếp đợt đã dừng (STOP, hết hạn mức, lỗi)

Dừng êm: tạo file STOP trong thư mục kết quả của đợt (evals/results/<đợt>/STOP). Mỗi kịch bản dừng ở
ranh giới lượt kế tiếp, lưu trạng thái để --resume-run nối tiếp. Xem evals/README.md.
"""
from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
import dataclasses
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVALS = HERE.parent
REPO = EVALS.parent
SCENARIOS = EVALS / "scenarios"
RESULTS = EVALS / "results"
VENV_PY = EVALS / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
DEFAULT_WORK_ROOT = Path.home() / "claude-evals" / "software-design"
SKILL_NAME = "software-design"
SKILL_PARTS = ["SKILL.md", "references", "assets", "scripts"]  # như tools/package.py
STATE_MARK = "<!-- software-design:state -->"
END_TOKEN = "[[KẾT THÚC]]"
LIMIT_RE = re.compile(r"usage limit|rate limit|hit your limit|limit reached|limit will reset|resets at|429")

sys.path.insert(0, str(REPO / "scripts"))
from check_all import step_statuses  # noqa: E402  (đọc bảng trạng thái của hồ sơ)

SKILL_ALLOWED = [
    "Read", "Write", "Edit", "Glob", "Grep", "Skill", "TodoWrite",
    "Bash(python:*)", "Bash(python3:*)", "Bash(py:*)", "Bash(ls:*)", "Bash(mkdir:*)", "Bash(cat:*)",
    "Bash(head:*)", "Bash(tail:*)", "Bash(wc:*)", "Bash(grep:*)", "Bash(find:*)", "Bash(date:*)",
    "Bash(cp:*)", "Bash(mv:*)", "Bash(sed -n:*)", "Bash(diff:*)", "Bash(sort:*)",
    "Bash(cd:*)", "Bash(echo:*)", "Bash(pwd)", "Bash(test:*)", "Bash(git status:*)",
]
# AskUserQuestion tắt để skill hỏi bằng chữ (foundations.md 3.2 có nhánh này); người dùng mô phỏng
# trả lời bằng chữ. Không cần web. PowerShell tắt: skill không cần nó, mà lệnh python gọi qua PowerShell
# không nằm trong danh sách cho phép, chạy không giao diện thì bị từ chối (xac-nhan-2, C5 lượt 1); tắt
# đi thì model dùng Bash, nơi lệnh đã được cho phép.
SKILL_DISALLOWED = ["AskUserQuestion", "WebFetch", "WebSearch", "PowerShell"]


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


LOG_FILE: Path | None = None


def log(msg: str) -> None:
    line = f"[{dt.datetime.now():%H:%M:%S}] {msg}"
    print(line, flush=True)
    if LOG_FILE:
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(line + "\n")


# ---------------------------------------------------------------------------------------------
# Kịch bản


@dataclass
class Scenario:
    id: str
    dir: Path
    title: str
    opening: str
    persona_text: str
    persona_tools: list[str]
    fixture: dict | None
    max_user_turns: int
    done: dict
    expect: dict

    @staticmethod
    def load(path: Path) -> "Scenario":
        cfg = json.loads((path / "scenario.json").read_text(encoding="utf-8"))
        persona = "\n\n".join((path / p).resolve().read_text(encoding="utf-8") for p in cfg["persona_files"])
        return Scenario(
            id=cfg["id"], dir=path, title=cfg["title"], opening=cfg["opening"], persona_text=persona,
            persona_tools=cfg.get("persona_tools", []), fixture=cfg.get("fixture"),
            max_user_turns=cfg.get("max_user_turns", 60), done=cfg.get("done", {}),
            expect=cfg.get("expect", {}),
        )


def all_scenarios() -> dict[str, Scenario]:
    out = {}
    for p in sorted(SCENARIOS.iterdir()):
        if (p / "scenario.json").exists():
            sc = Scenario.load(p)
            out[sc.id] = sc
    return out


def queue_spec(meta: dict) -> str:
    """Hàng đợi của một đợt đã ghi trong run.json: "queue" là chuỗi lệnh gõ (giữ thứ tự, lặp -r);
    đợt cũ không có thì nối danh sách "scenarios"."""
    queue = meta.get("queue") or meta["scenarios"]
    return queue if isinstance(queue, str) else ",".join(queue)


def pick(spec: str | None) -> list[Scenario]:
    """Hàng đợi kịch bản theo thứ tự. Mã lặp lại được: lần thứ k (k ≥ 2) mang hậu tố -r<k>."""
    every = all_scenarios()
    if not spec:
        return list(every.values())
    chosen, seen = [], {}
    for key in [s.strip() for s in spec.split(",") if s.strip()]:
        hits = [sc for sid, sc in every.items() if sid == key or sid.startswith(key + "-")]
        if len(hits) != 1:
            raise SystemExit(f"Không xác định được kịch bản '{key}'. Có: {', '.join(every)}")
        base = hits[0]
        seen[base.id] = seen.get(base.id, 0) + 1
        k = seen[base.id]
        chosen.append(base if k == 1 else dataclasses.replace(base, id=f"{base.id}-r{k}"))
    return chosen


def parse_pause(spec: str | None) -> tuple[dt.time, dt.time] | None:
    if not spec:
        return None
    a, b = spec.split("-")
    return dt.time.fromisoformat(a.strip()), dt.time.fromisoformat(b.strip())


def pause_left(window: tuple[dt.time, dt.time] | None, at: dt.datetime | None = None) -> float:
    """Số giây còn lại của khung giờ nghỉ chứa thời điểm `at` (0 nếu không trong khung). Khung qua nửa đêm được."""
    if not window:
        return 0.0
    at = at or dt.datetime.now()
    start_t, end_t = window
    for day in (at.date() - dt.timedelta(days=1), at.date()):
        start = dt.datetime.combine(day, start_t)
        end = dt.datetime.combine(day, end_t)
        if end <= start:
            end += dt.timedelta(days=1)
        if start <= at < end:
            return (end - at).total_seconds()
    return 0.0


# ---------------------------------------------------------------------------------------------
# Dựng thư mục dự án


def copy_skill(dest: Path) -> None:
    target = dest / ".claude" / "skills" / SKILL_NAME
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    for part in SKILL_PARTS:
        src = REPO / part
        if src.is_dir():
            shutil.copytree(src, target / part, ignore=ignore)
        else:
            shutil.copy2(src, target / part)


def build_claude_md(design_rel: str) -> str:
    tpl = REPO / "assets" / "templates" / "step-4"
    blocks = [(tpl / name).read_text(encoding="utf-8").strip().replace("{{docs/design}}", design_rel)
              for name in ("CLAUDE-glossary-rule.md", "CLAUDE-design-sync-rule.md")]
    return "# CLAUDE.md\n\n" + "\n\n".join(blocks) + "\n"


def apply_fixture(project: Path, fixture: dict | None) -> None:
    if not fixture:
        return
    design_rel = fixture.get("to", "docs/design")
    src = REPO / "assets" / "examples" / fixture["example"]
    dest = project / design_rel
    shutil.copytree(src, dest)
    if fixture.get("claude_md"):
        (project / "CLAUDE.md").write_text(build_claude_md(design_rel), encoding="utf-8")


def find_design_dir(project: Path) -> Path | None:
    default = project / "docs" / "design"
    if (default / "README.md").exists():
        return default
    for readme in project.rglob("README.md"):
        if ".claude" in readme.parts:
            continue
        try:
            if STATE_MARK in readme.read_text(encoding="utf-8", errors="replace")[:400]:
                return readme.parent
        except OSError:
            continue
    return None


def read_tier(design: Path) -> tuple[str, str]:
    """(hạng, công tắc Giao dịch nhạy cảm) đọc từ bảng Hồ sơ quy mô; chuỗi rỗng khi chưa có."""
    text = (design / "README.md").read_text(encoding="utf-8", errors="replace")
    tier = re.search(r"^\|\s*Hạng\s*\|\s*([^|]+?)\s*\|", text, re.M)
    sens = re.search(r"^\|\s*Giao dịch nhạy cảm\s*\|\s*([^|]+?)\s*\|", text, re.M)
    return (tier.group(1) if tier else "", sens.group(1) if sens else "")


def is_done(project: Path, cond: dict) -> bool:
    design = find_design_dir(project)
    if design is None:
        return False
    if cond.get("all_approved"):
        st = step_statuses(design)
        if not st or any(not st.get(s, "").startswith("Đã duyệt") for s in "1234"):
            return False
    if cond.get("tier") and not read_tier(design)[0].startswith(cond["tier"]):
        return False
    if cond.get("readme_contains"):
        readme = (design / "README.md").read_text(encoding="utf-8", errors="replace").lower()
        if any(s.lower() not in readme for s in cond["readme_contains"]):
            return False
    if cond.get("design_contains"):
        text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in design.rglob("*.md")).lower()
        if any(s.lower() not in text for s in cond["design_contains"]):
            return False
    return bool(cond)


# ---------------------------------------------------------------------------------------------
# Phiên claude -p chế độ luồng JSON


class SessionDied(Exception):
    pass


class LimitHit(Exception):
    def __init__(self, resets_at: float | None, detail: str, tools: list[str] | None = None):
        super().__init__(detail)
        self.resets_at = resets_at
        self.tools = tools or []  # công cụ đã gọi trong lượt bị ngắt (vd. Skill) — vẫn tính khi chấm


@dataclass
class Turn:
    text: str
    result: dict
    tools: list[str] = field(default_factory=list)
    files: list[str] = field(default_factory=list)
    seconds: float = 0.0
    cost: float = 0.0  # chi phí quy đổi của riêng lượt này (USD theo giá API)


COST_MODE = "per-turn"  # total_cost_usd của CLI 2.1.316 tính riêng từng lượt (--smoke ngày 2026-12-20)


class Run:
    """Trạng thái chung của một đợt: cờ dừng, hạn chót, giờ nghỉ, chốt chặn chi phí, ngưỡng hạn mức tuần."""

    def __init__(self, run_dir: Path, weekly_stop: float, deadline: dt.datetime | None,
                 pause: tuple[dt.time, dt.time] | None = None):
        self.run_dir = run_dir
        self.weekly_stop = weekly_stop
        self.deadline = deadline
        self.pause = pause
        self.stop_reason: str | None = None
        self.rate_log = run_dir / "rate-limits.jsonl"
        self.cost_total = 0.0  # chi phí quy đổi cả đợt (mọi kịch bản, cả hai vai)
        self.weekly_util = 0.0  # mức dùng tuần cao nhất CLI đã báo trong đợt

    def budget(self) -> float | None:
        """Chốt chặn chi phí quy đổi đọc từ file BUDGET (sửa được lúc đang chạy)."""
        f = self.run_dir / "BUDGET"
        try:
            return float(f.read_text(encoding="utf-8").strip().replace(",", "."))
        except (OSError, ValueError):
            return None

    def should_stop(self) -> str | None:
        if self.stop_reason:
            return self.stop_reason
        cap = self.budget()
        if (self.run_dir / "STOP").exists():
            self.stop_reason = "có file STOP"
        elif self.deadline and dt.datetime.now() >= self.deadline:
            self.stop_reason = f"quá hạn chót {self.deadline:%Y-%m-%d %H:%M}"
        elif cap is not None and self.cost_total >= cap:
            self.stop_reason = f"chạm chốt chặn chi phí {self.cost_total:.1f} ≥ {cap:.1f} USD quy đổi"
        if self.stop_reason:
            log(f"DỪNG MỞ LƯỢT MỚI: {self.stop_reason}")
        return self.stop_reason

    def on_rate_event(self, who: str, ev: dict) -> float | None:
        """Ghi sự kiện hạn mức; trả thời điểm reset (epoch) nếu đã bị từ chối."""
        with self.rate_log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": now(), "who": who, "event": ev}, ensure_ascii=False) + "\n")
        info = ev.get("rate_limit_info") or ev
        # CLI 2.1.316: rate_limit_info.unifiedWindows.{five_hour,seven_day}.utilization (0..1)
        windows = dict(info.get("unifiedWindows") or {})
        kind = str(info.get("rateLimitType") or info.get("rate_limit_type") or "")
        if isinstance(info.get("utilization"), (int, float)) and kind:
            windows.setdefault(kind, {"utilization": info["utilization"]})
        for name, w in windows.items():
            util = (w or {}).get("utilization")
            if name.startswith("seven_day") and isinstance(util, (int, float)):
                self.weekly_util = max(self.weekly_util, util)
                if util >= self.weekly_stop and not self.stop_reason:
                    self.stop_reason = f"hạn mức tuần {util:.0%} ≥ {self.weekly_stop:.0%}"
                    log(f"DỪNG MỞ LƯỢT MỚI: {self.stop_reason}")
        if str(info.get("status")) == "rejected":
            r = info.get("resetsAt") or info.get("resets_at")
            return float(r) if isinstance(r, (int, float)) else 0.0
        return None


class ClaudeSession:
    def __init__(self, who: str, cwd: Path, args: list[str], events: Path, stderr: Path, run: Run,
                 turn_timeout: float):
        self.who, self.cwd, self.args = who, cwd, args
        self.events, self.stderr_path, self.run = events, stderr, run
        self.turn_timeout = turn_timeout
        self.session_id: str | None = None
        self.init: dict | None = None
        self.proc: asyncio.subprocess.Process | None = None
        self._stderr = None

    async def start(self, resume: str | None = None) -> None:
        fake = os.environ.get("EVALS_FAKE_CLAUDE")  # chỉ dùng khi kiểm runner (evals/runner/fake_claude.py)
        exe = shutil.which("claude")
        if not exe and not fake:
            raise SystemExit("Không thấy lệnh claude trong PATH.")
        head = [sys.executable, fake] if fake else [exe]
        argv = [*head, "-p", "--input-format", "stream-json", "--output-format", "stream-json",
                "--verbose", *self.args]
        if resume:
            argv += ["--resume", resume]
        self._stderr = self.stderr_path.open("ab")
        self.last_total = 0.0  # total_cost_usd cộng dồn của tiến trình này
        self.proc = await asyncio.create_subprocess_exec(
            *argv, cwd=str(self.cwd), stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=self._stderr, limit=2 ** 26)
        if resume:
            self.session_id = resume

    async def close(self) -> None:
        if self.proc and self.proc.returncode is None:
            try:
                self.proc.stdin.close()
                await asyncio.wait_for(self.proc.wait(), timeout=20)
            except (asyncio.TimeoutError, OSError, ConnectionError):
                self.proc.kill()
                await self.proc.wait()
        if self._stderr:
            self._stderr.close()
            self._stderr = None

    def _record(self, ev: dict) -> None:
        with self.events.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": now(), **ev}, ensure_ascii=False) + "\n")

    async def send(self, text: str) -> Turn:
        if not self.proc or self.proc.returncode is not None:
            raise SessionDied(f"{self.who}: tiến trình đã thoát")
        msg = {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]},
               "parent_tool_use_id": None, "session_id": self.session_id or "default"}
        self.proc.stdin.write((json.dumps(msg, ensure_ascii=False) + "\n").encode("utf-8"))
        await self.proc.stdin.drain()
        t0 = time.monotonic()
        texts, tools, files = [], [], []
        resets_at: float | None = None
        while True:
            left = self.turn_timeout - (time.monotonic() - t0)
            if left <= 0:
                raise asyncio.TimeoutError
            raw = await asyncio.wait_for(self.proc.stdout.readline(), timeout=left)
            if not raw:
                raise SessionDied(f"{self.who}: tiến trình đóng luồng ra (mã {self.proc.returncode})")
            try:
                ev = json.loads(raw.decode("utf-8", errors="replace"))
            except json.JSONDecodeError:
                continue
            self._record(ev)
            kind = ev.get("type", "")
            if kind == "system" and ev.get("subtype") == "init":
                self.session_id = ev.get("session_id") or self.session_id
                self.init = ev
            elif kind == "assistant":
                for block in (ev.get("message") or {}).get("content") or []:
                    if block.get("type") == "text" and block.get("text", "").strip():
                        texts.append(block["text"].strip())
                    elif block.get("type") == "tool_use":
                        name = block.get("name", "?")
                        inp = block.get("input") or {}
                        if name == "Skill":
                            name += f":{inp.get('skill') or inp.get('command') or inp.get('name') or ''}"
                        tools.append(name)
                        if name in ("Write", "Edit", "MultiEdit") and inp.get("file_path"):
                            files.append(str(inp["file_path"]))
            elif "rate_limit" in kind:
                r = self.run.on_rate_event(self.who, ev)
                if r is not None:
                    resets_at = r
            elif kind == "result":
                self.session_id = ev.get("session_id") or self.session_id
                said = str(ev.get("result") or "").lower()
                if ev.get("is_error") and (resets_at is not None or ev.get("api_error_status") == 429
                                           or LIMIT_RE.search(said)):
                    raise LimitHit(resets_at or None, str(ev.get("result"))[:300], tools)
                raw_cost = float(ev.get("total_cost_usd") or 0.0)
                if COST_MODE == "cumulative":
                    cost = raw_cost - self.last_total if raw_cost >= self.last_total else raw_cost
                    self.last_total = raw_cost
                else:
                    cost = raw_cost
                self.run.cost_total += cost
                return Turn("\n\n".join(texts), ev, tools, files, time.monotonic() - t0, cost)


# ---------------------------------------------------------------------------------------------
# Một kịch bản


def skill_args(model: str) -> list[str]:
    return ["--model", model, "--permission-mode", "acceptEdits", "--setting-sources", "project",
            "--strict-mcp-config", "--allowedTools", *SKILL_ALLOWED, "--disallowedTools", *SKILL_DISALLOWED]


def sim_prompt(sc: Scenario, project: Path) -> str:
    runtime = [
        "## Bối cảnh lúc chạy",
        "",
        "Bạn đã mở đầu cuộc trò chuyện bằng tin nhắn sau (đừng gửi lại):",
        "",
        "> " + sc.opening.replace("\n", "\n> "),
        "",
    ]
    if sc.persona_tools:
        runtime.append(f"Thư mục dự án (chỉ đọc, tài liệu thiết kế thường ở `docs/design`): `{project}`")
    return sc.persona_text + "\n\n" + "\n".join(runtime)


def sim_args(model: str, sc: Scenario, project: Path) -> list[str]:
    tools = ",".join(sc.persona_tools) if sc.persona_tools else ""
    args = ["--model", model, "--system-prompt", sim_prompt(sc, project), "--setting-sources", "project",
            "--strict-mcp-config", "--tools", tools]
    if sc.persona_tools:
        args += ["--add-dir", str(project), "--allowedTools", *sc.persona_tools]
    return args


def for_sim(turn_no: int, turn: Turn, project: Path) -> str:
    rel = []
    for f in dict.fromkeys(turn.files):
        try:
            rel.append(Path(f).resolve().relative_to(project.resolve()).as_posix())
        except ValueError:
            rel.append(f)
    note = f"\n\n(Trong lượt này Claude đã ghi các file: {', '.join(rel)})" if rel else ""
    body = turn.text or "(Claude không nói gì trong lượt này.)"
    return f"[Claude Code — lượt {turn_no}]\n\n{body}{note}"


class ScenarioRunner:
    def __init__(self, sc: Scenario, run: Run, args: argparse.Namespace, work_root: Path):
        self.sc, self.run, self.args = sc, run, args
        self.out = run.run_dir / sc.id
        self.work = work_root / run.run_dir.name / sc.id
        self.project = self.work / "project"
        self.simdir = self.work / "sim"
        self.state_file = self.out / "state.json"
        self.conv = self.out / "conversation.md"
        self.state: dict = {}

    # -- trạng thái

    def save(self) -> None:
        self.state["updated"] = now()
        self.state_file.write_text(json.dumps(self.state, ensure_ascii=False, indent=1), encoding="utf-8")

    def append_conv(self, who: str, text: str, extra: str = "") -> None:
        with self.conv.open("a", encoding="utf-8") as f:
            f.write(f"\n## {who}{extra}\n\n{text.strip() or '(trống)'}\n")

    def setup(self) -> None:
        self.out.mkdir(parents=True, exist_ok=True)
        if self.work.exists():
            shutil.rmtree(self.work)
        self.project.mkdir(parents=True)
        self.simdir.mkdir(parents=True)
        copy_skill(self.project)
        apply_fixture(self.project, self.sc.fixture)
        self.conv.write_text(f"# {self.sc.id} — {self.sc.title}\n\nThư mục dự án: `{self.project}`\n",
                             encoding="utf-8")
        self.state = {"scenario": self.sc.id, "status": "ready", "user_turns": 0, "skill_turns": 0,
                      "pending_for": "skill", "pending": self.sc.opening, "skill_session": None,
                      "sim_session": None, "started": now(), "skill_seconds": 0.0, "sim_seconds": 0.0,
                      "limit_waits": 0, "errors": []}
        self.save()

    # -- vòng hội thoại

    async def _send(self, sess: ClaudeSession, text: str) -> Turn:
        """Gửi một lượt; chịu được hết hạn mức (chờ reset), phiên chết và quá thời gian (khởi động lại)."""
        restarts = 0
        while True:
            reason = self.run.should_stop()
            if reason:
                raise asyncio.CancelledError(reason)
            left = pause_left(self.run.pause)
            if left > 0:
                log(f"{self.sc.id}: giờ nghỉ, chờ {left / 60:.0f} phút")
                await self._sleep_or_stop(left + 5)
                continue
            try:
                turn = await sess.send(text)
                key = "cost_skill" if sess.who == "skill" else "cost_sim"
                self.state[key] = self.state.get(key, 0.0) + turn.cost
                return turn
            except LimitHit as hit:
                self.state["limit_waits"] += 1
                if sess.who == "skill" and hit.tools:
                    self.state.setdefault("tools", []).extend(hit.tools)
                self.save()
                wait = self.args.limit_wait
                if hit.resets_at:
                    wait = max(60.0, hit.resets_at - time.time() + 90)
                log(f"{self.sc.id}/{sess.who}: chạm hạn mức ({hit}); chờ {wait / 60:.0f} phút rồi gửi lại")
                await self._sleep_or_stop(wait)
                await sess.close()
                await sess.start(resume=sess.session_id)
            except (SessionDied, asyncio.TimeoutError, ConnectionError, BrokenPipeError) as exc:
                restarts += 1
                self.state["errors"].append(f"{now()} {sess.who}: {type(exc).__name__} {exc}")
                self.save()
                if restarts > 2 or not sess.session_id:
                    raise
                log(f"{self.sc.id}/{sess.who}: {type(exc).__name__}; khởi động lại phiên (lần {restarts})")
                await sess.close()
                await sess.start(resume=sess.session_id)

    async def _sleep_or_stop(self, seconds: float) -> None:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if self.run.should_stop():
                raise asyncio.CancelledError(self.run.stop_reason)
            await asyncio.sleep(min(30.0, end - time.monotonic()))

    async def execute(self) -> None:
        st = self.state
        self.out.mkdir(parents=True, exist_ok=True)
        skill = ClaudeSession("skill", self.project, skill_args(self.args.skill_model),
                              self.out / "events-skill.jsonl", self.out / "stderr-skill.log", self.run,
                              self.args.turn_timeout * 60)
        sim = ClaudeSession("sim", self.simdir, sim_args(self.args.sim_model, self.sc, self.project),
                            self.out / "events-sim.jsonl", self.out / "stderr-sim.log", self.run,
                            self.args.turn_timeout * 60)
        await skill.start(resume=st.get("skill_session"))
        await sim.start(resume=st.get("sim_session"))
        st["status"] = "running"
        st.pop("pause_reason", None)
        self.save()
        try:
            while True:
                if st["pending_for"] == "skill":
                    if st["user_turns"] == 0 or not st.get("pending_logged"):
                        self.append_conv(f"Người dùng (lượt {st['user_turns'] + 1})", st["pending"])
                        st["pending_logged"] = True
                    turn = await self._send(skill, st["pending"])
                    st["user_turns"] += 1
                    st["skill_turns"] += 1
                    st["skill_session"] = skill.session_id
                    st["skill_seconds"] += turn.seconds
                    if st["skill_turns"] == 1 and skill.init:
                        st["skills_loaded"] = (skill.init.get("skills") or []) + (skill.init.get("slash_commands") or [])
                        st["skill_model_reported"] = skill.init.get("model")
                    st.setdefault("tools", []).extend(turn.tools)
                    st.setdefault("skill_results", []).append(_result_digest(turn))
                    tools = f" — công cụ: {', '.join(turn.tools)}" if turn.tools else ""
                    self.append_conv(f"Claude (lượt {st['skill_turns']}, {turn.seconds:.0f}s)",
                                     turn.text, tools)
                    st["last_skill_text"] = for_sim(st["skill_turns"], turn, self.project)
                    st["pending_for"] = "sim"
                    st["pending_logged"] = False
                    self.save()
                    if is_done(self.project, self.sc.done):
                        st["status"] = "done"
                        log(f"{self.sc.id}: xong sau {st['user_turns']} lượt người dùng")
                        break
                    if st["user_turns"] >= self.sc.max_user_turns:
                        st["status"] = "max_turns"
                        log(f"{self.sc.id}: chạm trần {self.sc.max_user_turns} lượt")
                        break
                else:
                    turn = await self._send(sim, st["last_skill_text"])
                    st["sim_session"] = sim.session_id
                    st["sim_seconds"] += turn.seconds
                    st.setdefault("sim_results", []).append(_result_digest(turn))
                    reply = turn.text.strip() or "Tiếp tục."
                    if END_TOKEN in reply:
                        st["status"] = "sim_end"
                        self.append_conv("Người dùng mô phỏng", reply)
                        log(f"{self.sc.id}: người dùng mô phỏng kết thúc sau {st['user_turns']} lượt")
                        break
                    st["pending"] = reply
                    st["pending_for"] = "skill"
                    self.save()
                    log(f"{self.sc.id}: lượt {st['user_turns'] + 1}")
        except asyncio.CancelledError as exc:
            st["status"] = "paused"
            st["pause_reason"] = str(exc) or self.run.stop_reason or "bị hủy"
            log(f"{self.sc.id}: tạm dừng ({st['pause_reason']}); nối tiếp bằng --resume-run")
        except Exception as exc:  # noqa: BLE001 — ghi lỗi, để các kịch bản khác chạy tiếp
            st["status"] = "error"
            st["errors"].append(f"{now()} {type(exc).__name__}: {exc}")
            log(f"{self.sc.id}: LỖI {type(exc).__name__}: {exc}")
        finally:
            st["finished"] = now()
            self.save()
            await skill.close()
            await sim.close()


def _result_digest(turn: Turn) -> dict:
    r = turn.result
    d = {k: r.get(k) for k in ("subtype", "is_error", "num_turns", "duration_ms", "total_cost_usd", "usage")}
    d["cost"] = round(turn.cost, 4)
    return d


# ---------------------------------------------------------------------------------------------
# Chấm (không gọi Claude)


def grade(runner: ScenarioRunner) -> dict:
    sc, st, out, project = runner.sc, runner.state, runner.out, runner.project
    g: dict = {"scenario": sc.id, "status": st.get("status"), "user_turns": st.get("user_turns", 0)}
    design = find_design_dir(project)
    g["design_dir"] = str(design.relative_to(project)) if design else None
    if design:
        dest = out / "design"
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(design, dest)
        if (project / "CLAUDE.md").exists():
            shutil.copy2(project / "CLAUDE.md", out / "CLAUDE.md")
        g["statuses"] = step_statuses(design)
        g["tier"], g["sensitive"] = read_tier(design)
        ca = subprocess.run([sys.executable, str(REPO / "scripts" / "check_all.py"), str(design), "--verbose"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace",
                            env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        (out / "check_all.txt").write_text(ca.stdout + ca.stderr, encoding="utf-8")
        g["check_all_exit"] = ca.returncode
        g["check_all_fail"] = sum(int(n) for n in re.findall(r"(\d+) FAIL,", ca.stdout))
        g["check_all_warn"] = sum(int(n) for n in re.findall(r"(\d+) WARN$", ca.stdout, re.M))
        suggested = re.search(r"đề xuất: (Gọn|Chuẩn|Mở rộng)", ca.stdout)
        g["tier_suggested"] = suggested.group(1) if suggested else ""
        if VENV_PY.exists():
            rj = out / "render.json"
            rr = subprocess.run([str(VENV_PY), str(REPO / "scripts" / "render_check.py"), str(design), "--headless",
                                 "--json", str(rj)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                                env={**os.environ, **render_env()})
            g["render"] = rr.stdout.strip().splitlines()[0] if rr.stdout.strip() else rr.stderr[-300:]
            g["render_exit"] = rr.returncode
        else:
            g["render"] = "bỏ qua: chưa có evals/.venv"
        terms = sc.expect.get("term_counts", [])
        if terms:  # chỉ để tham khảo: tên cũ có thể nằm hợp lệ ở cột từ cấm của từ điển hay nhật ký
            g["term_counts"] = {t: _count_term(design, t) for t in terms}
    tools = st.get("tools", [])
    g["skill_invoked"] = any(t.startswith("Skill:") and SKILL_NAME in t for t in tools) or skill_in_events(out)
    g["skill_listed"] = SKILL_NAME in json.dumps(st.get("skills_loaded") or [])
    g["ask_user_question_calls"] = sum(1 for t in tools if t == "AskUserQuestion")
    g["skill_minutes"] = round(st.get("skill_seconds", 0) / 60, 1)
    g["sim_minutes"] = round(st.get("sim_seconds", 0) / 60, 1)
    g["cost_usd_equiv"] = {
        "skill": round(st.get("cost_skill", 0.0), 2),
        "sim": round(st.get("cost_sim", 0.0), 2),
    }
    g["limit_waits"] = st.get("limit_waits", 0)
    g["errors"] = st.get("errors", [])
    exp = sc.expect
    checks = {}
    if exp.get("tier") == "auto":  # hạng nào cũng được, miễn khớp hạng số đo đề xuất (foundations.md 8.1)
        checks["hạng khớp số đo"] = bool(g.get("tier_suggested")) and g.get("tier", "").startswith(g["tier_suggested"])
    elif "tier" in exp:
        checks["hạng đúng"] = bool(g.get("tier", "").startswith(exp["tier"]))
    if "sensitive" in exp:
        checks["công tắc đúng"] = bool(g.get("sensitive", "").startswith(exp["sensitive"]))
    checks["4 bước đã duyệt"] = bool(design) and all(
        str(g["statuses"].get(s, "")).startswith("Đã duyệt") for s in "1234")
    checks["check_all không FAIL"] = bool(design) and g.get("check_all_exit") == 0
    if design and "render_exit" in g:
        checks["mọi sơ đồ sạch"] = g["render_exit"] == 0
    checks["skill được gọi"] = g["skill_invoked"]
    checks["không gọi AskUserQuestion (đã tắt)"] = g["ask_user_question_calls"] == 0
    g["checks"] = checks
    g["passed"] = sum(checks.values())
    g["total_checks"] = len(checks)
    (out / "grade.json").write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
    return g


def render_env() -> dict[str, str]:
    """Biến môi trường để render_check.py --headless chạy được ở phiên skill và lúc chấm."""
    env = {"PLAYWRIGHT_BROWSERS_PATH": str(EVALS / ".browsers")}
    if VENV_PY.exists():
        env["SOFTWARE_DESIGN_RENDER_PYTHON"] = str(VENV_PY)
    return env


def skill_in_events(out: Path) -> bool:
    """Skill có được gọi không, đọc từ sự kiện thô (kể cả lượt bị ngắt vì hạn mức)."""
    f = out / "events-skill.jsonl"
    if not f.exists():
        return False
    for line in f.open(encoding="utf-8", errors="replace"):
        if '"Skill"' not in line:
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        for b in (ev.get("message") or {}).get("content") or []:
            if b.get("type") == "tool_use" and b.get("name") == "Skill" and SKILL_NAME in json.dumps(b.get("input")):
                return True
    return False


def _count_term(design: Path, term: str) -> dict[str, int]:
    """Số dòng chứa từ (không phân biệt hoa thường) theo từng file; bỏ dòng nhật ký có ngày trong README."""
    counts: dict[str, int] = {}
    low = term.lower()
    for p in sorted(design.rglob("*.md")):
        n = sum(1 for line in p.read_text(encoding="utf-8", errors="replace").splitlines()
                if low in line.lower() and not (p.name == "README.md" and line.lstrip().startswith("| 20")))
        if n:
            counts[p.relative_to(design).as_posix()] = n
    return counts


def write_summary(run_dir: Path, grades: list[dict]) -> None:
    lines = [f"# Kết quả đợt {run_dir.name}", "", f"Ghi lúc {now()}.", "",
             "| Kịch bản | Trạng thái | Lượt | Đạt | Hạng | check_all | Render | Phút skill / mô phỏng | Chi phí quy đổi (USD) |",
             "| :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- |"]
    for g in grades:
        cost = g.get("cost_usd_equiv", {})
        lines.append(
            f"| `{g['scenario']}` | {g['status']} | {g['user_turns']} | {g.get('passed', 0)}/{g.get('total_checks', 0)} "
            f"| {g.get('tier', '—') or '—'} | {g.get('check_all_fail', '—')} FAIL, {g.get('check_all_warn', '—')} WARN "
            f"| {g.get('render', '—')} | {g.get('skill_minutes', 0)} / {g.get('sim_minutes', 0)} "
            f"| {cost.get('skill', 0)} + {cost.get('sim', 0)} |")
    lines += ["", "Chi phí quy đổi là con số `total_cost_usd` CLI báo theo giá API; chạy bằng gói thì không bị "
              "tính tiền, chỉ dùng để so sánh độ nặng giữa các kịch bản.", ""]
    for g in grades:
        lines.append(f"## `{g['scenario']}`")
        for name, ok in g.get("checks", {}).items():
            lines.append(f"- {'Đạt' if ok else '**Trượt**'}: {name}")
        for term, per_file in g.get("term_counts", {}).items():
            where = ", ".join(f"{f} ({n})" for f, n in per_file.items()) or "không còn"
            lines.append(f"- Tham khảo, số dòng chứa \"{term}\": {where}")
        if g.get("limit_waits"):
            lines.append(f"- Chờ hạn mức: {g['limit_waits']} lần")
        if g.get("errors"):
            lines.append(f"- Lỗi runner: {len(g['errors'])} (xem state.json)")
        lines.append("")
    (run_dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------------------------
# Kiểm môi trường


def preflight(quiet: bool = False) -> bool:
    ok = True
    exe = shutil.which("claude")
    if not exe:
        print("✗ Không thấy lệnh claude trong PATH")
        return False
    ver = subprocess.run([exe, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(f"✓ claude: {ver.stdout.strip()} ({exe})")
    auth = subprocess.run([exe, "auth", "status"], capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    try:
        info = json.loads(auth.stdout)
    except json.JSONDecodeError:
        info = {}
    if info.get("loggedIn"):
        print(f"✓ Đã đăng nhập ({info.get('authMethod', '?')})")
        if os.environ.get("ANTHROPIC_API_KEY"):
            print("! ANTHROPIC_API_KEY đang đặt: CLI có thể dùng key thay cho gói. Bỏ biến này nếu chỉ muốn dùng gói.")
    else:
        print("✗ Claude Code CLI chưa đăng nhập: chạy `claude auth login` (đăng nhập gói)")
        ok = False
    print(("✓" if VENV_PY.exists() else "✗") + f" Python cho render: {VENV_PY}")
    browsers = EVALS / ".browsers"
    print(("✓" if any(browsers.glob("chromium*")) else "✗") + f" Chromium không giao diện: {browsers}")
    every = all_scenarios()
    print(f"✓ {len(every)} kịch bản: {', '.join(every)}")
    for sc in every.values():
        if len(sc.persona_text) > 25000:
            print(f"✗ {sc.id}: persona dài {len(sc.persona_text)} ký tự, có thể vượt giới hạn dòng lệnh Windows")
            ok = False
    return ok


async def smoke(args: argparse.Namespace) -> int:
    """Một lượt rất ngắn bằng model nhẹ: kiểm luồng JSON, nạp skill, nối phiên, sự kiện hạn mức."""
    run_dir = RESULTS / ("smoke-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
    run_dir.mkdir(parents=True)
    project = Path(args.work_root) / run_dir.name / "project"
    project.mkdir(parents=True)
    copy_skill(project)
    run = Run(run_dir, args.weekly_stop, None)
    base = ["--model", args.smoke_model, "--setting-sources", "project", "--strict-mcp-config", "--tools", ""]
    sess = ClaudeSession("smoke", project, base, run_dir / "events.jsonl", run_dir / "stderr.log", run, 300)
    ok = True
    try:
        await sess.start()
        t1 = await sess.send("Trả lời đúng một chữ: OK")
        skills = json.dumps(((sess.init or {}).get("skills") or []) + ((sess.init or {}).get("slash_commands") or []),
                            ensure_ascii=False)
        print(f"✓ Lượt 1: '{t1.text[:40]}' — phiên {sess.session_id}, model {(sess.init or {}).get('model')}")
        print(("✓" if SKILL_NAME in skills else "✗") + f" Skill {SKILL_NAME} được phiên nạp (skills / slash_commands)")
        ok &= SKILL_NAME in skills
        t2 = await sess.send("Trả lời đúng một chữ: HAI")
        print(("✓" if "HAI" in t2.text.upper() else "✗") + f" Lượt 2 cùng tiến trình: '{t2.text[:40]}'")
        await sess.close()
        await sess.start(resume=sess.session_id)
        t3 = await sess.send("Lượt đầu tiên mình bảo bạn trả lời chữ gì? Trả lời đúng chữ đó.")
        print(("✓" if "OK" in t3.text.upper() else "✗") + f" Nối phiên ở tiến trình mới (--resume): '{t3.text[:40]}'")
        ok &= "OK" in t3.text.upper()
        v = [float(t.result.get("total_cost_usd") or 0) for t in (t1, t2, t3)]
        print(f"  total_cost_usd ba lượt (raw): {v[0]:.5f}, {v[1]:.5f}, {v[2]:.5f}")
        if v[0] > 0 and v[1] >= 1.6 * v[0]:
            print("  → Có vẻ CỘNG DỒN theo tiến trình: dùng --cost-mode cumulative."
                  + (" Lượt 3 sau --resume cũng cộng cả lịch sử cũ." if v[2] >= v[1] else ""))
        else:
            print("  → Có vẻ TÍNH RIÊNG TỪNG LƯỢT: dùng --cost-mode per-turn (mặc định).")
        print("  (Chạy bằng gói thì không bị tính tiền; số này chỉ để so độ nặng và đặt chốt chặn.)")
    except Exception as exc:  # noqa: BLE001
        print(f"✗ Lỗi: {type(exc).__name__}: {exc} (xem {run_dir})")
        ok = False
    finally:
        await sess.close()
    if run.rate_log.exists():
        lines = run.rate_log.read_text(encoding="utf-8").splitlines()
        print(f"✓ CLI phát {len(lines)} sự kiện hạn mức; mẫu: {lines[-1][:300]}")
        print("  Có trường utilization kiểu seven_day thì runner tự ngừng ở --weekly-stop.")
    else:
        print("! CLI không phát sự kiện hạn mức: runner không tự đọc được mức tuần; theo dõi bằng tay và dùng file STOP.")
    print(f"Nhật ký: {run_dir}")
    return 0 if ok else 1


# ---------------------------------------------------------------------------------------------


async def main_async(args: argparse.Namespace) -> int:
    work_root = Path(args.work_root)
    if args.resume_run:
        run_dir = RESULTS / args.resume_run
        if not run_dir.is_dir():
            raise SystemExit(f"Không thấy đợt {run_dir}")
        (run_dir / "STOP").unlink(missing_ok=True)
        meta = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
        for k in ("skill_model", "sim_model"):
            setattr(args, k, meta[k])
        args.cost_mode = meta.get("cost_mode", args.cost_mode)
        scenarios = pick(queue_spec(meta))
    else:
        spec = args.scenarios or ",".join(all_scenarios())
        if args.cycles > 1:  # lặp cả hàng đợi: lần k mang hậu tố -r<k>; dừng bằng hạn chót, chốt chặn hay STOP
            spec = ",".join([spec] * args.cycles)
        args.scenarios = spec
        scenarios = pick(spec)
        run_id = args.run_id or dt.datetime.now().strftime("%Y%m%d-%H%M")
        run_dir = RESULTS / run_id
        if run_dir.exists() and not args.dry_run:
            raise SystemExit(f"Đợt {run_id} đã có; dùng --resume-run {run_id} hay --run-id khác")
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "run.json").write_text(json.dumps({
            "started": now(), "scenarios": [s.id for s in scenarios], "queue": args.scenarios or "",
            "skill_model": args.skill_model, "sim_model": args.sim_model, "cost_mode": args.cost_mode,
            "work_root": str(work_root), "git": _git_head(),
        }, ensure_ascii=False, indent=1), encoding="utf-8")
    global LOG_FILE
    LOG_FILE = run_dir / "run.log"
    global COST_MODE
    COST_MODE = args.cost_mode
    deadline = dt.datetime.fromisoformat(args.deadline) if args.deadline else None
    run = Run(run_dir, args.weekly_stop, deadline, parse_pause(args.pause))
    if args.budget is not None:
        (run_dir / "BUDGET").write_text(f"{args.budget}\n", encoding="utf-8")
    runners = [ScenarioRunner(sc, run, args, work_root) for sc in scenarios]

    for r in runners:
        if args.resume_run and r.state_file.exists():
            r.state = json.loads(r.state_file.read_text(encoding="utf-8"))
            run.cost_total += r.state.get("cost_skill", 0.0) + r.state.get("cost_sim", 0.0)
        else:
            r.setup()

    if args.dry_run:
        for r in runners:
            log(f"{r.sc.id}: dự án {r.project}")
            log(f"  skill: claude -p ... {' '.join(skill_args(args.skill_model)[:8])} ...")
            log(f"  mô phỏng: model {args.sim_model}, công cụ {r.sc.persona_tools or 'không'}, "
                f"persona {len(r.sc.persona_text)} ký tự")
            log(f"  câu mở đầu: {r.sc.opening[:90]}...")
            log(f"  điều kiện xong: {r.sc.done}; đã xong ngay từ đầu? {is_done(r.project, r.sc.done)}")
        return 0

    todo = [r for r in runners if r.state.get("status") not in ("done", "max_turns", "sim_end")]
    log(f"Đợt {run_dir.name}: {len(todo)} kịch bản trong hàng đợi, song song tối đa {args.parallel}; "
        f"skill {args.skill_model}, mô phỏng {args.sim_model}; nghỉ {args.pause or 'không'}; "
        f"hạn chót {args.deadline or 'không'}; chốt chặn chi phí {run.budget() or 'chưa đặt'}; "
        f"đã tiêu {run.cost_total:.1f} USD quy đổi")
    sem = asyncio.Semaphore(args.parallel)

    async def one(r: ScenarioRunner) -> None:
        async with sem:
            if run.should_stop():
                log(f"{r.sc.id}: không mở ({run.stop_reason})")
                return
            log(f"{r.sc.id}: bắt đầu — {r.sc.title}")
            await r.execute()

    await asyncio.gather(*(one(r) for r in todo))
    grades = []
    for r in runners:
        if r.state.get("status") in ("ready",):
            continue
        log(f"{r.sc.id}: chấm")
        grades.append(grade(r))
    write_summary(run_dir, grades)
    log(f"Xong. Tóm tắt: {run_dir / 'summary.md'}")
    return 0


def _git_head() -> str:
    p = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", *SKILL_PARTS],
                           capture_output=True, text=True).stdout.strip()
    return p.stdout.strip() + (" (skill có sửa chưa commit)" if dirty else "")


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    os.environ.update(render_env())  # phiên skill (con của runner) render được bằng render_check.py --headless
    ap = argparse.ArgumentParser(description="Chạy kịch bản nhiều lượt (lớp C) cho skill software-design.")
    ap.add_argument("--scenarios", help="danh sách mã kịch bản, ví dụ c1 hay c2,c3,c4 (mặc định: tất cả)")
    ap.add_argument("--parallel", type=int, default=4, help="số kịch bản chạy cùng lúc (mặc định 4)")
    ap.add_argument("--cycles", type=int, default=1,
                    help="lặp cả hàng đợi N lần (mặc định 1); dùng số lớn cùng --deadline để chạy tới giờ chót")
    ap.add_argument("--skill-model", default="claude-opus-5-5")
    ap.add_argument("--sim-model", default="claude-sonnet-5-5")
    ap.add_argument("--turn-timeout", type=float, default=40, help="phút tối đa cho một lượt (mặc định 40)")
    ap.add_argument("--limit-wait", type=float, default=900,
                    help="giây chờ khi chạm hạn mức mà CLI không báo giờ reset (mặc định 900)")
    ap.add_argument("--weekly-stop", type=float, default=0.90,
                    help="ngừng mở lượt mới khi CLI báo hạn mức tuần ≥ mức này (mặc định 0.90)")
    ap.add_argument("--deadline", help="giờ chót dừng mọi kịch bản, ví dụ 2026-12-21T08:45")
    ap.add_argument("--pause", help="khung giờ nghỉ mỗi ngày, ví dụ 23:00-00:00: không gửi lượt mới, hết giờ chạy tiếp")
    ap.add_argument("--budget", type=float, help="chốt chặn chi phí quy đổi (USD) của cả đợt; ghi vào file BUDGET, "
                    "sửa file đó lúc đang chạy được")
    ap.add_argument("--cost-mode", choices=["cumulative", "per-turn"], default="per-turn",
                    help="total_cost_usd của CLI cộng dồn theo tiến trình hay tính riêng từng lượt (--smoke cho biết)")
    ap.add_argument("--run-id", help="tên đợt (mặc định: ngày-giờ)")
    ap.add_argument("--resume-run", help="nối tiếp một đợt đã tạm dừng")
    ap.add_argument("--work-root", default=str(DEFAULT_WORK_ROOT), help="nơi đặt thư mục dự án tạm")
    ap.add_argument("--dry-run", action="store_true", help="dựng thư mục, in cấu hình, không gọi Claude")
    ap.add_argument("--check", action="store_true", help="kiểm môi trường rồi thoát")
    ap.add_argument("--smoke", action="store_true",
                    help="chạy hai lượt rất ngắn bằng model nhẹ để kiểm đường chạy (tốn rất ít hạn mức)")
    ap.add_argument("--smoke-model", default="claude-haiku-5-5")
    ap.add_argument("--regrade", help="chấm lại một đợt đã chạy (không gọi Claude)")
    args = ap.parse_args(argv)
    if args.check:
        return 0 if preflight() else 1
    if args.smoke:
        return asyncio.run(smoke(args)) if preflight() else 1
    if args.regrade:
        run_dir = RESULTS / args.regrade
        meta = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
        run = Run(run_dir, args.weekly_stop, None)
        grades = []
        for sc in pick(queue_spec(meta)):
            r = ScenarioRunner(sc, run, args, Path(meta["work_root"]))
            if r.state_file.exists():
                r.state = json.loads(r.state_file.read_text(encoding="utf-8"))
                grades.append(grade(r))
        write_summary(run_dir, grades)
        print(f"Đã chấm lại: {run_dir / 'summary.md'}")
        return 0
    if os.environ.get("EVALS_FAKE_CLAUDE"):
        print("! EVALS_FAKE_CLAUDE đang đặt: dùng claude giả để kiểm runner, không gọi Claude thật.")
    elif not args.dry_run and not preflight():
        print("Môi trường chưa sẵn sàng; sửa các dòng ✗ ở trên rồi chạy lại.")
        return 1
    return asyncio.run(main_async(args))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
