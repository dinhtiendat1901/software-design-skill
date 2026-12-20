"""Test cho scripts/check_step4.py.

Mỗi ca sai lấy bộ ví dụ ngân hàng (đạt hết Bước 4) rồi làm hỏng đúng một chỗ, và kiểm script báo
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
import check_step3 as s3  # noqa: E402
import check_step4 as chk  # noqa: E402

EXAMPLE = ROOT / "assets" / "examples" / "banking"
TEMPLATES = ROOT / "assets" / "templates" / "step-4"
DATA = "04-data.md"
CONTRACTS = "04-contracts.md"
FLOWS = "04-flows.md"
ERRORS = "04-errors.md"
README = "README.md"
OQ = "open-questions.md"


class CheckStep4Test(unittest.TestCase):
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

    def set_row(self, name: str, first: str, col: int, value: str) -> None:
        """Đặt ô thứ `col` (đếm từ 1) của dòng bảng mở đầu bằng `| first |`."""
        path = self.dir / name
        lines = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith(f"| {first} |"):
                cells = line.split("|")
                cells[col] = f" {value} "
                line = "|".join(cells)
            lines.append(line)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def set_step(self, status: str) -> None:
        self.set_row(README, "4", 3, status)

    def set_sub(self, sub: str, status: str) -> None:
        self.set_row(README, sub, 3, status)

    # -- the reference example passes cleanly
    def test_example_passes(self) -> None:
        for gate in (False, True):
            rep, code = chk.run(self.dir, gate=gate)
            issues = [(i.level, i.msg) for items in rep.issues.values() for i in items if i.level != "INFO"]
            self.assertEqual((code, issues), (0, []), gate)

    def test_earlier_checkers_still_pass(self) -> None:
        for mod in (s1, s2, s3):
            rep, code = mod.run(self.dir, gate=True)
            self.assertEqual((code, rep.count("FAIL"), rep.count("WARN")), (0, 0, 0), mod.__name__)

    def test_missing_errors_file_exit_2(self) -> None:
        (self.dir / ERRORS).unlink()
        _, code = chk.run(self.dir)
        self.assertEqual(code, 2)

    def test_help_and_unknown_option(self) -> None:
        self.assertEqual(chk.main(["check_step4.py", "--help"]), 0)
        self.assertEqual(chk.main(["check_step4.py", "--gat"]), 2)

    # -- criterion 1: erDiagram Chặng 3
    def test_ref_box_kept(self) -> None:
        self.edit(DATA, "    customers {", "    customer_ref {\n        uuid customer_id PK \"Nhóm 1: CUSTOMER_REF\"\n    }\n    customers {")
        self.assertFails(1, "không giữ hộp _REF")

    def test_type_with_parentheses(self) -> None:
        self.edit(DATA, "numeric_19_4 transfer_amount", "numeric(19,4) transfer_amount")
        self.assertFails(1, "có ngoặc hay dấu phẩy")

    def test_float_money(self) -> None:
        self.edit(DATA, "numeric_19_4 held_amount", "double held_amount")
        self.assertFails(1, "tiền không dùng kiểu số thực")

    def test_table_without_pk(self) -> None:
        self.edit(DATA, 'uuid batch_id PK "Nhóm 1: RECON_BATCH"', 'uuid batch_id "Nhóm 1: RECON_BATCH"')
        self.assertFails(1, "recon.recon_batches: không có cột PK")

    def test_pk_without_group(self) -> None:
        self.edit(DATA, '"Nhóm 1: CUSTOMER"', '"Khách hàng"')
        self.assertFails(1, "phải mở đầu 'Nhóm 1: ENTITY'")

    def test_entity_without_table(self) -> None:
        self.edit(DATA, '"Nhóm 1: TRANSFER_ORDER"', '"Nhóm 1: ORDER"')
        self.assertFails(1, "thực thể TRANSFER_ORDER (vùng PAYMENT) chưa có bảng")

    def test_foreign_key_across_schema(self) -> None:
        self.edit(DATA, 'uuid customer_id "NOT NULL, Ref: profile.customers (No FK)"\n        varchar_3 currency',
                  'uuid customer_id FK "NOT NULL, Ref: profile.customers (No FK)"\n        varchar_3 currency')
        self.assertFails(1, "không khóa ngoại xuyên schema")

    def test_ref_column_missing(self) -> None:
        self.edit(DATA, 'uuid customer_id "NOT NULL, Ref: profile.customers (No FK)"\n        varchar_3 currency',
                  'uuid customer_id "NOT NULL"\n        varchar_3 currency')
        self.assertFails(1, "CUSTOMER_REF của vùng LEDGER chưa thành cột 'Ref: profile.customers")

    def test_append_only_with_updated_at(self) -> None:
        self.edit(DATA, '        timestamptz posted_at "NOT NULL"\n    }', '        timestamptz posted_at "NOT NULL"\n        timestamptz updated_at "NOT NULL"\n    }')
        self.assertFails(1, "ledger.ledger_entries: bảng chỉ ghi thêm không có cột updated_at")

    def test_schema_section_missing(self) -> None:
        text = (self.dir / DATA).read_text(encoding="utf-8")
        start = text.index("## Schema `profile`")
        end = text.index("## Schema `recon`")
        (self.dir / DATA).write_text(text[:start] + text[end:], encoding="utf-8")
        self.assertFails(1, "schema `profile` (vùng PROFILE) chưa có mục")

    # -- criterion 2: Nhóm 3
    def test_seed_without_table(self) -> None:
        self.edit(DATA, '"Nhóm 3: IDEMPOTENCY_RECORD"', '"Nhóm 3: IDEMPOTENCY_LOG"')
        self.assertFails(2, "mầm Nhóm 3 IDEMPOTENCY_RECORD")

    def test_group3_table_without_lifecycle(self) -> None:
        text = (self.dir / DATA).read_text(encoding="utf-8")
        lines = [ln for ln in text.splitlines() if not ln.startswith("| `payment.external_call_logs` |")]
        (self.dir / DATA).write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFails(2, "payment.external_call_logs chưa có dòng định nghĩa và hạn dọn")

    def test_retention_dash(self) -> None:
        self.set_row(DATA, "`recon.settlement_lines`", 3, "—")
        self.assertFails(2, "ô 'Hạn dọn' trống")

    # -- criterion 3: bất biến
    def test_invariant_not_protected(self) -> None:
        text = (self.dir / DATA).read_text(encoding="utf-8")
        lines = [ln for ln in text.splitlines() if not ln.startswith("| `INV-RECON-02` |")]
        (self.dir / DATA).write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFails(3, "INV-RECON-02 chưa có dòng trong bảng Bảo vệ bất biến")

    def test_invariant_points_to_missing_flow(self) -> None:
        self.set_row(DATA, "`INV-PAYMENT-01`", 3, "04-flows.md: Luồng 9")
        self.assertFails(3, "trỏ tới Luồng 9")

    def test_flow_does_not_mention_invariant(self) -> None:
        self.edit(FLOWS, "Mục đích: (a), (b); bảo vệ `INV-PAYMENT-01`, ", "Mục đích: (a), (b); bảo vệ ")
        self.assertFails(3, "Luồng 1 không nhắc tới mã này")

    # -- criterion 4: hợp đồng
    def test_money_as_number(self) -> None:
        self.edit(CONTRACTS, "  amount: string;                 // chuỗi thập phân", "  amount: number;                 // chuỗi thập phân")
        self.assertFails(4, "trường tiền 'amount' là number")

    def test_json_money_number(self) -> None:
        self.edit(CONTRACTS, '"held_amount": "1500000.0000"', '"held_amount": 1500000')
        self.assertFails(4, "trường tiền 'payload.held_amount' là số JSON")

    def test_port_without_unknown_timeout(self) -> None:
        self.edit(CONTRACTS, '  | { kind: "UNKNOWN_TIMEOUT"; elapsed_ms: number };\n\n// [C-09]', '\n// [C-09]')
        self.assertFails(4, "C-08: cổng đối tác phải trả kiểu kết quả có nhánh UNKNOWN_TIMEOUT")

    def test_facade_leaks_entity(self) -> None:
        self.edit(CONTRACTS, "settleBalanceHold(cmd: { hold_id: UUID; transfer_order_id: UUID }): { entry_id: UUID; posted_at: Instant };",
                  "settleBalanceHold(cmd: { hold_id: UUID; transfer_order_id: UUID }): LedgerEntryEntity;")
        self.assertFails(4, "C-11: cổng module lộ kiểu 'LedgerEntryEntity'")

    def test_event_missing_dedup_key(self) -> None:
        self.edit(CONTRACTS, '  "deduplication_key": "0193e4b0-0000-7000-8000-000000000002",\n', "")
        self.assertFails(4, "C-16: vỏ sự kiện thiếu deduplication_key")

    def test_in_process_channel_without_facade(self) -> None:
        self.set_row(CONTRACTS, "`C-12`", 6, "—")
        self.assertFails(4, "kênh In-Process `PAYMENT → PROFILE`")

    def test_external_without_port(self) -> None:
        self.set_row(CONTRACTS, "`C-09`", 6, "—")
        self.assertFails(4, "hệ thống ngoài \"Cổng Thông báo (SMS/Push)\" chưa có hợp đồng Biên 1B")

    def test_command_without_signature(self) -> None:
        self.edit(CONTRACTS, "// [C-03] POST", "// POST")
        self.assertFails(4, "C-03: chưa có khối chữ ký")

    def test_error_table_inside_contracts(self) -> None:
        self.edit(CONTRACTS, "## Biên 1A — API vào", "## Bảng 6B — mã lỗi\n\n| Mã lỗi | Retryable |\n| :--- | :--- |\n| `DOM_X` | `NO` |\n\n## Biên 1A — API vào")
        self.assertFails(8, "tài liệu mã lỗi phải là 04-errors.md riêng")

    # -- criterion 5: sequenceDiagram
    def test_bad_participant_suffix(self) -> None:
        self.edit(FLOWS, "participant U as TransferUseCase", "participant U as TransferManager")
        self.assertFails(5, "participant 'TransferManager' phải mang một trong các hậu tố")

    def test_port_call_inside_transaction(self) -> None:
        self.edit(FLOWS, "        U->>PR: insertTransferOrder(AWAITING_OTP, otp_hash, otp_expires_at)\n",
                  "        U->>PR: insertTransferOrder(AWAITING_OTP, otp_hash, otp_expires_at)\n        U->>NP: sendOtp(customerId, orderId, otp)\n")
        self.assertFails(5, "lời gọi tới cổng đối tác nằm trong khung giao dịch")

    def test_repo_without_schema(self) -> None:
        self.edit(FLOWS, "participant RR as ReconRepo (recon)\n    participant SP", "participant RR as ReconRepo\n    participant SP")
        self.assertWarns(5, "nên ghi schema trong ngoặc")

    def test_flow_without_tier3_table(self) -> None:
        text = (self.dir / FLOWS).read_text(encoding="utf-8")
        start = text.index("Từ điển cục bộ (Tầng 3):\n\n| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |\n| :--- | :--- | :--- | :--- |\n| `recordConclusion`")
        end = text.index("## Luồng 6")
        (self.dir / FLOWS).write_text(text[:start] + text[end:], encoding="utf-8")
        self.assertWarns(5, "Luồng 5: thiếu bảng Từ điển Tầng 3")

    def test_semicolon_in_sequence_label(self) -> None:
        self.edit(FLOWS, "next_retry_at lùi dần, quá RELAY_MAX_RETRY", "next_retry_at lùi dần; quá RELAY_MAX_RETRY")
        self.assertFails(5, "dấu ';' trong nhãn")

    # -- criterion 6: version
    def test_optimistic_lock_without_version(self) -> None:
        self.edit(DATA, '        varchar_60 display_alias "NULL"\n        int version "NOT NULL, DEFAULT 1"\n',
                  '        varchar_60 display_alias "NULL"\n')
        self.assertFails(6, "profile.beneficiaries dùng khóa lạc quan nhưng chưa có cột version")

    # -- criterion 7: chỉ mục
    def test_index_on_unknown_table(self) -> None:
        self.set_row(DATA, "`recon.received_events`", 1, "`recon.received_event`")
        self.assertFails(7, "'recon.received_event' không phải bảng nào")

    def test_index_without_source_flow(self) -> None:
        self.set_row(DATA, "`ledger.outbox_events`", 4, "Worker quét")
        self.assertFails(7, "cột Truy vấn nguồn phải trỏ tới 'Luồng N'")

    def test_partial_index_on_mysql(self) -> None:
        self.set_row(DATA, "Hệ quản trị", 2, "MySQL 8, mỗi vùng một database")
        self.assertFails(7, "không có chỉ mục một phần")

    def test_index_on_append_only_table(self) -> None:
        self.edit(DATA, "| `recon.received_events` |", "| `ledger.ledger_entries` | `idx_entries_by_acc (account_id, posted_at)` | Tổ hợp | Luồng 2: sao kê |\n| `recon.received_events` |")
        self.assertWarns(7, "chỉ mục trên bảng chỉ ghi thêm ledger.ledger_entries")

    # -- criterion 8: tài liệu mã lỗi
    def test_envelope_missing_key(self) -> None:
        self.edit(ERRORS, '  "trace_id": "tr_0193e4b2-8899-7000-a123-998877665544",\n', "")
        self.assertFails(8, "vỏ lỗi thiếu trace_id")

    def test_val_code_in_6b(self) -> None:
        self.edit(ERRORS, "| `TECH_CONCURRENCY_CONFLICT` |", "| `VAL_LATE` | Tầng 1 — muộn | `400` | `NO` | Không đổi |\n| `TECH_CONCURRENCY_CONFLICT` |")
        self.assertFails(8, "VAL_LATE: mã VAL_* thuộc Bảng 6A")

    def test_dom_code_in_6a(self) -> None:
        self.edit(ERRORS, "| `VAL_INVALID_OTP_FORMAT` |", "| `DOM_OTP_FORMAT` |")
        self.assertFails(8, "Bảng 6A chỉ chứa mã VAL_*")

    def test_bad_retryable(self) -> None:
        self.set_row(ERRORS, "`DOM_INSUFFICIENT_FUNDS`", 4, "Có")
        self.assertFails(8, "Retryable 'Có'")

    def test_duplicate_code(self) -> None:
        self.edit(ERRORS, "| `TECH_CONCURRENCY_CONFLICT` |", "| `DOM_INSUFFICIENT_FUNDS` | Tầng 2 — `INV-LEDGER-01` | `422` | `NO` | Không đổi |\n| `TECH_CONCURRENCY_CONFLICT` |")
        self.assertFails(8, "mã DOM_INSUFFICIENT_FUNDS xuất hiện hai lần")

    # -- criterion 9: khớp 3 chiều
    def test_hook_code_undefined(self) -> None:
        self.edit(CONTRACTS, "`DOM_ORDER_NOT_CANCELLABLE`, `TECH_CONCURRENCY_CONFLICT` |", "`DOM_ORDER_NOT_CANCELLABLE`, `DOM_ORDER_LOCKED` |")
        self.assertFails(9, "C-03: Error Hooks có DOM_ORDER_LOCKED")

    def test_flow_code_undefined(self) -> None:
        self.edit(FLOWS, "U-->>H: 200 kết luận đã ghi", "U-->>H: 200 kết luận đã ghi, DOM_CASE_ARCHIVED")
        self.assertFails(9, "DOM_CASE_ARCHIVED trên luồng")

    def test_invariant_without_dom_code(self) -> None:
        self.set_row(ERRORS, "`DOM_BATCH_HAS_OPEN_CASES`", 2, "Tầng 2 — phiên còn hồ sơ mở (Luồng 6)")
        self.assertFails(9, "INV-RECON-02 chưa có mã DOM_*")

    def test_orphan_code(self) -> None:
        self.edit(ERRORS, "| `TECH_CONCURRENCY_CONFLICT` |", "| `DOM_UNUSED_RULE` | Tầng 2 — thử | `422` | `NO` | Không đổi |\n| `TECH_CONCURRENCY_CONFLICT` |")
        self.assertWarns(9, "DOM_UNUSED_RULE (6B) không xuất hiện")

    # -- criterion 10: đóng sổ
    def test_open_question_at_gate(self) -> None:
        self.set_row(OQ, "`OQ-03`", 5, "Mở")
        self.assertFails(10, "OQ-03: còn 'Mở'", gate=True)

    def test_postponed_without_reason(self) -> None:
        self.set_row(OQ, "`OQ-05`", 5, "Hoãn")
        self.assertFails(10, "'Hoãn' phải kèm lý do")

    def test_approved_without_handoff(self) -> None:
        text = (self.dir / README).read_text(encoding="utf-8")
        start = text.index("## Bàn giao lập trình")
        end = text.index("## Nhật ký cổng duyệt")
        (self.dir / README).write_text(text[:start] + text[end:], encoding="utf-8")
        self.assertFails(10, "chưa có mục '## Bàn giao lập trình'")

    def test_handoff_missing_adr(self) -> None:
        text = (self.dir / README).read_text(encoding="utf-8")
        lines = [ln for ln in text.splitlines() if not ln.startswith("| `ADR-09` |")]
        (self.dir / README).write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertWarns(10, "chưa liệt kê ràng buộc của ADR-09")

    # -- criterion 11: khác
    def test_class_diagram_forbidden(self) -> None:
        self.edit(FLOWS, "## Kiểm soát đồng thời", "```mermaid\nclassDiagram\n    class Order\n```\n\n## Kiểm soát đồng thời")
        self.assertFails(11, "classDiagram không dùng ở Bước 4")

    def test_step3_not_approved(self) -> None:
        self.set_row(README, "3", 3, "Đang làm")
        self.assertFails(11, "Bước 3 đang 'Đang làm'")

    def test_gate_requires_44_chosen(self) -> None:
        self.set_sub("4.4", "Đang làm")
        self.assertFails(11, "xin duyệt khi 4.4 đang 'Đang làm'", gate=True)

    def test_substep_order(self) -> None:
        self.set_sub("4.2", "Đang làm")
        self.assertFails(11, "4.3 đã bắt đầu khi 4.2 chưa chốt")

    def test_proposal_left_after_approval(self) -> None:
        self.edit(ERRORS, "| `C-02` | `otp` | Đúng 6 chữ số |", "| `C-02` | `otp` | (Claude đề xuất) Đúng 6 chữ số |")
        self.assertWarns(11, "Bước 4 đã duyệt nhưng còn nhãn (Claude đề xuất)")

    def test_placeholders_follow_progress(self) -> None:
        self.edit(CONTRACTS, "| `C-04` | 1A |", "| `C-04` | {{1A}} |")
        self.set_step("Đang làm")
        for sub in ("4.4", "4.3", "4.2"):
            self.set_sub(sub, "Chưa làm")
        rep, _ = chk.run(self.dir)
        self.assertFalse([i.msg for i in rep.issues[11] if "chỗ trống" in i.msg])
        self.set_sub("4.2", "Đang làm")
        self.assertWarns(11, "bước con 4.2 đang làm: còn 1 chỗ trống")

    def test_fresh_templates_do_not_fail_at_step_entry(self) -> None:
        for name in (DATA, CONTRACTS, FLOWS, ERRORS):
            shutil.copy(TEMPLATES / name, self.dir / name)
        readme = (self.dir / README).read_text(encoding="utf-8")
        start = readme.index("## Tiến độ Bước 4")
        end = readme.index("## Nhật ký cổng duyệt")
        progress = (TEMPLATES / "README-progress.md").read_text(encoding="utf-8")
        (self.dir / README).write_text(readme[:start] + progress + "\n" + readme[end:], encoding="utf-8")
        self.set_step("Đang làm")
        rep, _ = chk.run(self.dir)
        fails = [i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"]
        self.assertEqual(fails, [])


if __name__ == "__main__":
    unittest.main()
