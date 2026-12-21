"""Test cho scripts/scale.py: hồ sơ quy mô, số đo, đề xuất hạng, nhận diện đổi hạng (foundations.md mục 8).

Chạy: python -m unittest discover -s tests
"""
from __future__ import annotations

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_all  # noqa: E402
import check_step1 as s1  # noqa: E402
import check_step2 as s2  # noqa: E402
import check_step3 as s3  # noqa: E402
import check_step4 as s4  # noqa: E402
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

    def test_reopened_map_does_not_warn_about_done_domains(self) -> None:
        d = self.copy(BANKING)
        self.edit(d / "README.md", "Bản đồ vùng (Mục 1): Đã duyệt (2026-12-18)", "Bản đồ vùng (Mục 1): Đang làm")
        rep, _ = s2.run(d)
        self.assertFalse([i for i in rep.issues[9] if "bản đồ vùng chưa được duyệt" in i.msg])

    def test_step1_shows_measure_before_profile(self) -> None:
        d = self.copy(COMPACT)
        text = (d / "README.md").read_text(encoding="utf-8")
        start, end = text.index("## Hồ sơ quy mô"), text.index("## Tiến độ Bước 2")
        (d / "README.md").write_text(text[:start] + text[end:], encoding="utf-8")
        rep, _ = s1.run(d, gate=False)
        infos = [i.msg for i in rep.issues[9] if i.level == "INFO"]
        self.assertTrue(any("chưa ghi" in m and "hợp hạng Gọn" in m for m in infos), infos)

    def test_pending_profile_after_step1_approved_warns(self) -> None:
        d = self.copy(COMPACT)
        self.edit(d / "README.md", "| Mọi số đo trong ngưỡng Gọn |", "| Đề xuất — chờ chốt ở cổng Bước 1 |")
        rep, _ = s1.run(d, gate=False)
        self.assertTrue(any("còn ghi 'chờ chốt'" in i.msg for i in rep.issues[9] if i.level == "WARN"))
        self.edit(d / "README.md", "| 1 | Bối cảnh hệ thống & Thực thể hạt nhân | Đã duyệt (2026-12-20) |",
                  "| 1 | Bối cảnh hệ thống & Thực thể hạt nhân | Chờ duyệt |")
        rep, _ = s1.run(d, gate=True)
        self.assertFalse([i for i in rep.issues[9] if "chờ chốt" in i.msg])

    def test_map_not_applicable_needs_single_domain(self) -> None:
        d = self.copy(COMPACT)
        self.edit(d / "README.md", "| Hạng | Gọn |", "| Hạng | Chuẩn |")
        rep, _ = s2.run(d, gate=True)
        fails = [i.msg for items in rep.issues.values() for i in items if i.level == "FAIL" and "Hồ sơ quy mô" not in i.msg]
        self.assertEqual(fails, [])  # một vùng: hạng nào cũng không vẽ bản đồ vùng
        self.add_domain(d)
        rep, _ = s2.run(d, gate=True)
        fails = [i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"]
        self.assertTrue(any("không tìm thấy Sơ đồ 1A" in m for m in fails), fails)
        self.assertTrue(any("chỉ được 'Không áp dụng' khi chỉ có một vùng" in m for m in fails), fails)


GROUPS = {"LEDGER": "MONEY", "PAYMENT": "MONEY", "PROFILE": "OPS", "RECON": "OPS"}
GROUPED_MAP = """## Sơ đồ nhóm vùng

```mermaid
flowchart LR
    MONEY["Nhóm Tiền"]
    OPS["Nhóm Vận hành"]
    MONEY -- "Tra khách, hạn mức" --> OPS
    OPS -- "Lấy lệnh, bút toán, gửi kết luận" --> MONEY
```

## 1A. Ranh giới vùng & chủ quyền thực thể — nhóm `MONEY`

```mermaid
flowchart TB
    subgraph LEDGER["Vùng Tài khoản & Sổ cái (Core)"]
        ACCOUNT[("ACCOUNT")]
        LEDGER_ENTRY[("LEDGER_ENTRY")]
    end
    subgraph PAYMENT["Vùng Điều phối Chuyển tiền (Core)"]
        TRANSFER_ORDER[("TRANSFER_ORDER")]
    end
```

## 1A. Ranh giới vùng & chủ quyền thực thể — nhóm `OPS`

```mermaid
flowchart TB
    subgraph PROFILE["Vùng Hồ sơ Khách hàng & Danh bạ (Supporting)"]
        CUSTOMER[("CUSTOMER")]
        BENEFICIARY[("BENEFICIARY")]
    end
    subgraph RECON["Vùng Đối soát (Supporting)"]
        RECON_BATCH[("RECON_BATCH")]
    end
```

## 1B. Trao đổi thông tin giữa các vùng — nhóm `MONEY`

```mermaid
flowchart LR
    PAYMENT["Vùng Điều phối Chuyển tiền"]
    LEDGER["Vùng Tài khoản & Sổ cái"]
    PROFILE["Vùng Hồ sơ Khách hàng & Danh bạ"]
    RECON["Vùng Đối soát"]
    PAYMENT -- "Tra trạng thái khách, hạn mức ngày, người thụ hưởng" --> PROFILE
    PAYMENT -- "Phong tỏa, quyết toán, giải tỏa tiền" --> LEDGER
    RECON -- "Lấy lệnh trong kỳ, gửi kết luận lệnh treo" --> PAYMENT
    RECON -- "Lấy bút toán và khoản giữ trong kỳ" --> LEDGER
```

## 1B. Trao đổi thông tin giữa các vùng — nhóm `OPS`

```mermaid
flowchart LR
    PROFILE["Vùng Hồ sơ Khách hàng & Danh bạ"]
    RECON["Vùng Đối soát"]
    PAYMENT["Vùng Điều phối Chuyển tiền"]
    LEDGER["Vùng Tài khoản & Sổ cái"]
    PAYMENT -- "Tra trạng thái khách, hạn mức ngày, người thụ hưởng" --> PROFILE
    RECON -- "Lấy lệnh trong kỳ, gửi kết luận lệnh treo" --> PAYMENT
    RECON -- "Lấy bút toán và khoản giữ trong kỳ" --> LEDGER
```

"""


def group_banking_map(d: Path) -> None:
    """Chia bản đồ vùng của ví dụ ngân hàng theo hai nhóm, như dự án hạng Mở rộng."""
    path = d / "02-domains.md"
    text = path.read_text(encoding="utf-8")
    start, end = text.index("## 1A."), text.index("## Hồ sơ Vùng")
    text = text[:start] + GROUPED_MAP + text[end:]
    lines = []
    for line in text.splitlines():
        m = re.match(r"\|\s*`([A-Z_]+)`\s*\|", line)
        if line.startswith("| Mã vùng |"):
            line += " Nhóm |"
        elif line.startswith("| :--- | :--- | :--- | :--- | :--- |") and not lines[-1].endswith("Phạm vi loại trừ (không thuộc vùng này) |"):
            pass
        elif m and m.group(1) in GROUPS:
            line += f" `{GROUPS[m.group(1)]}` |"
        if line == "| :--- | :--- | :--- | :--- | :--- |" and lines and lines[-1].endswith("Nhóm |"):
            line += " :--- |"
        lines.append(line)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class ExpandedTest(unittest.TestCase):
    """Hạng Mở rộng: bản đồ vùng theo nhóm (Bước 2)."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.d = self.tmp / "banking"
        shutil.copytree(BANKING, self.d)
        group_banking_map(self.d)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def step2(self, grouped: bool = True) -> list[str]:
        with mock.patch.object(scale, "expanded_splits", return_value=(grouped, False)):
            rep, _ = s2.run(self.d, gate=True)
        return [f"{i.level} {i.msg}" for items in rep.issues.values() for i in items if i.level in ("FAIL", "WARN")]

    def test_grouped_map_passes(self) -> None:
        self.assertEqual(self.step2(), [])

    def test_grouped_map_below_threshold_warns(self) -> None:
        found = self.step2(grouped=False)
        self.assertTrue(all(f.startswith("WARN") for f in found), found)
        self.assertTrue(any("chia theo nhóm dành cho hạng Mở rộng" in f for f in found), found)

    def test_missing_group_overview_fails(self) -> None:
        path = self.d / "02-domains.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("## Sơ đồ nhóm vùng", "## Sơ đồ khác"), encoding="utf-8")
        self.assertTrue(any("chưa có Sơ đồ nhóm vùng" in f for f in self.step2()))

    def test_overview_missing_cross_group_arrow_fails(self) -> None:
        path = self.d / "02-domains.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace('    OPS -- "Lấy lệnh, bút toán, gửi kết luận" --> MONEY\n', ""), encoding="utf-8")
        found = self.step2()
        self.assertTrue(any("thiếu mũi tên OPS → MONEY" in f and f.startswith("FAIL") for f in found), found)

    def test_lane_in_wrong_group_fails(self) -> None:
        path = self.d / "02-domains.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("— nhóm `OPS`\n\n```mermaid\nflowchart TB", "— nhóm `MONEY`\n\n```mermaid\nflowchart TB", 1),
                        encoding="utf-8")
        found = self.step2()
        self.assertTrue(any("vùng PROFILE thuộc nhóm OPS" in f for f in found), found)
        self.assertTrue(any("nhóm OPS chưa có Sơ đồ 1A" in f for f in found), found)

    def test_expanded_requires_group_column(self) -> None:
        path = self.d / "02-domains.md"
        text = path.read_text(encoding="utf-8").replace(" Nhóm |", " |", 1)
        path.write_text(text, encoding="utf-8")
        found = self.step2()
        self.assertTrue(any("cần cột 'Nhóm'" in f for f in found), found)


SUBSYSTEMS = """## Sơ đồ khối thực thi — hệ thống con Kênh khách hàng

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Container
    title Hệ thống con Kênh khách hàng

    Person(customer, "Khách hàng", "Chủ tài khoản khởi tạo giao dịch và tra cứu biến động số dư")

    System_Boundary(b0, "Hệ thống con Kênh khách hàng") {
        ContainerDb(db, "CSDL chính", "PostgreSQL", "Schema: payment, ledger, profile, recon")
        Container(custApp, "Ứng dụng khách hàng", "TypeScript, Web/Mobile", "Tạo lệnh chuyển tiền, xem số dư")
        Container(api, "Online Core API", "Kotlin, Spring Boot", "Module: PAYMENT, LEDGER, PROFILE, RECON")
    }

    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(interbank, "Mạng Liên ngân hàng", "Định tuyến và quyết toán giao dịch ra ngân hàng ngoài")
        System_Ext(notifySvc, "Cổng Thông báo (SMS/Push)", "Phát mã xác thực và thông báo biến động số dư")
    }

    Rel(customer, custApp, "Tạo lệnh, xem số dư", "HTTPS")
    Rel(custApp, api, "Gọi nghiệp vụ", "JSON/HTTPS")
    Rel(api, db, "Đọc ghi theo schema", "SQL/TCP")
    Rel(api, interbank, "Gửi lệnh chuyển", "HTTPS/mTLS")
    Rel(api, notifySvc, "Gửi OTP, báo biến động", "HTTPS")
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

