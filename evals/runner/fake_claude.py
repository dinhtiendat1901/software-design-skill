#!/usr/bin/env python3
"""`claude -p` giả, chỉ để kiểm runner mà không tốn hạn mức (đặt EVALS_FAKE_CLAUDE=<đường dẫn file này>).

Đọc tin nhắn luồng JSON từ stdin, phát sự kiện init / assistant / result như CLI thật.
- Vai skill (có --permission-mode): lượt 1 gọi công cụ Skill; lượt FAKE_DONE_TURN (mặc định 3) chép ví dụ
  book-club vào docs/design (mọi bước đã duyệt) để runner thấy kịch bản xong. FAKE_LIMIT_TURN=n: lượt n
  lần đầu trả lỗi hết hạn mức.
- Vai người dùng mô phỏng: trả lời "Duyệt", hay [[KẾT THÚC]] khi FAKE_SIM_END_TURN đạt.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
import uuid
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def emit(ev: dict) -> None:
    sys.stdout.write(json.dumps(ev, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main(argv: list[str]) -> int:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    is_skill = "--permission-mode" in argv
    sid = argv[argv.index("--resume") + 1] if "--resume" in argv else str(uuid.uuid4())
    model = argv[argv.index("--model") + 1] if "--model" in argv else "?"
    cwd = Path.cwd()
    skills = ["software-design"] if (cwd / ".claude" / "skills" / "software-design").exists() else []
    counter = cwd / (".fake-skill-turns" if is_skill else ".fake-sim-turns")
    emit({"type": "system", "subtype": "init", "session_id": sid, "model": model, "skills": skills})
    total = 0.0  # chỉ để tính; total_cost_usd phát ra theo từng lượt như CLI 2.1.316
    for raw in sys.stdin:
        if not raw.strip():
            continue
        json.loads(raw)
        time.sleep(float(os.environ.get("FAKE_DELAY", "0")))
        n = int(counter.read_text()) + 1 if counter.exists() else 1
        counter.write_text(str(n))
        if is_skill:
            limit_flag = cwd / ".fake-limit-done"
            if str(n) == os.environ.get("FAKE_LIMIT_TURN") and not limit_flag.exists():
                limit_flag.write_text("1")
                counter.write_text(str(n - 1))
                emit({"type": "result", "subtype": "error", "is_error": True, "session_id": sid,
                      "result": "Claude AI usage limit reached"})
                continue
            content = []
            if n == 1:
                content.append({"type": "tool_use", "name": "Skill", "input": {"skill": "software-design"}})
            if n == int(os.environ.get("FAKE_DONE_TURN", "3")):
                dest = cwd / "docs" / "design"
                if not dest.exists():
                    shutil.copytree(REPO / "assets" / "examples" / "book-club", dest)
                content.append({"type": "tool_use", "name": "Write",
                                "input": {"file_path": str(dest / "README.md")}})
            content.append({"type": "text", "text": f"Lượt {n} của skill. 1. Duyệt Bước {n}? a) Duyệt b) Cần sửa"})
            emit({"type": "assistant", "message": {"role": "assistant", "content": content}})
            total += 0.5
            emit({"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "rateLimitType": "five_hour",
                  "unifiedWindows": {"seven_day": {"utilization": float(os.environ.get("FAKE_WEEKLY", "0.5"))}}}})
            emit({"type": "result", "subtype": "success", "is_error": False, "session_id": sid,
                  "result": content[-1]["text"], "total_cost_usd": 0.5, "num_turns": 1, "usage": {}})
        else:
            end = os.environ.get("FAKE_SIM_END_TURN")
            text = "[[KẾT THÚC]]" if end and n >= int(end) else "1a — Duyệt"
            emit({"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}})
            total += 0.01
            emit({"type": "result", "subtype": "success", "is_error": False, "session_id": sid,
                  "result": text, "total_cost_usd": 0.01, "usage": {}})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
