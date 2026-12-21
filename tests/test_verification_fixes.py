"""Test cho các sửa đổi sau đợt xác nhận xac-nhan-1 và xac-nhan-2 (notes/ket-qua-dem-2026-12-21.md,
mục 7 và 8).

Sơ đồ bối cảnh tách đôi (biên ngoài đông) không còn sinh cảnh báo giả, và Bước 3 được chia sơ đồ khối
theo cùng các nhóm đó.
"""
from __future__ import annotations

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


if __name__ == "__main__":
    unittest.main()