## Sơ đồ khối thực thi — hệ thống con Vận hành nền

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Container
    title Hệ thống con Vận hành nền

    Person(opsStaff, "Nhân viên Đối soát", "Theo dõi giao dịch treo và xử lý sai lệch cuối kỳ")

    System_Boundary(b1, "Hệ thống con Vận hành nền") {
        ContainerDb(db, "CSDL chính", "PostgreSQL", "Schema: payment, ledger, profile, recon")
        Container(opsWeb, "Bàn làm việc đối soát", "TypeScript, Web", "Xử lý hồ sơ sai lệch")
        Container(worker, "Background Worker", "Kotlin, Spring Boot", "Module: RECON, LEDGER; quét HOLD_TTL; chuyển Outbox")
    }

    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(interbank, "Mạng Liên ngân hàng", "Định tuyến và quyết toán giao dịch ra ngân hàng ngoài")
    }

    System_Boundary(b0, "Hệ thống con Kênh khách hàng") {
        Container(api, "Online Core API", "Kotlin, Spring Boot", "Module: PAYMENT, LEDGER, PROFILE, RECON")
    }

    Rel(opsStaff, opsWeb, "Xử lý sai lệch", "HTTPS")
    Rel(opsWeb, api, "Tra cứu, ghi kết luận", "JSON/HTTPS")
    Rel(worker, db, "Quét Outbox, HOLD_TTL, lô đối soát", "SQL/TCP")
    Rel(worker, interbank, "Lấy báo cáo quyết toán", "SFTP")
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

