"""Test cho scripts/check_step3.py.

Mỗi ca sai lấy bộ ví dụ ngân hàng (đạt hết Bước 3) rồi làm hỏng đúng một chỗ, và kiểm script báo
đúng tiêu chí đó. Chạy: python -m unittest discover -s tests
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_step1 as s1  # noqa: E402
import check_step2 as s2  # noqa: E402
import check_step3 as chk  # noqa: E402

EXAMPLE = ROOT / "assets" / "examples" / "banking"
ARCH = "03-architecture.md"
ADR = "adr.md"
README = "README.md"


class CheckStep3Test(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.dir = self.tmp / "design"
        shutil.copytree(EXAMPLE, self.dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def edit(self, name: str, old: str, new: str, count: int = 1) -> None:
        path = self.dir / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, f"fixture text not found in {name}: {old!r}")
        path.write_text(text.replace(old, new, count), encoding="utf-8")

    def msgs(self, crit: int, level: str, **kw) -> list[str]:
        rep, _ = chk.run(self.dir, **kw)
        return [i.msg for i in rep.issues[crit] if i.level == level]

    def assertFails(self, crit: int, fragment: str, **kw) -> None:
        got = self.msgs(crit, "FAIL", **kw)
        self.assertTrue(any(fragment in m for m in got), f"criterion {crit}: no FAIL with {fragment!r}; got {got}")

    def assertWarns(self, crit: int, fragment: str, **kw) -> None:
        got = self.msgs(crit, "WARN", **kw)
        self.assertTrue(any(fragment in m for m in got), f"criterion {crit}: no WARN with {fragment!r}; got {got}")

    def assertClean(self, crit: int, fragment: str, **kw) -> None:
        rep, _ = chk.run(self.dir, **kw)
        hits = [i.msg for i in rep.issues[crit] if fragment in i.msg and i.level in ("FAIL", "WARN")]
        self.assertFalse(hits, f"criterion {crit}: unexpected {hits}")

    def set_sub(self, sub: str, status: str) -> None:
        text = (self.dir / README).read_text(encoding="utf-8")
        lines = []
        for line in text.splitlines():
            if line.startswith(f"| {sub} |"):
                cells = line.split("|")
                cells[3] = f" {status} "
                line = "|".join(cells)
            lines.append(line)
        (self.dir / README).write_text("\n".join(lines) + "\n", encoding="utf-8")

    # -- the reference example passes cleanly
    def test_example_passes(self) -> None:
        for gate in (False, True):
            rep, code = chk.run(self.dir, gate=gate)
            self.assertEqual((code, rep.count("FAIL"), rep.count("WARN")), (0, 0, 0), gate)

    def test_earlier_checkers_still_pass(self) -> None:
        for mod in (s1, s2):
            rep, code = mod.run(self.dir, gate=True)
            self.assertEqual((code, rep.count("FAIL"), rep.count("WARN")), (0, 0, 0), mod.__name__)

    def test_missing_adr_exit_2(self) -> None:
        (self.dir / ADR).unlink()
        _, code = chk.run(self.dir)
        self.assertEqual(code, 2)

    # -- criterion 1: điểm chọn bắt buộc ở 3.1
    def test_32_started_before_31_chosen(self) -> None:
        self.set_sub("3.1", "Chờ người dùng chọn")
        self.assertFails(1, "điểm chọn bắt buộc")

    def test_31_chosen_without_adr(self) -> None:
        self.edit(ADR, "| `ADR-01` | 3.1 |", "| `ADR-01` | 3.2 |")
        self.assertFails(1, "chưa có ADR bước 3.1")

    # -- criterion 2: C4Container
    def test_person_missing_on_container_diagram(self) -> None:
        self.edit(ARCH, '    Person(opsStaff, "Nhân viên Đối soát", "Theo dõi giao dịch treo và xử lý sai lệch cuối kỳ")\n', "")
        self.edit(ARCH, '    Rel(opsStaff, opsWeb, "Xử lý sai lệch", "HTTPS")\n', "")
        self.assertFails(2, "Nhân viên Đối soát")

    def test_rel_without_protocol(self) -> None:
        self.edit(ARCH, 'Rel(api, db, "Đọc ghi theo schema", "SQL/TCP")', 'Rel(api, db, "Đọc ghi theo schema")')
        self.assertFails(2, "thiếu giao thức")

    def test_self_loop(self) -> None:
        self.edit(ARCH, '    Rel(api, db,', '    Rel(api, api, "Gọi module", "In-Process")\n    Rel(api, db,')
        self.assertFails(2, "tự vòng")

    def test_system_element_inside(self) -> None:
        self.edit(ARCH, '        ContainerDb(db,', '        System(core, "Lõi", "Hộp đen")\n        ContainerDb(db,')
        self.assertFails(2, "System_Boundary, bên trong chỉ có container")

    def test_container_outside_boundary(self) -> None:
        self.edit(ARCH, '        ContainerDb(db, "CSDL chính", "PostgreSQL", "Schema: payment, ledger, profile, recon")\n    }',
                  '    }\n    ContainerDb(db, "CSDL chính", "PostgreSQL", "Schema: payment, ledger, profile, recon")')
        self.assertFails(2, "nằm ngoài System_Boundary")

    def test_malformed_c4_line(self) -> None:
        self.edit(ARCH, 'Rel(api, db, "Đọc ghi theo schema", "SQL/TCP")', 'Rel(api, db, "Đọc ghi theo schema, "SQL/TCP")')
        self.assertFails(2, "sai cú pháp")

    # -- criterion 3: cư trú
    def test_domain_missing_from_residency(self) -> None:
        text = (self.dir / ARCH).read_text(encoding="utf-8")
        line = next(ln for ln in text.splitlines() if ln.startswith("| `PROFILE` |"))
        self.edit(ARCH, line + "\n", "")
        self.assertFails(3, "thiếu dòng của vùng PROFILE")

    def test_residency_container_name_unknown(self) -> None:
        self.edit(ARCH, "| Online Core API (module `PROFILE`) |", "| API chính (module `PROFILE`) |")
        self.assertFails(3, "đúng tên container")

    def test_domain_not_hosted_by_any_container(self) -> None:
        self.edit(ARCH, '"Module: PAYMENT, LEDGER, PROFILE, RECON"', '"Module: PAYMENT, LEDGER, RECON"')
        self.assertFails(3, "vùng PROFILE chưa nằm trong 'Module: …'")

    def test_unknown_module_code(self) -> None:
        self.edit(ARCH, '"Module: PAYMENT, LEDGER, PROFILE, RECON"', '"Module: PAYMENT, LEDGER, PROFILE, RECON, BILLING"')
        self.assertFails(3, "BILLING")

    # -- criterion 4: luật biên dữ liệu
    def test_boundary_rule_missing(self) -> None:
        self.edit(ARCH, "Luật biên dữ liệu: khối _REF", "Ghi chú: khối _REF")
        self.assertFails(4, "Luật biên dữ liệu")

    # -- criterion 5: ma trận giao tiếp
    def test_1b_channel_missing(self) -> None:
        text = (self.dir / ARCH).read_text(encoding="utf-8")
        line = next(ln for ln in text.splitlines() if ln.startswith("| `RECON → LEDGER`"))
        self.edit(ARCH, line + "\n", "")
        self.assertFails(5, "`RECON → LEDGER`")

    def test_external_system_missing(self) -> None:
        text = (self.dir / ARCH).read_text(encoding="utf-8")
        line = next(ln for ln in text.splitlines() if ln.startswith("| `PAYMENT → Cổng Thông báo"))
        self.edit(ARCH, line + "\n", "")
        self.assertFails(5, "Cổng Thông báo (SMS/Push)")

    def test_in_process_across_containers(self) -> None:
        self.edit(ARCH, "| Online Core API (module `PROFILE`) |", "| Background Worker (module `PROFILE`) |")
        self.edit(ARCH, '"Module: PAYMENT, LEDGER, PROFILE, RECON"', '"Module: PAYMENT, LEDGER, RECON"')
        self.edit(ARCH, '"Module: RECON, LEDGER; quét HOLD_TTL; chuyển Outbox"', '"Module: RECON, LEDGER, PROFILE; quét HOLD_TTL; chuyển Outbox"')
        self.assertFails(5, "In-Process nhưng hai vùng ở hai container")

    def test_open_step3_question_needs_row(self) -> None:
        self.edit("open-questions.md", "| Bước 3 — Kiến trúc tổng thể | Đã giải quyết — adr.md: ADR-05 |", "| Bước 3 — Kiến trúc tổng thể | Mở |")
        text = (self.dir / ARCH).read_text(encoding="utf-8")
        line = next(ln for ln in text.splitlines() if ln.startswith("| `OQ-04`"))
        self.edit(ARCH, line + "\n", "")
        self.assertFails(5, "OQ-04")

    def test_matrix_strictness_follows_progress(self) -> None:
        text = (self.dir / ARCH).read_text(encoding="utf-8")
        start = text.index("## Ma trận giao tiếp")
        (self.dir / ARCH).write_text(text[:start], encoding="utf-8")
        self.set_sub("3.3", "Đang làm")
        self.set_sub("3.4", "Chưa làm")
        self.assertWarns(5, "chưa có ma trận")
        self.assertFails(5, "chưa có ma trận", gate=True)

    # -- criterion 6: kho phụ trợ
    def test_aux_store_needs_adr(self) -> None:
        self.edit(ARCH, '        ContainerDb(db,', '        ContainerDb(cache, "Bộ đệm", "Redis", "Khóa tạm")\n        ContainerDb(db,')
        self.edit(ARCH, '    Rel(api, db,', '    Rel(api, cache, "Đặt khóa", "RESP/TCP")\n    Rel(api, db,')
        self.assertFails(6, "Redis")
        self.edit(ADR, "| `ADR-05` |", "| `ADR-06` | 3.2 | Khóa tạm | Redis giữ khóa tạm | Khóa trên PostgreSQL | Cần khóa ngắn hạn. | Khóa tự hết hạn |\n| `ADR-05` |")
        self.assertClean(6, "Redis")

    # -- criterion 7: ADR
    def test_adr_duplicate_code(self) -> None:
        self.edit(ADR, "| `ADR-05` |", "| `ADR-04` |")
        self.assertFails(7, "bị trùng")

    def test_adr_rejected_options_required(self) -> None:
        self.edit(ADR, "| Gọi tra cứu trực tuyến từng lệnh |", "|  |")
        self.assertFails(7, "Phương án đã loại")

    def test_adr_missing_for_33(self) -> None:
        for code in ("`ADR-03` | 3.3", "`ADR-04` | 3.3", "`ADR-05` | 3.3"):
            self.edit(ADR, code, code.replace("3.3", "3.2"))
        self.assertFails(7, "bước 3.3")

    # -- criterion 8: erDiagram Chặng 2, bàn giao
    def test_seed_drawn_into_er(self) -> None:
        self.edit("domains/LEDGER.md", "    BALANCE_HOLD |o--o| LEDGER_ENTRY",
                  "    ACCOUNT ||--o{ OUTBOX_EVENT : \"phát\"\n    BALANCE_HOLD |o--o| LEDGER_ENTRY")
        self.assertFails(8, "mầm Nhóm 3 OUTBOX_EVENT")

    def test_step2_docs_must_still_pass(self) -> None:
        self.edit("02-domains.md", 'subgraph RECON["Vùng Đối soát (Supporting)"]', 'subgraph AUDIT["Vùng Đối soát (Supporting)"]')
        self.assertFails(8, "không còn đạt")

    def test_step3_question_open_at_gate(self) -> None:
        self.edit("open-questions.md", "| Bước 3 — Kiến trúc tổng thể | Đã giải quyết — adr.md: ADR-05 |", "| Bước 3 — Kiến trúc tổng thể | Mở |")
        self.assertClean(8, "còn 'Mở'")
        self.assertFails(8, "còn 'Mở'", gate=True)

    # -- criterion 9: khác
    def test_placeholder_left(self) -> None:
        self.edit(ADR, "| `ADR-05` |", "| `ADR-06` | 3.3 | {{Điểm rẽ}} | a | b | c | d |\n| `ADR-05` |")
        self.assertFails(9, "chỗ trống")

    def test_step2_must_be_approved(self) -> None:
        self.edit(README, "| Phân tích & phân rã vùng nghiệp vụ + hành vi | Đã duyệt (2026-12-18) |",
                  "| Phân tích & phân rã vùng nghiệp vụ + hành vi | Đang làm |")
        self.assertFails(9, "Bước 2")

    def test_deployment_diagram_forbidden(self) -> None:
        self.edit(ARCH, "## Cư trú", "```mermaid\nC4Deployment\n    title Hạ tầng\n```\n\n## Cư trú")
        self.assertFails(9, "C4Deployment")

    def test_nfr_section_warned(self) -> None:
        self.edit(ARCH, "## Cư trú", "## Yêu cầu phi chức năng\n\nHệ thống phải nhanh.\n\n## Cư trú")
        self.assertWarns(9, "phi chức năng")

    def test_waiting_line_in_step3_section(self) -> None:
        text = (self.dir / README).read_text(encoding="utf-8")
        start = text.index("## Tiến độ Bước 3")
        head, tail = text[:start], text[start:]
        (self.dir / README).write_text(head + tail.replace("Đang chờ người dùng: —\n", "", 1), encoding="utf-8")
        self.assertWarns(9, "Đang chờ người dùng")

    def test_claude_proposal_is_info(self) -> None:
        self.edit(ADR, "| Gọi tra cứu trực tuyến từng lệnh |", "| (Claude đề xuất) Gọi tra cứu trực tuyến từng lệnh |")
        rep, code = chk.run(self.dir)
        self.assertEqual((code, rep.count("WARN"), rep.count("INFO")), (0, 0, 1))


if __name__ == "__main__":
    unittest.main()
