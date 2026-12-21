"""Test cho các sửa đổi sau đợt xác nhận xac-nhan-1, -2, -4 và -5
(notes/ket-qua-dem-2026-12-21.md, mục 7, 8, 10 và 11).

Sơ đồ bối cảnh tách đôi (biên ngoài đông) không còn sinh cảnh báo giả, và Bước 3 được chia sơ đồ khối
theo cùng các nhóm đó. Chạy không giao diện, render_check.py chụp được ảnh từng sơ đồ (--shots) để xem
tận mắt chỗ script không dò được.
"""
from __future__ import annotations

import contextlib
import io
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_step1 as s1  # noqa: E402
import check_step3 as s3  # noqa: E402
import render_check as rc  # noqa: E402

BANKING = ROOT / "assets" / "examples" / "banking"
NOT_ON_C4 = "không có trên C4Context"
SPLIT_C4C = "sơ đồ C4Container — chỉ chia khi"


def first_block(text: str, kind: str) -> str:
    m = re.search(r"```mermaid\n(?:%%.*\n)?" + kind + r"\n.*?\n```", text, flags=re.S)
    assert m, kind
    return m.group(0)


def drop_lines(block: str, *aliases: str) -> str:
    """Bỏ mọi dòng nhắc tới alias (khai báo, Rel, UpdateRelStyle)."""
    keep = [ln for ln in block.splitlines() if not any(re.search(rf"\b{a}\b", ln) for a in aliases)]
    return "\n".join(keep)


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.dir = self.tmp / "design"
        shutil.copytree(BANKING, self.dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def msgs(rep, level: str) -> list[str]:
        return [i.msg for items in rep.issues.values() for i in items if i.level == level]

    def add_externals(self, n: int) -> None:
        """Thêm n hệ thống ngoài (alias extN) vào sơ đồ bối cảnh, mỗi cái một Rel từ hệ thống trung tâm."""
        path = self.dir / "01-context.md"
        text = path.read_text(encoding="utf-8")
        block = first_block(text, "C4Context")
        sys_alias = re.search(r"^\s*System\((\w+),", block, flags=re.M).group(1)
        lines = block.splitlines()
        at = next(i for i, ln in enumerate(lines) if "System_Ext(" in ln)
        for k in range(n):
            lines.insert(at, f'        System_Ext(ext{k}, "Đối tác {k}", "Nhận yêu cầu")')
        rel_at = next(i for i, ln in enumerate(lines) if ln.strip().startswith("Rel("))
        for k in range(n):
            lines.insert(rel_at, f'    Rel({sys_alias}, ext{k}, "Gửi yêu cầu {k}")')
        path.write_text(text.replace(block, "\n".join(lines), 1), encoding="utf-8")

    def split_context(self, drop_everywhere: tuple[str, ...] = ()) -> None:
        """1A: Khách hàng + Mạng Liên ngân hàng; 1B: Nhân viên Đối soát + Cổng Thông báo."""
        path = self.dir / "01-context.md"
        text = path.read_text(encoding="utf-8")
        block = first_block(text, "C4Context")
        a = drop_lines(block, "opsStaff", "notifySvc", *drop_everywhere)
        b = drop_lines(block, "customer", "interbank", *drop_everywhere)
        path.write_text(text.replace(block, f"{a}\n\n{b}", 1), encoding="utf-8")


class SplitContextTest(Base):
    def test_actor_on_either_diagram_counts(self):
        self.split_context()
        rep, _ = s1.run(self.dir)
        self.assertFalse([m for m in self.msgs(rep, "WARN") if NOT_ON_C4 in m])
        self.assertTrue(any("có 2 sơ đồ C4Context" in m for m in self.msgs(rep, "WARN")))

    def test_crowded_edge_split_needs_no_reminder(self):
        """4 hệ thống ngoài: một sơ đồ không xếp sạch được, tách là cách khuyến nghị nên không nhắc."""
        self.add_externals(2)
        self.split_context()
        rep, _ = s1.run(self.dir)
        self.assertFalse([m for m in self.msgs(rep, "WARN") if "sơ đồ C4Context mà biên ngoài" in m])

    def test_actor_on_neither_diagram_still_warns(self):
        self.split_context(drop_everywhere=("opsStaff",))
        rep, _ = s1.run(self.dir)
        hits = [m for m in self.msgs(rep, "WARN") if NOT_ON_C4 in m]
        self.assertEqual(len(hits), 1)
        self.assertIn("Nhân viên Đối soát", hits[0])


class SplitContainerTest(Base):
    def duplicate_container(self) -> None:
        path = self.dir / "03-architecture.md"
        text = path.read_text(encoding="utf-8")
        block = first_block(text, "C4Container")
        path.write_text(text.replace(block, f"{block}\n\n{block}", 1), encoding="utf-8")

    def test_two_container_diagrams_warn_when_edge_is_small(self):
        self.duplicate_container()
        rep, _ = s3.run(self.dir)
        self.assertTrue(any(SPLIT_C4C in m for m in self.msgs(rep, "WARN")))

    def test_four_externals_allow_split_container(self):
        """Bối cảnh một sơ đồ nhưng có 4 hệ thống ngoài: biên đông, chia sơ đồ khối không bị nhắc."""
        self.add_externals(2)
        self.duplicate_container()
        rep, _ = s3.run(self.dir)
        self.assertFalse(any(SPLIT_C4C in m for m in self.msgs(rep, "WARN")))

    def test_split_context_allows_split_container(self):
        self.split_context()
        self.duplicate_container()
        rep, _ = s3.run(self.dir)
        self.assertFalse(any(SPLIT_C4C in m for m in self.msgs(rep, "WARN")))
        self.assertFalse(any("chưa có trên C4Container" in m for m in self.msgs(rep, "WARN") + self.msgs(rep, "FAIL")))


class HeadlessShotsTest(unittest.TestCase):
    """xac-nhan-4, C2: chạy không giao diện, skill tự viết script chụp ảnh bằng Python không có Playwright,
    hỏng, rồi nhờ người dùng tự mở sơ đồ xem."""

    def test_shot_name_is_flat_and_unique_per_block(self):
        self.assertEqual(rc.shot_name("03-architecture.md:19"), "03-architecture.md_19.png")
        self.assertEqual(rc.shot_name("domains/BILLING.md:133"), "domains_BILLING.md_133.png")

    def test_page_marks_the_block_to_shoot(self):
        self.assertIn("holder.dataset.shot = String(i)", rc.PAGE)

    def test_shots_need_headless(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = rc.main(["render_check.py", str(BANKING), "--shots"])
        self.assertEqual(code, 2)
        self.assertIn("--headless", out.getvalue())

    def test_guide_points_headless_runs_to_shots(self):
        text = (ROOT / "references" / "step-1-context.md").read_text(encoding="utf-8")
        self.assertIn("--headless --only 03-architecture.md --shots", text)
        self.assertIn("Không tự viết script chụp", text)


class ClippedLabelTest(unittest.TestCase):
    """xac-nhan-4: ảnh chụp cho thấy nhãn mũi tên dài trên sơ đồ bối cảnh hẹp (một tác nhân, không hệ thống
    ngoài) bị cắt ở mép phải, mà script vẫn chấm sạch. Gặp ở 4/4 hồ sơ Gọn của xac-nhan-3 và ví dụ
    book-club."""

    def test_page_checks_text_outside_the_svg(self):
        self.assertIn('found.overlaps = [...found.overlaps, ...clipped(box.querySelector("svg"))]', rc.PAGE)
        self.assertIn(rc.CUT_MARK, rc.PAGE)

    def test_cut_text_is_its_own_problem(self):
        r = {"ok": True, "missing": [], "overlaps": [f'chữ "Ghi sách mới" {rc.CUT_MARK}', 'nhãn "A" chồng nhãn "B"']}
        probs = rc.problems_of(r)
        self.assertTrue(any(p.startswith("chồng/xuyên: ") and rc.CUT_MARK not in p for p in probs))
        self.assertTrue(any(p.startswith("chữ bị cắt: ") and "rút nhãn" in p for p in probs))

    def test_guide_says_shorten_not_shift(self):
        text = (ROOT / "references" / "step-1-context.md").read_text(encoding="utf-8")
        self.assertIn("**Nhãn bị cắt ở mép:**", text)
        self.assertIn("Không dời nhãn sang trái bằng `$offsetX`", text)

    def test_book_club_label_is_short(self):
        text = (ROOT / "assets" / "examples" / "book-club" / "01-context.md").read_text(encoding="utf-8")
        labels = re.findall(r'^\s*Rel\(librarian, loanBook, "([^"]+)"\)', text, flags=re.M)
        self.assertEqual(len(labels), 1)
        self.assertLessEqual(len(labels[0]), 42)


class QuotedAssumptionLabelTest(Base):
    """xac-nhan-5, C6: ô Việc còn dở ghi "Xác nhận 4 `[Giả định]` của …" bị báo "còn [Giả định]", skill phải
    viết lại câu để né cảnh báo giả."""

    LEFTOVER = "còn [Giả định]"

    def test_label_in_backticks_is_a_mention(self):
        self.assertFalse(s1.has_assumption("| 2 | `PAYMENT` | Xác nhận 4 `[Giả định]` của `RECURRING_RUN` |"))
        self.assertTrue(s1.has_assumption("| `DAY_OF_MONTH` | Ngày chạy 1–28 [Giả định] |"))
        self.assertTrue(s1.has_assumption("Nhãn `x` rồi [Giả định] thật"))

    def test_checker_skips_the_mention(self):
        path = self.dir / "open-questions.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nGhi chú: nhãn `[Giả định]` là chỗ Claude phải đoán.\n",
                        encoding="utf-8")
        rep, _ = s1.run(self.dir)
        self.assertFalse(any(self.LEFTOVER in m for m in self.msgs(rep, "WARN")))

    def test_checker_still_flags_a_real_label(self):
        path = self.dir / "open-questions.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nKhách trả cọc 50% [Giả định]\n", encoding="utf-8")
        rep, _ = s1.run(self.dir)
        self.assertTrue(any(self.LEFTOVER in m for m in self.msgs(rep, "WARN")))


class ShellEditRuleTest(unittest.TestCase):
    """xac-nhan-4: cả C2, C3, C6 sửa tài liệu bằng sed -i, cat >> hay python heredoc; phiên thật phải xin
    quyền mỗi lần và người dùng không thấy diff."""

    def test_foundations_prefers_edit_tools(self):
        text = (ROOT / "references" / "foundations.md").read_text(encoding="utf-8")
        self.assertIn("Sửa tài liệu bằng công cụ sửa và ghi file (Edit, Write)", text)

    def test_own_scripts_print_utf8(self):
        """xac-nhan-5, C3: script đổi tên tự viết dừng ở lệnh print đầu tiên vì console Windows dùng cp1252."""
        text = (ROOT / "references" / "foundations.md").read_text(encoding="utf-8")
        self.assertIn('`sys.stdout.reconfigure(encoding="utf-8")`', text)


if __name__ == "__main__":
    unittest.main()