"""


def split_banking_architecture(d: Path) -> None:
    """Chia sơ đồ khối và ma trận Giao tiếp của ví dụ ngân hàng theo hai hệ thống con."""
    path = d / "03-architecture.md"
    text = path.read_text(encoding="utf-8")
    start, end = text.index("## Sơ đồ khối thực thi"), text.index("## Cư trú")
    text = text[:start] + SUBSYSTEMS + text[end:]
    lines = text.splitlines()
    head = next(i for i, ln in enumerate(lines) if ln.startswith("| Kênh / Bài toán"))
    cut = head + 2 + 3  # ba kênh đầu ở bảng thứ nhất, phần còn lại ở bảng thứ hai
    lines[cut:cut] = ["", "### Hệ thống con Vận hành nền", "", lines[head], lines[head + 1]]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class SubsystemTest(unittest.TestCase):
    """Hạng Mở rộng: sơ đồ khối và ma trận theo hệ thống con (Bước 3)."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.d = self.tmp / "banking"
        shutil.copytree(BANKING, self.d)
        split_banking_architecture(self.d)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def step3(self, split: bool = True) -> list[str]:
        with mock.patch.object(scale, "expanded_splits", return_value=(False, split)):
            rep, _ = s3.run(self.d, gate=True)
        return [f"{i.level} {i.msg}" for items in rep.issues.values() for i in items if i.level in ("FAIL", "WARN")]

    def test_split_architecture_passes(self) -> None:
        self.assertEqual(self.step3(), [])

    def test_split_below_threshold_warns(self) -> None:
        found = self.step3(split=False)
        self.assertEqual(len(found), 1, found)
        self.assertIn("chỉ chia khi hạng Mở rộng", found[0])

    def test_redrawn_element_must_match(self) -> None:
        path = self.d / "03-architecture.md"
        text = path.read_text(encoding="utf-8")
        old = 'Container(api, "Online Core API", "Kotlin, Spring Boot", "Module: PAYMENT, LEDGER, PROFILE, RECON")\n    }\n\n    Rel(opsStaff'
        self.assertIn(old, text)
        path.write_text(text.replace(old, old.replace('"Kotlin, Spring Boot"', '"Go"')), encoding="utf-8")
        self.assertTrue(any("khác khai báo ở dòng" in f for f in self.step3()))

    def test_split_matrix_still_covers_channels(self) -> None:
        path = self.d / "03-architecture.md"
        text = path.read_text(encoding="utf-8")
        row = next(ln for ln in text.splitlines() if ln.startswith("| `RECON → LEDGER`"))
        path.write_text(text.replace(row + "\n", ""), encoding="utf-8")
        self.assertTrue(any("kênh 1B `RECON → LEDGER`" in f for f in self.step3()))


