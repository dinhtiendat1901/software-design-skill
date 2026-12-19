"""Test cho scripts/check_step1.py.

Mỗi ca sai lấy bộ ví dụ ngân hàng (đạt hết) rồi làm hỏng đúng một chỗ, và kiểm script báo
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

import check_step1 as chk  # noqa: E402

EXAMPLE = ROOT / "assets" / "examples" / "banking"


def re_sub_out(row: str) -> str:
    """Xóa trắng ô thứ 2 (Ngoài phạm vi) của một dòng bảng Phạm vi."""
    cells = row.split("|")
    cells[2] = "  "
    return "|".join(cells)


class CheckStep1Test(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.dir = self.tmp / "design"
        shutil.copytree(EXAMPLE, self.dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    # -- helpers
    def edit(self, name: str, old: str, new: str) -> None:
        path = self.dir / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, f"fixture text not found in {name}: {old!r}")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def run_check(self) -> chk.Report:
        rep, _ = chk.run(self.dir)
        return rep

    def assertFails(self, crit: int, fragment: str) -> None:
        rep = self.run_check()
        msgs = [i.msg for i in rep.issues[crit] if i.level == "FAIL"]
        self.assertTrue(any(fragment in m for m in msgs),
                        f"criterion {crit}: no FAIL containing {fragment!r}; got {msgs}")

    def assertWarns(self, crit: int, fragment: str) -> None:
        rep = self.run_check()
        msgs = [i.msg for i in rep.issues[crit] if i.level == "WARN"]
        self.assertTrue(any(fragment in m for m in msgs),
                        f"criterion {crit}: no WARN containing {fragment!r}; got {msgs}")

    # -- the reference example passes cleanly
    def test_example_passes(self) -> None:
        rep, code = chk.run(self.dir)
        self.assertEqual(code, 0)
        self.assertEqual(rep.count("FAIL"), 0)
        self.assertEqual(rep.count("WARN"), 0)

    def test_four_per_row_needs_init_line(self) -> None:
        self.edit("01-context.md", '%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%\n', "")
        self.edit("01-context.md", '$c4ShapeInRow="3"', '$c4ShapeInRow="4"')
        self.assertWarns(1, "4 khối một hàng mà thiếu dòng đầu")

    def test_missing_file_exit_2(self) -> None:
        (self.dir / "glossary.md").unlink()
        _, code = chk.run(self.dir)
        self.assertEqual(code, 2)

    # -- criterion 1
    def test_container_inside_context(self) -> None:
        self.edit("01-context.md", '    }\n\n    Boundary(bx',
                  '        Container(api, "Backend API", "Spring")\n    }\n\n    Boundary(bx')
        self.assertFails(1, "chi tiết bên trong hộp đen")

    def test_two_internal_systems(self) -> None:
        self.edit("01-context.md", '    }\n\n    Boundary(bx',
                  '        System(sys2, "Hệ thống phụ", "Phụ")\n    }\n\n    Boundary(bx')
        self.assertFails(1, "cần đúng 1 hệ thống trung tâm")

    def test_system_outside_boundary(self) -> None:
        self.edit("01-context.md", 'System_Boundary(b0, "Ranh giới hệ thống (In-scope)") {', "")
        self.edit("01-context.md", "    }\n\n    Boundary(bx", "\n    Boundary(bx")
        self.assertFails(1, "không nằm trong System_Boundary")

    def test_c4_line_missing_paren(self) -> None:
        # Mermaid nuốt im lặng dòng này; script phải báo.
        self.edit("01-context.md", 'Person(opsStaff, "Nhân viên Đối soát", "Theo dõi giao dịch treo và xử lý sai lệch cuối kỳ")',
                  'Person(opsStaff, "Nhân viên Đối soát", "Theo dõi giao dịch treo và xử lý sai lệch cuối kỳ"')
        self.assertFails(1, "sai cú pháp")

    def test_c4_line_unbalanced_quote(self) -> None:
        self.edit("01-context.md", 'Person(customer, "Khách hàng",', 'Person(customer, "Khách hàng,')
        self.assertFails(1, "sai cú pháp")

    def test_external_grouped_outside_system_boundary_ok(self) -> None:
        # Gom System_Ext vào Boundary riêng (bố cục khuyến nghị) không bị coi là lỗi.
        rep = self.run_check()
        self.assertEqual([i for i in rep.issues[1] if i.level == "FAIL"], [])

    def test_external_inside_system_boundary(self) -> None:
        self.edit("01-context.md", '    }\n\n    Boundary(bx', '        System_Ext(erp, "ERP", "Phần mềm có sẵn")\n    }\n\n    Boundary(bx')
        self.assertFails(1, "nằm trong System_Boundary")

    def test_tech_keyword_warns(self) -> None:
        self.edit("01-context.md", "điều phối lệnh chuyển tiền\")", "điều phối lệnh chuyển tiền qua Kafka\")")
        self.assertWarns(1, "Kafka")

    # -- criterion 2
    def test_generic_rel_label(self) -> None:
        self.edit("01-context.md", '"Tra cứu lô giao dịch và xử lý ngoại lệ đối soát"', '"Sử dụng"')
        self.assertFails(2, "nhãn chung chung")

    def test_protocol_in_rel_label(self) -> None:
        self.edit("01-context.md", '"Yêu cầu gửi OTP và thông báo biến động số dư"',
                  '"POST /api/v2/notify JSON"')
        self.assertFails(2, "chi tiết giao thức")

    def test_rel_technology_argument(self) -> None:
        self.edit("01-context.md", '"Yêu cầu gửi OTP và thông báo biến động số dư")',
                  '"Yêu cầu gửi OTP và thông báo biến động số dư", "HTTPS")')
        self.assertFails(2, "tham số công nghệ")

    def test_rel_unknown_alias(self) -> None:
        self.edit("01-context.md", "Rel(opsStaff, ledgerSys", "Rel(opsTeam, ledgerSys")
        self.assertFails(2, "alias chưa khai báo")

    # -- criterion 3
    def test_unquoted_er_label(self) -> None:
        self.edit("01-context.md", 'CUSTOMER ||--o{ ACCOUNT : "sở hữu"', "CUSTOMER ||--o{ ACCOUNT : owns")
        self.assertFails(3, "nhãn quan hệ phải đặt trong")

    def test_missing_cardinality(self) -> None:
        self.edit("01-context.md", 'CUSTOMER ||--o{ ACCOUNT : "sở hữu"', 'CUSTOMER -- ACCOUNT : "sở hữu"')
        self.assertFails(3, "quan hệ sai cú pháp")

    def test_mixed_naming(self) -> None:
        self.edit("01-context.md", 'BENEFICIARY ||--o{ TRANSFER_ORDER', 'Beneficiary ||--o{ TRANSFER_ORDER')
        self.assertFails(3, "thống nhất UPPER_SNAKE_CASE")

    def test_class_diagram_rejected(self) -> None:
        path = self.dir / "01-context.md"
        path.write_text(path.read_text(encoding="utf-8")
                        + "\n```mermaid\nclassDiagram\n    class CUSTOMER\n```\n", encoding="utf-8")
        self.assertFails(3, "classDiagram")

    # -- criterion 4
    def test_physical_type_and_key(self) -> None:
        self.edit("01-context.md", 'string customer_code "Mã khách hàng nghiệp vụ"',
                  'varchar(64) customer_code PK "Mã khách hàng nghiệp vụ"')
        self.assertFails(4, "không phải kiểu khái niệm")
        self.assertFails(4, "PK/FK/UK")

    def test_technical_column(self) -> None:
        self.edit("01-context.md", 'string currency "Loại tiền tệ"', 'datetime created_at "Ngày tạo"')
        self.assertFails(4, "cột kỹ thuật")

    def test_too_many_attributes(self) -> None:
        self.edit("01-context.md", 'string currency "Loại tiền tệ"',
                  'string currency "Loại tiền tệ"\n        string branch "Chi nhánh"\n'
                  '        date opened_on "Ngày mở"')
        self.assertFails(4, "tối đa 3")

    def test_group3_entity(self) -> None:
        self.edit("01-context.md", "    BENEFICIARY ||--o{ TRANSFER_ORDER : \"nhận tiền qua\"",
                  "    BENEFICIARY ||--o{ TRANSFER_ORDER : \"nhận tiền qua\"\n"
                  "    TRANSFER_ORDER ||--o{ OUTBOX_EVENT : \"phát\"")
        self.assertFails(4, "thực thể kỹ thuật")

    def test_business_names_not_flagged_as_technical(self) -> None:
        # Tên nghiệp vụ trùng từ kỹ thuật không được FAIL (chặn cổng duyệt).
        for name in ["DENTAL_SERVICE", "MEDICAL_HISTORY", "TABLE_RESERVATION", "JOB_POSTING",
                     "AUDIT_REPORT", "DRIVER_LOG", "SERVICE_PACKAGE"]:
            with self.subTest(name=name):
                shutil.rmtree(self.dir)
                shutil.copytree(EXAMPLE, self.dir)
                self.edit("01-context.md", "    BENEFICIARY ||--o{ TRANSFER_ORDER : \"nhận tiền qua\"",
                          "    BENEFICIARY ||--o{ TRANSFER_ORDER : \"nhận tiền qua\"\n"
                          f"    CUSTOMER ||--o{{ {name} : \"có\"")
                rep = self.run_check()
                self.assertEqual([i.msg for i in rep.issues[4] if i.level == "FAIL"], [])
                if name in ("DENTAL_SERVICE", "MEDICAL_HISTORY", "TABLE_RESERVATION", "SERVICE_PACKAGE"):
                    self.assertEqual([i.msg for i in rep.issues[4] if i.level == "WARN"], [])

    def test_code_component_entity_fails(self) -> None:
        self.edit("01-context.md", "    BENEFICIARY ||--o{ TRANSFER_ORDER : \"nhận tiền qua\"",
                  "    BENEFICIARY ||--o{ TRANSFER_ORDER : \"nhận tiền qua\"\n"
                  "    ACCOUNT ||--o{ ACCOUNT_REPOSITORY : \"lưu\"")
        self.assertFails(4, "Nhóm 3")

    def test_scope_none_marker_accepted(self) -> None:
        self.edit("01-context.md", "Định danh và mở hồ sơ khách hàng — làm tay tại quầy giao dịch",
                  "(Không có mục nào — người dùng xác nhận)")
        rep = self.run_check()
        self.assertEqual([i for i in rep.issues[1] if i.level in ("FAIL", "WARN")], [])

    def test_group2_entity_warns(self) -> None:
        self.edit("01-context.md", "    BENEFICIARY ||--o{ TRANSFER_ORDER : \"nhận tiền qua\"",
                  "    BENEFICIARY ||--o{ TRANSFER_ORDER : \"nhận tiền qua\"\n"
                  "    ACCOUNT ||--o{ BALANCE_HOLD : \"phong tỏa\"")
        self.assertWarns(4, "Nhóm 2")

    # -- criterion 5
    def test_entity_missing_from_glossary(self) -> None:
        self.edit("glossary.md", "| `BENEFICIARY` |", "| `PAYEE` |")
        self.assertFails(5, "BENEFICIARY không có trong cột Thuật ngữ chuẩn")

    def test_entity_case_mismatch_hint(self) -> None:
        self.edit("glossary.md", "| `BENEFICIARY` |", "| `Beneficiary` |")
        self.assertFails(5, "gần khớp: Beneficiary")

    # -- criterion 6
    def test_person_label_not_in_glossary(self) -> None:
        self.edit("01-context.md", 'Person(opsStaff, "Nhân viên Đối soát"', 'Person(opsStaff, "Kế toán viên"')
        self.assertFails(6, "\"Kế toán viên\" không có trong cột Tên hiển thị")

    def test_display_name_unicode_normalisation(self) -> None:
        # Cùng chữ nhưng gõ dấu dạng tổ hợp (NFD) vẫn phải khớp.
        import unicodedata
        nfd = unicodedata.normalize("NFD", "Nhân viên Đối soát")
        self.edit("01-context.md", 'Person(opsStaff, "Nhân viên Đối soát"', f'Person(opsStaff, "{nfd}"')
        rep = self.run_check()
        self.assertEqual([i for i in rep.issues[6] if i.level == "FAIL"], [])

    # -- criterion 7
    def test_missing_disambiguation(self) -> None:
        self.edit("glossary.md", "| Khác với hạn mức mỗi lệnh; không gọi là `quota`. |", "|  |")
        self.assertFails(7, "thiếu phần Phân biệt")

    def test_duplicate_term(self) -> None:
        self.edit("glossary.md", "| `DAILY_LIMIT` |", "| `CUTOFF_WINDOW` |")
        self.assertFails(7, "bị trùng")

    # -- criterion 8
    def test_duplicate_oq_id(self) -> None:
        self.edit("open-questions.md", "| `OQ-02` |", "| `OQ-01` |")
        self.assertFails(8, "bị trùng")

    def test_bad_oq_id(self) -> None:
        self.edit("open-questions.md", "| `OQ-02` |", "| Q2 |")
        self.assertFails(8, "không đúng dạng")

    # -- scope table (criterion 1)
    def test_scope_table_missing(self) -> None:
        path = self.dir / "01-context.md"
        text = path.read_text(encoding="utf-8")
        start, end = text.index("### Phạm vi"), text.index("## 2.")
        path.write_text(text[:start] + text[end:], encoding="utf-8")
        self.assertFails(1, "thiếu bảng Phạm vi")

    def test_scope_out_column_empty(self) -> None:
        path = self.dir / "01-context.md"
        lines = path.read_text(encoding="utf-8").splitlines()
        lines = [re_sub_out(l) if l.startswith("| ") and "—" in l else l for l in lines]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFails(1, "cột Ngoài phạm vi")

    def test_scope_out_without_owner_warns(self) -> None:
        self.edit("01-context.md", "Định danh và mở hồ sơ khách hàng — làm tay tại quầy giao dịch",
                  "Định danh và mở hồ sơ khách hàng")
        self.assertWarns(1, "chưa xác định")

    # -- naming: ASCII English only
    def test_vietnamese_entity_name(self) -> None:
        self.edit("01-context.md", 'BENEFICIARY ||--o{ TRANSFER_ORDER', 'NGƯỜI_THỤ_HƯỞNG ||--o{ TRANSFER_ORDER')
        self.assertFails(3, "ngoài ASCII")
        rep = self.run_check()
        # Không được kéo theo lỗi cú pháp giả.
        self.assertFalse(any("cú pháp" in i.msg or "không hợp lệ" in i.msg for i in rep.issues[3]))

    def test_vietnamese_glossary_term(self) -> None:
        self.edit("glossary.md", "| `DAILY_LIMIT` |", "| `HẠN_MỨC_NGÀY` |")
        self.assertFails(7, "ngoài ASCII")

    # -- tags do not break name matching
    def test_assumption_tag_in_person_label(self) -> None:
        self.edit("01-context.md", 'Person(opsStaff, "Nhân viên Đối soát"', 'Person(opsStaff, "Nhân viên Đối soát [Giả định]"')
        rep = self.run_check()
        self.assertEqual([i for i in rep.issues[6] if i.level == "FAIL"], [])
        self.assertWarns(9, "[Giả định]")

    def test_claude_proposal_is_info(self) -> None:
        self.edit("glossary.md", "Tổng số tiền tối đa", "(Claude đề xuất) Tổng số tiền tối đa")
        rep, code = chk.run(self.dir)
        self.assertEqual(code, 0)
        self.assertEqual(rep.count("WARN"), 0)
        self.assertEqual(rep.count("INFO"), 1)

    # -- glossary size: only Domain Concept rows are capped
    def test_domain_concept_cap(self) -> None:
        rows = "".join(f"| `RULE_{i}` | Quy tắc {i} | Domain Concept | Quy tắc số {i}. | Không gọi là luật {i}. |\n"
                       for i in range(7))
        anchor = "không gọi là `quota`. |\n"
        self.edit("glossary.md", anchor, anchor + rows)
        self.assertWarns(7, "Domain Concept")

    def test_many_mandatory_rows_no_warn(self) -> None:
        rep = self.run_check()
        self.assertFalse(any("dòng" in i.msg and i.level == "WARN" for i in rep.issues[7]))

    # -- gate flag
    def test_gate_requires_waiting_status(self) -> None:
        self.edit("README.md", "| Đã duyệt (2026-12-18) |", "| Đang làm |")
        rep, _ = chk.run(self.dir, gate=True)
        self.assertTrue(any("Chờ duyệt" in i.msg for i in rep.issues[9] if i.level == "WARN"))
        rep, _ = chk.run(self.dir, gate=False)
        self.assertFalse(any("Chờ duyệt" in i.msg and "đang xin duyệt" in i.msg for i in rep.issues[9]))

    # -- other
    def test_assumption_warns(self) -> None:
        self.edit("glossary.md", "Tổng số tiền tối đa", "[Giả định] Tổng số tiền tối đa")
        self.assertWarns(9, "[Giả định]")

    def test_placeholder_fails(self) -> None:
        self.edit("01-context.md", "Hệ thống Thanh toán & Sổ cái\", \"Quản lý",
                  "{{Tên hệ thống}}\", \"Quản lý")
        self.assertFails(9, "chỗ trống của file mẫu")


if __name__ == "__main__":
    unittest.main()
