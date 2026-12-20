"""Test cho scripts/scale.py: hồ sơ quy mô, số đo, đề xuất hạng, nhận diện đổi hạng (foundations.md mục 8).

Chạy: python -m unittest discover -s tests
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_all  # noqa: E402
import check_step1 as s1  # noqa: E402
import check_step2 as s2  # noqa: E402
import scale  # noqa: E402

COMPACT = ROOT / "assets" / "examples" / "book-club"
BANKING = ROOT / "assets" / "examples" / "banking"
NEW_DOMAIN_ROW = ("| `MEMBERSHIP` | Vùng Hội viên | Supporting | Giữ danh sách hội viên do Thủ thư ghi | "
                  "Mượn trả sách |")


class ScaleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def copy(self, src: Path) -> Path:
        dst = self.tmp / src.name
        shutil.copytree(src, dst)
        return dst

    def edit(self, path: Path, old: str, new: str) -> None:
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def add_domain(self, d: Path) -> None:
        path = d / "02-domains.md"
        text = path.read_text(encoding="utf-8").rstrip("\n") + "\n" + NEW_DOMAIN_ROW + "\n"
        path.write_text(text, encoding="utf-8")

    # -- đo và đề xuất
    def test_compact_example_measures_compact(self) -> None:
        prof, m, rec, _, verdict = scale.compare(COMPACT)
        self.assertEqual((prof.tier, prof.sensitive), ("Gọn", False))
        self.assertEqual((m.actors, m.externals, m.entities, m.domains, m.containers), (1, 0, 2, 1, 1))
        self.assertEqual((rec, verdict), ("Gọn", "khớp"))

    def test_banking_example_is_standard(self) -> None:
        prof, _, rec, _, verdict = scale.compare(BANKING)
        self.assertEqual((prof.tier, prof.sensitive, rec, verdict), ("Chuẩn", True, "Chuẩn", "khớp"))

    def test_expanded_threshold(self) -> None:
        m = scale.Measures(actors=3, externals=2, entities=12, domains=9, containers=4)
        self.assertEqual(scale.recommend(m)[0], "Mở rộng")
        m.domains = 8
        self.assertEqual(scale.recommend(m)[0], "Chuẩn")

    # -- nhận diện dự án lớn lên
    def test_second_domain_requires_upgrade(self) -> None:
        d = self.copy(COMPACT)
        self.add_domain(d)
        prof, _, rec, why, verdict = scale.compare(d)
        self.assertEqual((rec, verdict), ("Chuẩn", "nâng"))
        self.assertTrue(any("vùng nghiệp vụ" in w for w in why))
        rows, code = check_all.run(d)
        self.assertEqual(code, 1)
        # hết hạng Gọn thì bản đồ vùng phải vẽ: đó là danh sách bổ sung
        rep2 = next(r[3] for r in rows if r[0] == "2")
        fails = [i.msg for items in rep2.issues.values() for i in items if i.level == "FAIL"]
        self.assertTrue(any("Sơ đồ 1A" in m for m in fails), fails)
        self.assertTrue(any("Hồ sơ quy mô: dự án đã vượt hạng Gọn" in m for m in fails), fails)

    def test_upgrade_recorded_clears_tier_failure(self) -> None:
        d = self.copy(COMPACT)
        self.add_domain(d)
        self.edit(d / "README.md", "| Hạng | Gọn | Mọi số đo trong ngưỡng Gọn |", "| Hạng | Chuẩn | 2 vùng nghiệp vụ |")
        _, _, _, _, verdict = scale.compare(d)
        self.assertEqual(verdict, "khớp")
        rep2, _ = s2.run(d, gate=True)
        self.assertFalse([i for items in rep2.issues.values() for i in items if i.msg.startswith("Hồ sơ quy mô:")])

    def test_user_may_keep_tier(self) -> None:
        d = self.copy(COMPACT)
        self.add_domain(d)
        self.edit(d / "README.md", "| Hạng | Gọn |", "| Hạng | Gọn (giữ theo người dùng: vùng hội viên rất nhỏ) |")
        self.assertEqual(scale.compare(d)[4], "khớp")

    def test_downgrade_is_only_info(self) -> None:
        d = self.copy(BANKING)
        self.edit(d / "README.md", "| Hạng | Chuẩn |", "| Hạng | Mở rộng |")
        self.assertEqual(scale.compare(d)[4], "hạ")
        findings = scale.findings(d, gate=True)
        self.assertEqual([f[0] for f in findings], ["INFO"])

    # -- chốt ở cổng Bước 1
    def test_step1_gate_requires_profile(self) -> None:
        d = self.copy(COMPACT)
        text = (d / "README.md").read_text(encoding="utf-8")
        start, end = text.index("## Hồ sơ quy mô"), text.index("## Tiến độ Bước 2")
        (d / "README.md").write_text(text[:start] + text[end:], encoding="utf-8")
        rep, _ = s1.run(d, gate=True)
        self.assertTrue(any("chưa có mục 'Hồ sơ quy mô'" in i.msg for i in rep.issues[9]))
        rep, _ = s1.run(d, gate=False)
        self.assertFalse([i for i in rep.issues[9] if "Hồ sơ quy mô" in i.msg and i.level == "FAIL"])

    def test_compact_map_not_applicable_needs_compact_tier(self) -> None:
        d = self.copy(COMPACT)
        self.edit(d / "README.md", "| Hạng | Gọn |", "| Hạng | Chuẩn |")
        rep, _ = s2.run(d, gate=True)
        fails = [i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"]
        self.assertTrue(any("không tìm thấy Sơ đồ 1A" in m for m in fails), fails)
        self.assertTrue(any("bản đồ vùng chỉ được 'Không áp dụng' ở hạng Gọn" in m for m in fails), fails)


if __name__ == "__main__":
    unittest.main()
