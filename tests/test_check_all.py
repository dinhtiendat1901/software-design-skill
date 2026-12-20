"""Test cho scripts/check_all.py (kiểm cả hồ sơ một lượt theo trạng thái từng bước).

Chạy: python -m unittest discover -s tests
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

import check_all as chk  # noqa: E402

EXAMPLE = ROOT / "assets" / "examples" / "banking"


class CheckAllTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.dir = self.tmp / "design"
        shutil.copytree(EXAMPLE, self.dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def set_status(self, step: str, status: str) -> None:
        path = self.dir / "README.md"
        text = path.read_text(encoding="utf-8")
        text = re.sub(rf"(\| {step} \| [^|]*\| )[^|]*?( \|)", rf"\g<1>{status}\g<2>", text, count=1)
        path.write_text(text, encoding="utf-8")

    def test_example_is_clean(self) -> None:
        rows, code = chk.run(self.dir)
        self.assertEqual(code, 0)
        self.assertEqual([r[2] for r in rows], ["--gate"] * 4)

    def test_change_in_step2_shows_up_in_step4(self) -> None:
        path = self.dir / "domains" / "LEDGER.md"
        text = path.read_text(encoding="utf-8")
        anchor = next(l for l in text.splitlines() if l.startswith("| `INV-LEDGER-05`"))
        text = text.replace(anchor, anchor + "\n| `INV-LEDGER-06` | Tối đa 5 `BALANCE_HOLD` ở `HELD` mỗi `ACCOUNT`. "
                            "| `ACCOUNT`, `BALANCE_HOLD` | Từ chối giữ tiền mới. |", 1)
        path.write_text(text, encoding="utf-8")
        self.set_status("3", "Cần rà lại")
        self.set_status("4", "Cần rà lại")
        rows, code = chk.run(self.dir)
        self.assertEqual(code, 1)
        by_step = {r[0]: r for r in rows}
        self.assertEqual(by_step["3"][3].count("FAIL"), 0)
        fails = [i.msg for items in by_step["4"][3].issues.values() for i in items if i.level == "FAIL"]
        self.assertTrue(any("INV-LEDGER-06" in m for m in fails), fails)

    def test_unstarted_step_is_skipped(self) -> None:
        self.set_status("4", "Chưa bắt đầu")
        rows, _ = chk.run(self.dir)
        self.assertEqual(rows[3][2], "bỏ qua")

    def test_missing_state_file(self) -> None:
        (self.dir / "README.md").unlink()
        _, code = chk.run(self.dir)
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