DATA_PARTS = [("00-chung.md", 1), ("10-payment.md", 16), ("20-ledger.md", 84), ("30-profile.md", 133),
              ("40-recon.md", 160), ("90-bat-bien-chi-muc.md", 212)]
CONTRACT_PARTS = [("00-chi-muc.md", 1), ("10-bien-1.md", 31), ("20-bien-2-3.md", 129)]


def split_file(d: Path, name: str, parts: list[tuple[str, int]]) -> None:
    """Chia một file Bước 4 thành thư mục cùng tên, mỗi phần bắt đầu ở dòng đã cho."""
    lines = (d / name).read_text(encoding="utf-8").splitlines(keepends=True)
    folder = d / name[:-3]
    folder.mkdir()
    bounds = [start for _, start in parts] + [len(lines) + 1]
    for (fname, start), end in zip(parts, bounds[1:]):
        (folder / fname).write_text("".join(lines[start - 1:end - 1]), encoding="utf-8")
    (d / name).unlink()


class SplitFilesTest(unittest.TestCase):
    """Hạng Mở rộng: file Bước 4 chia theo thư mục."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.d = self.tmp / "banking"
        shutil.copytree(BANKING, self.d)
        split_file(self.d, "04-data.md", DATA_PARTS)
        split_file(self.d, "04-contracts.md", CONTRACT_PARTS)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def found(self) -> list[s1.Issue]:
        rep, code = s4.run(self.d, gate=True)
        self.assertNotEqual(code, 2, rep.missing)
        return [i for items in rep.issues.values() for i in items if i.level in ("FAIL", "WARN")]

    def test_split_folders_pass(self) -> None:
        self.assertEqual([f"{i.where} {i.msg}" for i in self.found()], [])
        rows, code = check_all.run(self.d)
        self.assertEqual(code, 0)

    def test_issue_points_into_part_file(self) -> None:
        path = self.d / "04-data" / "90-bat-bien-chi-muc.md"
        lines = path.read_text(encoding="utf-8").splitlines()
        no = next(i for i, ln in enumerate(lines, 1) if ln.startswith("| `INV-"))
        lines[no - 1] = lines[no - 1].replace("`INV-", "`INV-ZZZ-", 1)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        wheres = [i.where for i in self.found() if "không phải mã bất biến" in i.msg]
        self.assertEqual(wheres, [f"04-data/90-bat-bien-chi-muc.md:{no}"])

    def test_missing_folder_and_file_reported(self) -> None:
        shutil.rmtree(self.d / "04-contracts")
        rep, code = s4.run(self.d, gate=True)
        self.assertEqual((code, rep.missing), (2, ["04-contracts.md"]))


if __name__ == "__main__":
    unittest.main()
