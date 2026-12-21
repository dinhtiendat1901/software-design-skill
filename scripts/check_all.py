#!/usr/bin/env python3
"""Kiểm cả hồ sơ thiết kế một lượt: chạy script kiểm của mọi bước đã bắt đầu (skill software-design).

Dùng:   python check_all.py [thư mục tài liệu] [--verbose]   (mặc định: docs/design)
        --verbose, -v: in đủ mọi FAIL và cả nội dung từng WARN (mặc định chỉ in số WARN).
        -h, --help: in trợ giúp này.
Đọc trạng thái các bước trong README.md. Bước 'Đã duyệt', 'Chờ duyệt', 'Cần rà lại' chạy với --gate
(tài liệu đã khép phải sạch); bước 'Đang làm' chạy chế độ thường; bước 'Chưa bắt đầu' bỏ qua.
In mỗi bước một dòng kết quả kèm các FAIL; chi tiết xem bằng script của bước đó. Đầu tiên in Hồ sơ quy
mô: hạng đã ghi, số đo hiện tại, hạng đề xuất (foundations.md mục 8); số đo vượt ngưỡng hạng đã ghi thì
tính là FAIL "cần nâng hạng".
Mã thoát: 0 = không có FAIL, 1 = có FAIL ở ít nhất một bước hay cần nâng hạng, 2 = thiếu file trạng thái.

Dùng khi: cổng duyệt lại một bước đã mở lại (thấy ngay bước sau nào bị ảnh hưởng), lúc rà lại các
bước 'Cần rà lại', và bất cứ khi nào cần biết hồ sơ còn khớp với chính nó (foundations.md mục 9).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_step1 as s1  # noqa: E402
import check_step2 as s2  # noqa: E402
import check_step3 as s3  # noqa: E402
import check_step4 as s4  # noqa: E402
import scale  # noqa: E402

MODULES = {"1": s1, "2": s2, "3": s3, "4": s4}
GATE_STATUSES = ("Chờ duyệt", "Cần rà lại")
MAX_LINES = 8


def step_statuses(directory: Path) -> dict[str, str]:
    state = directory / s1.STATE_FILE
    if not state.exists():
        return {}
    text = s2.blank_comments(state.read_text(encoding="utf-8"))
    t = s2.find(s2.tables(text), "Bước", "Trạng thái")
    if t is None:
        return {}
    bc, vc = s2.col(t, "Bước"), s2.col(t, "Trạng thái")
    return {s2.cell(cells, bc): s2.cell(cells, vc) for _, cells in t.rows}


def run(directory: Path) -> tuple[list[tuple[str, str, str, object]], int]:
    """[(bước, trạng thái, chế độ, Report hay None)], mã thoát."""
    statuses = step_statuses(directory)
    if not statuses:
        return [], 2
    rows, worst = [], 0
    for step, module in MODULES.items():
        status = statuses.get(step, "Chưa bắt đầu")
        if status in ("", "Chưa bắt đầu"):
            rows.append((step, status or "Chưa bắt đầu", "bỏ qua", None))
            continue
        gate = status in GATE_STATUSES or status.startswith("Đã duyệt")
        rep, code = module.run(directory, gate)
        rows.append((step, status, "--gate" if gate else "thường", rep))
        if code == 2 or rep.count("FAIL"):
            worst = 1
    return rows, worst


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    flags = [a for a in argv[1:] if a.startswith("-")]
    if "-h" in flags or "--help" in flags:
        print(__doc__)
        return 0
    args = [a for a in argv[1:] if not a.startswith("-")]
    directory = Path(args[0]) if args else Path("docs/design")
    verbose = "--verbose" in flags or "-v" in flags
    rows, code = run(directory)
    if code == 2:
        print(f"Không đọc được bảng trạng thái các bước trong {directory / s1.STATE_FILE}")
        return 2
    print(f"Kiểm cả hồ sơ — {directory}\n")
    prof, measures, rec, why, verdict = scale.compare(directory)
    tier = prof.tier or "chưa ghi (coi như Chuẩn)"
    print(f"Hồ sơ quy mô: hạng {tier}; số đo: {scale.describe(measures)}; đề xuất: {rec}")
    if verdict == "nâng":
        code = 1
        print(f"       FAIL {scale.upgrade_message(prof, rec, why)}")
    elif verdict == "hạ":
        print(f"       INFO số đo hợp hạng {rec}; chỉ hạ hạng khi người dùng muốn")
    near = scale.near_boundary(measures, rec)
    if near and verdict in ("khớp", "chưa ghi"):
        print(f"       INFO sát ngưỡng: {'; '.join(near)}")
    print()
    for step, status, mode, rep in rows:
        if rep is None:
            print(f"Bước {step}: {status} — bỏ qua")
            continue
        own = [i for items in rep.issues.values() for i in items if not i.msg.startswith("Hồ sơ quy mô:")]
        fails = [i for i in own if i.level == "FAIL"]
        warns = sum(1 for i in own if i.level == "WARN")
        print(f"Bước {step}: {status} — {mode}: {len(fails)} FAIL, {warns} WARN")
        shown = fails if verbose else fails[:MAX_LINES]
        for issue in shown:
            print(f"       FAIL {issue.where}  {issue.msg}")
        if len(fails) > len(shown):
            print(f"       … và {len(fails) - len(shown)} FAIL nữa — chạy check_step{step}.py hay thêm --verbose để xem đủ")
        if verbose:
            for issue in (i for i in own if i.level == "WARN"):
                print(f"       WARN {issue.where}  {issue.msg}")
    print("\nKết quả: " + ("có FAIL — hồ sơ chưa khớp" if code else "không có FAIL"))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
