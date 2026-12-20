"""Test cho scripts/check_step2.py.

Mỗi ca sai lấy bộ ví dụ ngân hàng (đạt hết Bước 2) rồi làm hỏng đúng một chỗ, và kiểm script báo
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
import check_step2 as chk  # noqa: E402

EXAMPLE = ROOT / "assets" / "examples" / "banking"
LEDGER = "domains/LEDGER.md"
PAYMENT = "domains/PAYMENT.md"
PROFILE = "domains/PROFILE.md"
RECON = "domains/RECON.md"
MAP = "02-domains.md"


class CheckStep2Test(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.dir = self.tmp / "design"
        shutil.copytree(EXAMPLE, self.dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    # -- helpers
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

    # -- the reference example passes cleanly in every mode
    def test_example_passes(self) -> None:
        for kw in ({}, {"gate": True}, {"map_gate": True}):
            rep, code = chk.run(self.dir, **kw)
            self.assertEqual(code, 0, kw)
            self.assertEqual(rep.count("FAIL"), 0, kw)
            self.assertEqual(rep.count("WARN"), 0, kw)

    def test_progress_note_lines_are_not_content(self) -> None:
        self.edit("README.md", "Đang chờ người dùng: —", "Đang chờ người dùng: xác nhận [Giả định] ưu tiên ít tiến trình")
        self.assertClean(11, "[Giả định]")

    def test_step1_checker_still_passes_after_step2(self) -> None:
        rep, code = s1.run(self.dir, gate=True)
        self.assertEqual((code, rep.count("FAIL"), rep.count("WARN")), (0, 0, 0))

    def test_missing_map_exit_2(self) -> None:
        (self.dir / MAP).unlink()
        _, code = chk.run(self.dir)
        self.assertEqual(code, 2)

    # -- criterion 1: 1A, 1B, Hồ sơ Vùng
    def test_entity_in_two_domains(self) -> None:
        self.edit(MAP, '        TRANSFER_ORDER[("TRANSFER_ORDER")]\n',
                  '        TRANSFER_ORDER[("TRANSFER_ORDER")]\n        ACCOUNT[("ACCOUNT")]\n')
        self.assertFails(1, "đồng sở hữu")

    def test_arrow_on_1a(self) -> None:
        self.edit(MAP, '        RECON_BATCH[("RECON_BATCH")]\n    end\n',
                  '        RECON_BATCH[("RECON_BATCH")]\n    end\n    ACCOUNT --> RECON_BATCH\n')
        self.assertFails(1, "không có mũi tên")

    def test_unknown_domain_frame(self) -> None:
        self.edit(MAP, 'subgraph RECON["Vùng Đối soát (Supporting)"]', 'subgraph AUDIT["Vùng Đối soát (Supporting)"]')
        self.assertFails(1, "không phải mã vùng")

    def test_invalid_role(self) -> None:
        self.edit(MAP, "| Vùng Đối soát | Supporting |", "| Vùng Đối soát | Phụ trợ |")
        self.assertFails(1, "Vai trò")

    def test_1b_label_must_match_charter(self) -> None:
        self.edit(MAP, 'RECON["Vùng Đối soát"]', 'RECON["Vùng Đối chiếu"]')
        self.assertFails(1, "phải trùng Tên vùng")

    def test_1b_edge_without_label(self) -> None:
        self.edit(MAP, 'RECON -- "Lấy bút toán và khoản giữ trong kỳ" --> LEDGER', "RECON --> LEDGER")
        self.assertFails(1, "thiếu nhãn")

    def test_1b_missing_domain(self) -> None:
        self.edit(MAP, '    RECON["Vùng Đối soát"]\n', "")
        self.edit(MAP, '    RECON -- "Lấy lệnh trong kỳ, gửi kết luận lệnh treo" --> PAYMENT\n', "")
        self.edit(MAP, '    RECON -- "Lấy bút toán và khoản giữ trong kỳ" --> LEDGER\n', "")
        self.assertFails(1, "không có nút trên 1B")

    def test_1b_cycle_needs_ack(self) -> None:
        self.edit(MAP, '    RECON -- "Lấy bút toán', '    PROFILE -- "Báo khách bị tạm ngưng" --> PAYMENT\n    RECON -- "Lấy bút toán')
        self.assertWarns(1, "PAYMENT → PROFILE → PAYMENT")
        self.edit(MAP, "## Hồ sơ Vùng", "Vòng phụ thuộc đã xác nhận: `PAYMENT` ↔ `PROFILE` — khác thời điểm.\n\n## Hồ sơ Vùng")
        self.assertClean(1, "vòng phụ thuộc")

    def test_each_cycle_needs_its_own_ack(self) -> None:
        # LEDGER → RECON tạo hai vòng: LEDGER ↔ RECON và LEDGER → RECON → PAYMENT → LEDGER.
        self.edit(MAP, '    RECON -- "Lấy bút toán', '    LEDGER -- "Báo khoản giữ quá hạn" --> RECON\n    RECON -- "Lấy bút toán')
        self.edit(MAP, "## Hồ sơ Vùng", "Vòng phụ thuộc đã xác nhận: `LEDGER` ↔ `RECON` — khác thời điểm.\n\n## Hồ sơ Vùng")
        self.assertWarns(1, "LEDGER → RECON → PAYMENT → LEDGER")
        self.assertClean(1, "LEDGER → RECON → LEDGER")
        self.edit(MAP, "## Hồ sơ Vùng", "Vòng phụ thuộc đã xác nhận: `LEDGER` ↔ `RECON` ↔ `PAYMENT` — kết luận đối soát.\n\n## Hồ sơ Vùng")
        self.assertClean(1, "vòng phụ thuộc")

    def test_combined_ack_does_not_hide_new_cycle(self) -> None:
        self.edit(MAP, "## Hồ sơ Vùng", "Vòng phụ thuộc đã xác nhận: `PAYMENT` ↔ `PROFILE` ↔ `LEDGER` ↔ `RECON` — gộp.\n\n## Hồ sơ Vùng")
        self.edit(MAP, '    RECON -- "Lấy bút toán', '    PROFILE -- "Báo khách bị tạm ngưng" --> PAYMENT\n    RECON -- "Lấy bút toán')
        self.assertWarns(1, "PAYMENT → PROFILE → PAYMENT")

    def test_step1_external_system_needs_a_domain(self) -> None:
        self.edit(MAP, "; báo biến động số dư cho khách qua Cổng Thông báo (SMS/Push)", "")
        self.edit(MAP, ", gửi OTP xác nhận qua Cổng Thông báo (SMS/Push)", "")
        self.assertWarns(1, "Cổng Thông báo (SMS/Push)")
        self.assertFails(1, "Cổng Thông báo (SMS/Push)", gate=True)

    # -- criterion 2
    def test_use_case_mention(self) -> None:
        self.edit(LEDGER, "## Bảng Quyết định (Mục 6)", "## Use Case\n\n## Bảng Quyết định (Mục 6)")
        self.assertWarns(2, "Use Case")

    # -- criterion 3: erDiagram Chặng 2
    def test_physical_type(self) -> None:
        self.edit(LEDGER, 'string currency "Loại tiền tệ"', 'varchar(3) currency "Loại tiền tệ"')
        self.assertFails(3, "không phải kiểu logic")

    def test_physical_key(self) -> None:
        self.edit(LEDGER, 'id account_number "Nhóm 1: Số tài khoản"', 'id account_number PK "Nhóm 1: Số tài khoản"')
        self.assertFails(3, "khóa")

    def test_technical_column(self) -> None:
        self.edit(LEDGER, 'datetime posted_at "Thời điểm ghi sổ"', 'datetime created_at "Thời điểm tạo"')
        self.assertFails(3, "cột kỹ thuật")

    def test_missing_group_prefix(self) -> None:
        self.edit(LEDGER, '"Nhóm 2: Khoản phong tỏa tạm"', '"Khoản phong tỏa tạm"')
        self.assertFails(3, "Nhóm 1:")

    def test_group3_entity(self) -> None:
        self.edit(LEDGER, "    BALANCE_HOLD |o--o| LEDGER_ENTRY", "    ACCOUNT ||--o{ OUTBOX_EVENT : \"phát\"\n    BALANCE_HOLD |o--o| LEDGER_ENTRY")
        self.assertFails(3, "Nhóm 3")

    def test_two_er_diagrams(self) -> None:
        self.edit(LEDGER, "## Quy trình nghiệp vụ (Mục 3)",
                  "```mermaid\nerDiagram\n    ACCOUNT ||--o{ LEDGER_ENTRY : \"ghi\"\n```\n\n## Quy trình nghiệp vụ (Mục 3)")
        self.assertFails(3, "mỗi vùng một sơ đồ")

    # -- criterion 4: _REF
    def test_ref_with_two_attributes(self) -> None:
        self.edit(LEDGER, 'id customer_code "Tham chiếu chỉ đọc từ vùng PROFILE"',
                  'id customer_code "Tham chiếu chỉ đọc từ vùng PROFILE"\n        string full_name "Họ tên"')
        self.assertFails(4, "đúng 1 thuộc tính")

    def test_ref_without_owner(self) -> None:
        self.edit(LEDGER, '"Tham chiếu chỉ đọc từ vùng PROFILE"', '"Tham chiếu chỉ đọc"')
        self.assertFails(4, "vùng chủ")

    def test_foreign_entity_without_ref(self) -> None:
        self.edit(LEDGER, "CUSTOMER_REF", "CUSTOMER", count=2)
        self.assertFails(4, "phải là CUSTOMER_REF")

    def test_ref_to_missing_entity(self) -> None:
        self.edit(RECON, "TRANSFER_ORDER_REF", "PAYMENT_ATTEMPT_REF", count=2)
        self.assertFails(4, "không có thực thể PAYMENT_ATTEMPT")

    # -- criterion 5: lưu đồ
    def test_dead_end_node(self) -> None:
        self.edit(LEDGER, '--> L5 --> W2', '--> L5')
        self.assertFails(5, "bỏ lửng")

    def test_decision_branch_without_label(self) -> None:
        self.edit(LEDGER, 'L1 -- "Không" --> O1', "L1 --> O1")
        self.assertFails(5, "thiếu nhãn")

    def test_technical_lane(self) -> None:
        self.edit(LEDGER, 'subgraph LANE_LED["Vùng Tài khoản & Sổ cái"]', 'subgraph LANE_LED["Backend"]')
        self.assertFails(5, "tầng kỹ thuật")

    def test_other_domain_lane_expanded(self) -> None:
        self.edit(LEDGER, '        O1(["Nhận báo từ chối phong tỏa"])\n',
                  '        O1(["Nhận báo từ chối phong tỏa"])\n        X1{"Kiểm DAILY_LIMIT?"}\n')
        self.edit(LEDGER, "    T1 --> L1\n", "    T1 --> X1\n    X1 -- \"Đạt\" --> L1\n    X1 -- \"Không\" --> O1\n")
        self.assertWarns(5, "hộp ủy thác")

    def test_unknown_term_in_label(self) -> None:
        self.edit(LEDGER, 'L4["Giải tỏa BALANCE_HOLD"]', 'L4["Giải tỏa BALANCE_HOLDS"]')
        self.assertWarns(5, "BALANCE_HOLDS")

    def test_decision_table_reference_without_table(self) -> None:
        self.edit(PAYMENT, "### `DT-PAYMENT-01` — Lệnh có hợp lệ để nhận không?", "### Bảng hạn mức")
        self.assertFails(11, "DT-PAYMENT-01")

    def test_locked_domain_without_flow_or_reason(self) -> None:
        self.edit(PROFILE, "Không có quy trình qua bộ lọc:", "Ghi chú:")
        self.assertFails(5, "chưa có lưu đồ")

    # -- criterion 6: vòng đời
    def test_state_not_in_enum(self) -> None:
        self.edit(LEDGER, "    SETTLED --> [*]\n", "    HELD --> VOIDED : Ngân hàng hủy\n    VOIDED --> [*]\n    SETTLED --> [*]\n")
        self.assertFails(6, "chưa có trong enum status: VOIDED")

    def test_enum_value_missing_on_diagram(self) -> None:
        self.edit(LEDGER, '"HELD, SETTLED, RELEASED, EXPIRED_PENDING_RECON"', '"HELD, SETTLED, RELEASED, EXPIRED_PENDING_RECON, DISPUTED"')
        self.assertFails(6, "chưa có trên vòng đời: DISPUTED")

    def test_dead_end_state(self) -> None:
        self.edit(LEDGER, "    SETTLED --> [*]\n", "")
        self.assertFails(6, "SETTLED cụt")

    def test_state_diagram_without_entity_heading(self) -> None:
        self.edit(LEDGER, "### Vòng đời `BALANCE_HOLD`", "### Vòng đời khoản giữ")
        self.assertFails(6, "để biết sơ đồ")

    def test_unlabeled_transition(self) -> None:
        self.edit(LEDGER, "HELD --> SETTLED : Lệnh thành công", "HELD --> SETTLED")
        self.assertFails(6, "thiếu nhãn")

    def test_status_enum_without_lifecycle(self) -> None:
        self.edit(LEDGER, "Không vẽ vòng đời: `ACCOUNT`", "Ghi chú về `ACCOUNT`")
        self.assertWarns(6, "ACCOUNT có enum status")

    # -- criterion 7: Entity ⊂ Từ điển, vết
    def test_entity_missing_from_glossary(self) -> None:
        self.edit(LEDGER, "| `LEDGER_ENTRY` | Bút toán |", "| `LEDGER_ROW` | Bút toán |")
        self.assertFails(7, "LEDGER_ENTRY không có trong Từ điển Vùng")

    def test_group_mismatch(self) -> None:
        self.edit(LEDGER, "| `BALANCE_HOLD` | Khoản phong tỏa tạm | Entity (Nhóm 2) |", "| `BALANCE_HOLD` | Khoản phong tỏa tạm | Entity (Nhóm 1) |")
        self.assertFails(7, "ghi 'Nhóm 2:'")

    def test_pointer_note_required(self) -> None:
        self.edit("glossary.md", " → Bước 2: tách thành", " Sau này tách thành")
        self.assertWarns(7, "→ Bước 2")
        self.assertFails(7, "→ Bước 2", gate=True)

    def test_trail_required(self) -> None:
        self.edit(LEDGER, "`BALANCE` (Bước 1)", "khái niệm cũ", count=3)
        self.assertFails(7, "chưa có vết", map_gate=True)

    def test_tier2_redefines_tier1(self) -> None:
        self.edit(LEDGER, "| `HOLD_TTL` |", "| `ACCOUNT` | Tài khoản | Entity (Nhóm 1) | Định nghĩa lại. | Bước 1. |\n| `HOLD_TTL` |")
        self.assertFails(7, "đã có ở Tầng 1")

    def promote_daily_limit(self, origin: str) -> None:
        self.edit(PAYMENT, "    CUSTOMER_REF ||--o{ TRANSFER_ORDER : \"khởi tạo\"\n",
                  "    CUSTOMER_REF ||--o{ TRANSFER_ORDER : \"khởi tạo\"\n    CUSTOMER_REF ||--o{ DAILY_LIMIT : \"áp dụng\"\n")
        self.edit(PAYMENT, "    TRANSFER_ORDER {\n",
                  "    DAILY_LIMIT {\n        id limit_ref \"Nhóm 1: Hạn mức\"\n        money amount \"Giá trị\"\n    }\n    TRANSFER_ORDER {\n")
        self.edit(PAYMENT, "| `OTP_WINDOW` |", f"| `DAILY_LIMIT` | Hạn mức ngày | Entity (Nhóm 1) | Hạn mức áp cho khách. | {origin} |\n| `OTP_WINDOW` |")
        self.edit(MAP, '        TRANSFER_ORDER[("TRANSFER_ORDER")]\n', '        TRANSFER_ORDER[("TRANSFER_ORDER")]\n        DAILY_LIMIT[("DAILY_LIMIT")]\n')

    def test_promote_tier1_concept_to_entity(self) -> None:
        self.promote_daily_limit("Nâng từ khái niệm `DAILY_LIMIT` (Tầng 1).")
        self.assertClean(7, "đã có ở Tầng 1")
        self.assertFails(7, "được nâng thành thực thể", gate=True)
        self.edit("glossary.md", "trong một ngày. |", "trong một ngày. → Bước 2: thành thực thể `DAILY_LIMIT` (vùng `PAYMENT`). |")
        self.assertClean(7, "được nâng thành thực thể", gate=True)

    def test_same_name_without_promotion_fails(self) -> None:
        self.promote_daily_limit("Mới ở Bước 2.")
        self.assertFails(7, "đã có ở Tầng 1")

    def test_referenced_catalog_without_relations_is_fine(self) -> None:
        self.edit(PROFILE, '    CUSTOMER ||--o{ BENEFICIARY : "lưu trong danh bạ"\n', "")
        self.assertClean(3, "không có quan hệ")

    def test_term_defined_in_two_domains(self) -> None:
        self.edit(PAYMENT, "| `OTP_WINDOW` |", "| `HOLD_TTL` | Thời hạn giữ | Domain Policy | 30 phút. | Mới. |\n| `OTP_WINDOW` |")
        self.assertFails(7, "đã định nghĩa ở vùng")

    # -- criterion 8: bất biến
    def test_supporting_without_invariants(self) -> None:
        text = (self.dir / PROFILE).read_text(encoding="utf-8")
        start = text.index("| Mã luật |")
        end = text.index("## Bảng Quyết định (Mục 6)")
        (self.dir / PROFILE).write_text(text[:start] + text[end:], encoding="utf-8")
        self.assertFails(8, "chưa có Bảng Bất biến")

    def test_invariant_unknown_term(self) -> None:
        self.edit(LEDGER, "ở `EXPIRED_PENDING_RECON` vẫn", "ở `EXPIRED_PENDING_RECONX` vẫn")
        self.assertWarns(8, "EXPIRED_PENDING_RECONX")

    def test_invariant_code_format(self) -> None:
        self.edit(LEDGER, "| `INV-LEDGER-05` |", "| `INV-5` |")
        self.assertFails(8, "không đúng dạng")

    def test_invariant_code_duplicate(self) -> None:
        self.edit(LEDGER, "| `INV-LEDGER-05` |", "| `INV-LEDGER-04` |")
        self.assertFails(8, "bị trùng")

    # -- criterion 9: tiến độ, đồng bộ ngược
    def test_gate_requires_all_locked(self) -> None:
        self.edit("README.md", "| 4 | `RECON` | Supporting | Đã khóa | 1 | 0 | — |", "| 4 | `RECON` | Supporting | Đang làm — Nhịp 2 | 1 | 0 | Vẽ vòng đời RECON_BATCH |")
        self.assertFails(9, "Đã khóa", gate=True)
        self.assertClean(9, "trước cổng duyệt")

    def test_locked_with_delta(self) -> None:
        self.edit("README.md", "| 4 | `RECON` | Supporting | Đã khóa | 1 | 0 | — |", "| 4 | `RECON` | Supporting | Đã khóa | 1 | 0 | Vẽ vòng đời RECON_BATCH |")
        self.assertFails(9, "còn việc dở")

    def test_circuit_breaker(self) -> None:
        self.edit("README.md", "| 1 | `LEDGER` | Core | Đã khóa | 2 | 0 | — |", "| 1 | `LEDGER` | Core | Đã khóa | 4 | 0 | — |")
        self.assertWarns(9, "cầu dao")

    def test_flow_lane_needs_1b_channel(self) -> None:
        self.edit(MAP, '    RECON -- "Lấy lệnh trong kỳ, gửi kết luận lệnh treo" --> PAYMENT\n', "")
        self.assertFails(9, "chưa có mũi tên giữa RECON và PAYMENT")

    def test_backpatch_missing_on_1a(self) -> None:
        self.edit(MAP, '        LEDGER_ENTRY[("LEDGER_ENTRY")]\n', "")
        self.assertFails(9, "chưa có trên 1A")

    def test_domain_missing_from_progress(self) -> None:
        self.edit("README.md", "| 4 | `RECON` | Supporting | Đã khóa | 1 | 0 | — |\n", "")
        self.assertFails(9, "chưa có dòng")

    def test_order_core_first(self) -> None:
        self.edit("README.md", "| 1 | `LEDGER` |", "| 5 | `LEDGER` |")
        self.assertWarns(9, "nên làm trước")

    def test_not_started_domain_is_lenient(self) -> None:
        self.edit("README.md", "| 3 | `PROFILE` | Supporting | Đã khóa | 1 | 0 | — |", "| 3 | `PROFILE` | Supporting | Chưa làm | 0 | 0 | — |")
        self.edit(PROFILE, "Không có quy trình qua bộ lọc:", "Ghi chú:")
        self.assertClean(5, "chưa có lưu đồ")
        self.assertFails(5, "chưa có lưu đồ", gate=True)

    def test_required_parts_follow_the_beat(self) -> None:
        text = (self.dir / PAYMENT).read_text(encoding="utf-8")
        start, end = text.index("## Quy trình nghiệp vụ"), text.index("## Từ điển Vùng")
        (self.dir / PAYMENT).write_text(text[:start] + text[end:], encoding="utf-8")
        text = (self.dir / PAYMENT).read_text(encoding="utf-8")
        start, end = text.index("| Mã luật |"), text.index("## Bảng Quyết định")
        (self.dir / PAYMENT).write_text(text[:start] + text[end:], encoding="utf-8")
        row = "| 2 | `PAYMENT` | Core | Đã khóa | 1 | 0 | — |"
        self.edit("README.md", row, "| 2 | `PAYMENT` | Core | Đang làm — Nhịp 1 | 1 | 0 | Vẽ lưu đồ |")
        self.assertClean(5, "chưa có lưu đồ")
        self.assertClean(8, "chưa có Bảng Bất biến")
        self.edit("README.md", "Đang làm — Nhịp 1 |", "Đang làm — Nhịp 2 |")
        self.assertWarns(5, "chưa có lưu đồ")
        self.assertClean(8, "chưa có Bảng Bất biến")
        self.edit("README.md", "Đang làm — Nhịp 2 |", "Đang làm — Nhịp 3 |")
        self.assertWarns(8, "chưa có Bảng Bất biến")

    def test_waiting_line_required(self) -> None:
        self.edit("README.md", "Đang chờ người dùng: —\n", "")
        self.assertWarns(9, "Đang chờ người dùng")

    def test_repeated_ripples_ask_to_merge(self) -> None:
        self.edit("README.md", "| 4 | `RECON` | Supporting | Đã khóa | 1 | 0 | — |",
                  "| 4 | `RECON` | Supporting | Đang làm — Nhịp 2 | 3 | 2 | Sửa kết luận |")
        self.assertWarns(9, "gợn sóng mở lại 2 lần")

    def test_time_label_names_policy(self) -> None:
        self.edit(LEDGER, "HELD --> EXPIRED_PENDING_RECON : Hết HOLD_TTL chưa có kết quả",
                  "HELD --> EXPIRED_PENDING_RECON : Hết 30 phút chưa có kết quả")
        self.assertWarns(6, "chuyển theo thời gian")

    def test_unknown_term_in_state_label(self) -> None:
        self.edit(LEDGER, "Hết HOLD_TTL chưa có kết quả", "Hết HOLD_TIME chưa có kết quả")
        self.assertWarns(6, "HOLD_TIME")

    def test_lifecycle_reminder_waits_for_beat_2(self) -> None:
        self.edit(LEDGER, "Không vẽ vòng đời: `ACCOUNT`", "Ghi chú về `ACCOUNT`")
        self.edit("README.md", "| 1 | `LEDGER` | Core | Đã khóa | 2 | 0 | — |", "| 1 | `LEDGER` | Core | Đang làm — Nhịp 1 | 2 | 0 | Rà lại |")
        self.assertClean(6, "ACCOUNT có enum status")
        self.edit("README.md", "Đang làm — Nhịp 1 |", "Đang làm — Nhịp 2 |")
        self.assertWarns(6, "ACCOUNT có enum status")

    def test_unrelated_catalog_needs_reason(self) -> None:
        self.edit(PROFILE, "    BENEFICIARY {\n", "    BANK_HOLIDAY {\n        id holiday_date \"Nhóm 1: Ngày nghỉ\"\n    }\n    BENEFICIARY {\n")
        self.edit(PROFILE, "| `CUSTOMER_STATUS` |", "| `BANK_HOLIDAY` | Ngày nghỉ | Entity (Nhóm 1) | Ngày ngân hàng nghỉ. | Mới ở Bước 2. |\n| `CUSTOMER_STATUS` |")
        self.edit(MAP, '        BENEFICIARY[("BENEFICIARY")]\n', '        BENEFICIARY[("BENEFICIARY")]\n        BANK_HOLIDAY[("BANK_HOLIDAY")]\n')
        self.assertWarns(3, "BANK_HOLIDAY không có quan hệ")
        self.edit(PROFILE, "## Quy trình nghiệp vụ (Mục 3)", "Không có quan hệ: `BANK_HOLIDAY` — danh mục áp theo ngày.\n\n## Quy trình nghiệp vụ (Mục 3)")
        self.assertClean(3, "BANK_HOLIDAY không có quan hệ")

    def test_pointer_note_on_kept_entity_is_fine(self) -> None:
        self.edit("glossary.md", "để thực hiện thu chi. |", "để thực hiện thu chi. → Bước 2: giữ tên, nay thuộc vùng `LEDGER`. |")
        self.assertClean(7, "ACCOUNT")

    # -- criterion 10: câu hỏi treo
    def test_open_questions_need_status_column(self) -> None:
        path = self.dir / "open-questions.md"
        lines = path.read_text(encoding="utf-8").splitlines()
        cut = ["|".join(ln.split("|")[:-2]) + "|" if ln.startswith("|") else ln for ln in lines]
        path.write_text("\n".join(cut) + "\n", encoding="utf-8")
        self.assertFails(10, "thiếu cột 'Trạng thái'")

    def test_step2_question_still_open_at_gate(self) -> None:
        self.edit("open-questions.md", "| Đã giải quyết — domains/LEDGER.md: `BALANCE_HOLD`, `INV-LEDGER-02` |", "| Mở |")
        self.assertClean(10, "còn 'Mở'")
        self.assertFails(10, "còn 'Mở'", gate=True)

    def test_invalid_question_status(self) -> None:
        self.edit("open-questions.md", "| Bước 4 — Thiết kế chi tiết | Đã giải quyết — 04-flows.md: Luồng 3 |",
                  "| Bước 4 — Thiết kế chi tiết | Đang bàn |")
        self.assertFails(10, "không hợp lệ")

    def test_technology_word_in_domain(self) -> None:
        self.edit(LEDGER, "## Bảng Quyết định (Mục 6)", "Dùng Kafka để báo kết quả.\n\n## Bảng Quyết định (Mục 6)")
        self.assertWarns(10, "Kafka")

    # -- criterion 11: khác
    def test_placeholder_left(self) -> None:
        self.edit(RECON, "## Bảng Quyết định (Mục 6)\n\nKhông có.", "## Bảng Quyết định (Mục 6)\n\n{{Điều kiện 1}}")
        self.assertFails(11, "chỗ trống")

    def test_missing_domain_file(self) -> None:
        (self.dir / RECON).unlink()
        self.assertFails(11, "thiếu file của vùng RECON")

    def test_step1_must_be_approved(self) -> None:
        self.edit("README.md", "| Bối cảnh hệ thống & Thực thể hạt nhân | Đã duyệt (2026-12-18) |", "| Bối cảnh hệ thống & Thực thể hạt nhân | Đang làm |")
        self.assertFails(11, "Bước 1")

    def test_map_gate_requires_waiting(self) -> None:
        self.edit("README.md", "Bản đồ vùng (Mục 1): Đã duyệt (2026-12-18)", "Bản đồ vùng (Mục 1): Đang làm")
        self.assertWarns(11, "Chờ duyệt", map_gate=True)

    def test_claude_proposal_is_info(self) -> None:
        self.edit(LEDGER, "Thời gian tối đa một `BALANCE_HOLD`", "(Claude đề xuất) Thời gian tối đa một `BALANCE_HOLD`")
        rep, code = chk.run(self.dir)
        self.assertEqual((code, rep.count("WARN"), rep.count("INFO")), (0, 0, 1))


class ParserTest(unittest.TestCase):
    def flow(self, *lines: str) -> chk.Flow:
        return chk.parse_flowchart(s1.Block("flowchart", list(enumerate(["flowchart TD", *lines], 1))))

    def test_chain_and_labels(self) -> None:
        f = self.flow('A(["Bắt đầu"]) --> B{"Đủ?"}', 'B -- "Có" --> C["Làm"] --> D(["Xong"])', 'B -->|"Không"| D')
        self.assertEqual(f.nodes["A"].shape, "stadium")
        self.assertEqual(f.nodes["B"].shape, "diamond")
        self.assertEqual([(e.src, e.dst, e.label) for e in f.edges],
                         [("A", "B", None), ("B", "C", "Có"), ("C", "D", None), ("B", "D", "Không")])
        self.assertEqual(f.unparsed, [])

    def test_dotted_and_lanes(self) -> None:
        f = self.flow('subgraph L1["Làn"]', 'X["a"]', "end", 'X -. "gợi ý" .-> Y["b"]', "%% chú thích")
        self.assertEqual(f.nodes["X"].lane, "L1")
        self.assertIsNone(f.nodes["Y"].lane)
        self.assertEqual(f.edges[0].label, "gợi ý")
        self.assertEqual(f.unparsed, [])

    def test_state_parser(self) -> None:
        sd = chk.parse_state(s1.Block("stateDiagram-v2", list(enumerate(
            ["stateDiagram-v2", "[*] --> A : Tạo [đủ]", "A --> B : Xong", "B --> [*]", "note right of A : x"], 1))))
        self.assertEqual(set(sd.states), {"A", "B"})
        self.assertEqual(len(sd.transitions), 3)
        self.assertEqual(sd.unparsed, [])


if __name__ == "__main__":
    unittest.main()
