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
        self.assertFails(5, "phải ghi schema trong ngoặc")

    def test_flow_without_tier3_table(self) -> None:
        text = (self.dir / FLOWS).read_text(encoding="utf-8")
        start = text.index("Từ điển cục bộ (Tầng 3):\n\n| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |\n| :--- | :--- | :--- | :--- |\n| `recordConclusion`")
        end = text.index("## Luồng 6")
        (self.dir / FLOWS).write_text(text[:start] + text[end:], encoding="utf-8")
        self.assertFails(5, "Luồng 5: thiếu bảng Từ điển Tầng 3")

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
        self.assertClean(7, "chỉ mục trên bảng chỉ ghi thêm")  # có luồng cần nó thì không nhắc
        self.edit(DATA, "| Tổ hợp | Luồng 2: sao kê |", "| Tổ hợp | Sao kê |")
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
        self.assertFails(9, "DOM_UNUSED_RULE (6B) không xuất hiện")
        self.set_sub("4.4", "Đang làm")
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


    # -- sau lần chạy thử 1 của Bước 4
    def add_oq(self, row: str) -> None:
        path = self.dir / OQ
        lines = path.read_text(encoding="utf-8").splitlines()
        last = max(i for i, line in enumerate(lines) if line.startswith("| `OQ-"))
        lines.insert(last + 1, row)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_architecture_question_raised_in_step4(self) -> None:
        self.set_step("Đang làm")
        self.set_sub("4.4", "Đang làm")
        self.add_oq("| `OQ-99` | Ứng dụng nhân viên chạy ngoại tuyến. | Bước 4 (4.3) — người dùng nêu khi xem Luồng 2 "
                    "| Bước 3 — Kiến trúc tổng thể | Mở |")
        rep3, code3 = s3.run(self.dir)
        self.assertEqual(code3, 0, [i.msg for items in rep3.issues.values() for i in items if i.level == "FAIL"])
        self.assertTrue(any("OQ-99" in i.msg and i.level == "INFO" for i in rep3.issues[5]))
        self.assertWarns(10, "OQ-99: câu chặng Bước 3 còn 'Mở'")
        self.assertClean(11, "tài liệu Bước 3 không còn đạt")
        self.set_sub("4.4", "Đã chốt")
        self.assertFails(10, "OQ-99: còn 'Mở'")

    def test_step4_question_left_open_after_its_substep(self) -> None:
        self.set_step("Đang làm")
        self.set_sub("4.4", "Đang làm")
        self.add_oq("| `OQ-98` | Hạn dọn sổ lọc trùng phía nhận. | Bước 4 (4.1) | Bước 4 — 4.1 | Mở |")
        self.assertWarns(10, "OQ-98: chặng 4.1 đã chốt mà câu còn 'Mở'")

    def test_closed_question_pointing_to_later_question(self) -> None:
        self.add_oq("| `OQ-97` | Kênh báo cáo quyết toán. | Bước 2 | Bước 3, Bước 4 | Đã giải quyết — Bước 3 chọn kênh; phần còn lại: `OQ-04` |")
        self.assertClean(10, "OQ-97")

    def test_postponed_by_delegation(self) -> None:
        self.set_row(OQ, "`OQ-05`", 5, "Hoãn (Claude đề xuất) — để phiên bản sau")
        self.assertClean(10, "OQ-05: 'Hoãn' phải kèm lý do")
        self.assertWarns(11, "Bước 4 đã duyệt nhưng còn nhãn (Claude đề xuất)")
        self.set_step("Chờ duyệt")
        rep, _ = chk.run(self.dir, gate=True)
        self.assertTrue(any(i.level == "INFO" and i.where.startswith(OQ) for i in rep.issues[11]))

    def test_cross_schema_transaction_needs_adr(self) -> None:
        self.edit(FLOWS, "Note over U,PR: TX 1 (payment) — chống trùng, kiểm OTP", "Note over U,PR: TX 1 (payment + ledger) — chống trùng, kiểm OTP")
        self.assertFails(5, "giao dịch xuyên schema (ledger + payment) phải ghi mã ADR")
        self.edit(FLOWS, "TX 1 (payment + ledger)", "TX 1 (payment + ledger, ADR-99)")
        self.assertFails(5, "ADR-99 trên nhãn giao dịch không có trong adr.md")
        self.edit(FLOWS, "TX 1 (payment + ledger, ADR-99)", "TX 1 (payment + ledger, ADR-01)")
        self.assertClean(5, "TX")

    def test_repo_outside_transaction_schema(self) -> None:
        self.edit(FLOWS, "Note over U,PR: TX 1 (payment) — chống trùng, kiểm OTP", "Note over U,PR: TX 1 (ledger) — chống trùng, kiểm OTP")
        self.assertFails(5, "thuộc schema 'payment' nhưng giao dịch ghi (ledger)")

    def test_single_statement_transaction_label(self) -> None:
        self.edit(FLOWS, "U->>PR: TX 4 (payment) —<br/>insertExternalCallLog(INTERBANK, outcome)",
                  "U->>PR: TX 4 (ledger) —<br/>insertExternalCallLog(INTERBANK, outcome)")
        self.assertFails(5, "thuộc schema 'payment' nhưng giao dịch ghi (ledger)")

    def test_auxiliary_store_repo(self) -> None:
        self.edit(FLOWS, "participant PR as PaymentRepo (payment)\n    participant NP", "participant PR as PaymentRepo (redis)\n    participant NP")
        self.assertFails(5, "'redis' của 'PaymentRepo' không phải schema")
        path = self.dir / "adr.md"
        lines = path.read_text(encoding="utf-8").splitlines()
        lines = [l[:-1] + " Kho khóa tạm Redis. |" if l.startswith("| `ADR-02` |") else l for l in lines]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertClean(5, "'redis'")

    def test_money_float_and_fare(self) -> None:
        self.edit(CONTRACTS, "  amount: string;                 // chuỗi thập phân", "  ticketFare: float;                 // chuỗi thập phân")
        self.assertFails(4, "trường tiền 'ticketFare' là float")

    def test_port_method_returns_boolean(self) -> None:
        self.edit(CONTRACTS, "}): InterbankDispatchOutcome;", "}): boolean;")
        self.assertFails(4, "dispatchTransfer() của cổng đối tác trả boolean")

    def test_write_command_without_idempotency_key(self) -> None:
        self.edit(CONTRACTS, "// Không Idempotency-Key: hủy lần hai gặp trạng thái CANCELLED, trả DOM_ORDER_NOT_CANCELLABLE, không ghi gì thêm\n", "")
        self.assertFails(4, "C-03: lệnh ghi thiếu header Idempotency-Key")

    def test_partner_timeout_as_500(self) -> None:
        self.edit(ERRORS, "Tầng 3 — `InterbankTransferPort` trả `UNKNOWN_TIMEOUT` (Luồng 2) | `202` |",
                  "Tầng 3 — `InterbankTransferPort` trả `UNKNOWN_TIMEOUT` (Luồng 2) | `500` |")
        self.assertFails(8, "EXT_INTERBANK_TIMEOUT_PENDING: đối tác hết thời gian chờ không bao giờ trả 500")

    def test_standard_tech_code_retryable(self) -> None:
        self.edit(ERRORS, "| `409` | `YES_SAME_KEY` | Lệnh gốc chạy tiếp", "| `409` | `NO` | Lệnh gốc chạy tiếp")
        self.assertFails(8, "TECH_IDEMPOTENCY_IN_PROGRESS: mã chuẩn của mục 7")

    def test_status_enum_and_missing_check(self) -> None:
        self.edit(DATA, 'varchar_16 status "NOT NULL, CHECK IN (IN_PROGRESS, COMPLETED, FAILED)"', 'enum status "NOT NULL"')
        self.assertFails(1, "status: dùng varchar + 'CHECK IN (…)', không kiểu ENUM")

    def test_status_check_differs_from_lifecycle(self) -> None:
        self.edit(DATA, "CHECK IN (AWAITING_OTP, FUNDS_HELD, SENT, COMPLETED, FAILED, CANCELLED)", "CHECK IN (AWAITING_OTP, FUNDS_HELD, SENT, COMPLETED)")
        self.assertFails(1, "khác vòng đời Bước 2")

    def test_event_type_shape(self) -> None:
        self.edit(CONTRACTS, '"event_type": "ledger.entry.posted"', '"event_type": "LedgerEntryPosted"')
        self.assertFails(4, "event_type nên có dạng")

    def test_invariant_without_error_code_by_design(self) -> None:
        self.edit(ERRORS, "Tầng 2 — `INV-LEDGER-03` (`C-11`)", "Tầng 2 — lỗi lập trình (`C-11`)")
        self.assertFails(9, "INV-LEDGER-03 chưa có mã DOM_*")
        self.edit(DATA, "| `INV-LEDGER-03` | Bảng chỉ ghi thêm: không `updated_at`;", "| `INV-LEDGER-03` | Bảng chỉ ghi thêm — không mã lỗi: chỉ code sai mới vi phạm; không `updated_at`;")
        self.assertClean(9, "INV-LEDGER-03")

    def test_new_group3_table_needs_adr(self) -> None:
        self.edit(DATA, '        uuid event_id PK "Nhóm 3: OUTBOX_EVENT"', '        uuid event_id PK "Nhóm 3: OUTBOX_EVENT"', 1)
        text = (self.dir / DATA).read_text(encoding="utf-8")
        start = text.index("    outbox_events {")
        extra = '    rate_limit_buckets {\n        uuid bucket_id PK "Nhóm 3: RATE_LIMIT_BUCKET"\n        int tokens "NOT NULL"\n    }\n'
        (self.dir / DATA).write_text(text[:start] + extra + text[start:], encoding="utf-8")
        self.assertFails(2, "không có mầm ở ma trận Bước 3 — ghi ADR 4.x")

    def test_tier3_redefines_upper_term(self) -> None:
        self.edit(FLOWS, "| `recordConclusion`", "| `HOLD_TTL` | Tham số kỹ thuật | 30 phút | — |\n| `recordConclusion`")
        self.assertFails(5, "'HOLD_TTL' đã có ở Từ điển Tầng 1–2")

    def test_table_missing_closing_brace(self) -> None:
        text = (self.dir / DATA).read_text(encoding="utf-8")
        first = text.index("```mermaid\nerDiagram")
        end = text.index("\n```", first + 10)
        body = text[first:end]
        cut = body.rstrip().rfind("}")
        (self.dir / DATA).write_text(text[:first] + body[:cut] + text[end:], encoding="utf-8")
        self.assertFails(1, "khối bảng thiếu dấu '}' đóng")

    def test_group3_split_into_second_block(self) -> None:
        text = (self.dir / DATA).read_text(encoding="utf-8")
        start = text.index("    outbox_events {")
        end = text.index("    }\n", start) + len("    }\n")
        block = text[start:end]
        text = text[:start] + text[end:]
        fence = text.index("\n```\n", start) + len("\n```\n")
        schema = text[:start].rsplit("## Schema `", 1)[1].split("`", 1)[0]
        extra = f"\n## Schema `{schema}` — bảng Nhóm 3\n\n```mermaid\nerDiagram\n{block}```\n"
        (self.dir / DATA).write_text(text[:fence] + extra + text[fence:], encoding="utf-8")
        rep, _ = chk.run(self.dir, gate=True)
        self.assertEqual([i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"], [])

    def test_mysql_message_names_dbms_only(self) -> None:
        path = self.dir / DATA
        lines = path.read_text(encoding="utf-8").splitlines()
        lines = [l.replace(l.split("|")[2], " MySQL 8 (ADR-02), một máy chủ ") if l.startswith("| Hệ quản trị |") else l for l in lines]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        got = self.msgs(7, "FAIL")
        self.assertTrue(got and all(m.startswith("MySQL không có chỉ mục một phần") for m in got if "chỉ mục một phần" in m), got)

    def test_step2_ignores_proposals_in_gate_log(self) -> None:
        path = self.dir / README
        text = path.read_text(encoding="utf-8")
        path.write_text(text.rstrip() + "\n| 2026-12-21 | 4 | Xin duyệt | (Claude đề xuất) thử |\n", encoding="utf-8")
        rep2, _ = s2.run(self.dir)
        self.assertFalse([i for i in rep2.issues[11] if i.level == "INFO" and i.where.startswith(README)])

    # -- sau lần chạy thử 2, phần A
    def test_seed_cell_with_several_schemas(self) -> None:
        self.edit("03-architecture.md", "| `OUTBOX_EVENT` tại schema `payment` |",
                  "| `OUTBOX_EVENT` tại schema `payment`; `RECEIVED_EVENT` tại schema `recon` |")
        self.assertClean(2, "mầm Nhóm 3")

    def test_shared_transaction_channel(self) -> None:
        self.edit("03-architecture.md", "| Giao dịch ACID trong schema `ledger`, khóa dòng",
                  "| Một giao dịch CSDL chung với lệnh, khóa dòng")
        rep3, _ = s3.run(self.dir)
        self.assertTrue(any("ghi chung một giao dịch" in i.msg and i.level == "WARN" for i in rep3.issues[5]))
        self.assertFails(4, "kênh `PAYMENT → LEDGER` ghi chung một giao dịch ở Bước 3")
        self.edit(CONTRACTS, "// [C-11] LedgerModuleFacade — Value DTO; mỗi lần gọi tự mở và đóng một giao dịch ngắn trong schema ledger",
                  "// [C-11] LedgerModuleFacade — Value DTO; chạy trong giao dịch của bên gọi (ADR-99)")
        self.assertFails(4, "ADR-99 không có trong adr.md")
        self.assertFails(11, "ADR-99 không có trong adr.md")
        self.edit(CONTRACTS, "(ADR-99)", "(ADR-01)")
        self.assertClean(4, "ghi chung một giao dịch")

    def test_step4_adr_proposal_belongs_to_step4(self) -> None:
        self.edit("adr.md", "| `ADR-06` | 4.1 | Kiểu khóa chính toàn hệ thống | UUIDv7", "| `ADR-06` | 4.1 | Kiểu khóa chính toàn hệ thống | (Claude đề xuất) UUIDv7")
        rep3, _ = s3.run(self.dir)
        self.assertFalse([i for i in rep3.issues[9] if "Claude đề xuất" in i.msg])
        self.assertWarns(11, "Bước 4 đã duyệt nhưng còn nhãn (Claude đề xuất)")

    def test_direction_line_and_second_block(self) -> None:
        self.edit(DATA, "## Schema `payment` — bảng Nhóm 3", "## Schema `payment` — erDiagram Chặng 3 (tiếp)")
        self.edit(DATA, "```mermaid\nerDiagram\n    idempotency_records {", "```mermaid\nerDiagram\n    direction LR\n    idempotency_records {")
        rep, _ = chk.run(self.dir, gate=True)
        self.assertEqual([i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"], [])
        text = (self.dir / DATA).read_text(encoding="utf-8")
        text = text.replace("## Schema `payment` — erDiagram Chặng 3 (tiếp)\n", "", 1)
        (self.dir / DATA).write_text(text, encoding="utf-8")
        rep, _ = chk.run(self.dir, gate=True)
        self.assertEqual([i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"], [])

    def test_invariant_pointing_to_contract(self) -> None:
        self.edit(DATA, "| 04-flows.md: Luồng 2 |\n", "| 04-contracts.md: C-99 |\n", 1)
        self.assertFails(3, "trỏ tới C-99 nhưng 04-contracts.md không có hợp đồng đó")

    def test_invariant_flow_named_before_43(self) -> None:
        self.edit(DATA, "| `INV-LEDGER-01` | `CHECK posted_balance >= 0`; khóa dòng `accounts` `FOR UPDATE`, cộng khoản giữ hiệu lực trong giao dịch ngắn | 04-flows.md: Luồng 2 |",
                  "| `INV-LEDGER-01` | `CHECK posted_balance >= 0`; khóa dòng `accounts` `FOR UPDATE`, cộng khoản giữ hiệu lực trong giao dịch ngắn | 04-flows.md: Luồng giữ tiền |")
        self.assertFails(3, "đổi tên luồng tạm ở ô 'Ở đâu' thành số")
        self.set_step("Đang làm")
        for sub in ("4.2", "4.3", "4.4"):
            self.set_sub(sub, "Chưa làm" if sub != "4.2" else "Đang làm")
        self.assertClean(3, "đổi tên luồng tạm")

    def test_index_source_read_contract(self) -> None:
        self.edit(DATA, "| Một phần | Luồng 3: quét khoản giữ hết `HOLD_TTL` |", "| Một phần | `C-05`: màn số dư |")
        self.assertClean(7, "Truy vấn nguồn phải trỏ")
        self.edit(DATA, "| Một phần | `C-05`: màn số dư |", "| Một phần | `C-98`: màn số dư |")
        self.assertFails(7, "trỏ tới C-98 nhưng 04-contracts.md không có hợp đồng đó")

    # -- sau lần chạy thử 2, phần B
    def test_step4_question_without_substep(self) -> None:
        self.set_step("Đang làm")
        self.set_sub("4.4", "Đang làm")
        self.add_oq("| `OQ-08` | Hạn chờ quét lại sau khi hủy ca. | Bước 3 | Bước 4 — Thiết kế chi tiết | Mở |")
        self.assertWarns(10, "OQ-08: câu chặng Bước 4 còn 'Mở' mà không ghi bước con")

    def test_adr_header_not_renamed(self) -> None:
        self.edit("adr.md", "| Ràng buộc xuống Bước 4 & code |", "| Ràng buộc xuống Bước 4 |")
        self.assertFails(11, "tiêu đề cột cuối của adr.md còn 'Ràng buộc xuống Bước 4'")

    def test_error_code_split_by_br(self) -> None:
        self.edit(FLOWS, "409 TECH_IDEMPOTENCY_IN_PROGRESS<br/>", "409 TECH_IDEMPOTENCY<br/>_IN_PROGRESS<br/>")
        self.assertFails(5, "mã bị ngắt giữa chừng bởi <br/>")

    def test_dead_pointer_in_closed_question(self) -> None:
        self.edit(OQ, "Đã giải quyết — 04-flows.md: Luồng 3", "Đã giải quyết — 04-flows.md: Luồng 42")
        self.assertFails(10, "trỏ tới Luồng 42 nhưng chỗ đó không có")

    def test_cross_schema_label_with_unrelated_adr(self) -> None:
        self.edit(FLOWS, "Note over U,PR: TX 1 (payment) — chống trùng, kiểm OTP", "Note over U,PR: TX 1 (payment + recon, ADR-06) — chống trùng, kiểm OTP")
        self.assertFails(5, "ADR-06 không nhắc schema")

    def test_question_numbering_gap(self) -> None:
        self.add_oq("| `OQ-09` | Câu mới. | Bước 4 | Bước 4 (4.4) | Hoãn — để sau |")
        self.assertWarns(10, "dãy mã câu hỏi treo thiếu OQ-08")

    def test_wording_fix_needs_log_row(self) -> None:
        self.add_oq("| `OQ-08` | Nhãn Rel thiếu kênh. | Bước 4 (4.4) | Bước 1 — Bối cảnh | Đã giải quyết — sửa chữ 01-context.md: Rel khách hàng |")
        self.assertFails(10, "Nhật ký cổng duyệt chưa có dòng 'Sửa chữ Bước N'")
        path = self.dir / README
        path.write_text(path.read_text(encoding="utf-8").rstrip() + "\n| 2026-12-20 | 4 | Sửa chữ Bước 1: nhãn Rel khách hàng | — |\n", encoding="utf-8")
        self.assertClean(10, "Sửa chữ Bước N")

    def test_missing_brace_names_next_table(self) -> None:
        text = (self.dir / DATA).read_text(encoding="utf-8")
        start = text.index("    external_call_logs {")
        close = text.rindex("    }\n", 0, start)
        (self.dir / DATA).write_text(text[:close] + text[close + len("    }\n"):], encoding="utf-8")
        self.assertFails(1, "khối bảng thiếu dấu '}' đóng (trước bảng")

    def test_approved_with_44_open(self) -> None:
        self.set_sub("4.4", "Đang làm")
        self.assertFails(11, "xin duyệt khi 4.4 đang 'Đang làm'")

    # -- luật dùng từ điển khi triển khai (người dùng chốt ngày 2026-12-20)
    def test_handoff_points_to_glossary_rule(self) -> None:
        text = (self.dir / README).read_text(encoding="utf-8")
        start = text.index("Luật dùng từ điển khi triển khai")
        end = text.index("\n\n", start)
        (self.dir / README).write_text(text[:start] + text[end + 2:], encoding="utf-8")
        self.assertFails(10, "chưa có dòng 'Luật dùng từ điển khi triển khai'")

    def test_claude_md_glossary_rule(self) -> None:
        project = self.tmp / "project"
        docs = project / "docs" / "design"
        shutil.copytree(self.dir, docs)
        rep, _ = chk.run(docs)
        self.assertTrue(any("CLAUDE.md ở gốc dự án chưa có khối luật" in i.msg for i in rep.issues[10]))
        rule = (TEMPLATES / "CLAUDE-glossary-rule.md").read_text(encoding="utf-8")
        (project / "CLAUDE.md").write_text("# Dự án\n\nLuật riêng của đội.\n\n" + rule, encoding="utf-8")
        rep, _ = chk.run(docs)
        self.assertTrue(any("còn chỗ trống" in i.msg for i in rep.issues[10]))
        (project / "CLAUDE.md").write_text("# Dự án\n\n" + rule.replace("{{docs/design}}", "docs/design"), encoding="utf-8")
        rep, _ = chk.run(docs, gate=True)
        self.assertTrue(any("chưa có khối luật giữ thiết kế đồng bộ" in i.msg for i in rep.issues[10]))
        sync = (TEMPLATES / "CLAUDE-design-sync-rule.md").read_text(encoding="utf-8")
        (project / "CLAUDE.md").write_text("# Dự án\n\n" + rule.replace("{{docs/design}}", "docs/design") + "\n"
                                           + sync.replace("{{docs/design}}", "docs/design"), encoding="utf-8")
        rep, _ = chk.run(docs, gate=True)
        self.assertEqual([i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"], [])

    def test_glossary_rule_template_markers(self) -> None:
        rule = (TEMPLATES / "CLAUDE-glossary-rule.md").read_text(encoding="utf-8")
        self.assertLess(rule.index(chk.RULE_START), rule.index(chk.RULE_END))
        sync = (TEMPLATES / "CLAUDE-design-sync-rule.md").read_text(encoding="utf-8")
        self.assertLess(sync.index(chk.SYNC_START), sync.index(chk.SYNC_END))

    def test_handoff_points_to_sync_rule(self) -> None:
        text = (self.dir / README).read_text(encoding="utf-8")
        start = text.index("Luật giữ thiết kế đồng bộ khi triển khai")
        end = text.index("\n\n", start)
        (self.dir / README).write_text(text[:start] + text[end + 2:], encoding="utf-8")
        self.assertFails(10, "chưa có dòng 'Luật giữ thiết kế đồng bộ khi triển khai'")

    def test_re_review_status_softens_predecessor_check(self) -> None:
        self.set_row(README, "3", 3, "Đang làm")
        self.assertFails(11, "Bước 3 đang 'Đang làm'")
        self.set_step("Cần rà lại")
        self.assertClean(11, "Bước 3 đang 'Đang làm'")

    # -- co giãn theo quy mô, giai đoạn 1
    def replace_section(self, name: str, heading: str, body: str) -> None:
        text = (self.dir / name).read_text(encoding="utf-8")
        start = text.index(heading)
        nxt = text.find("\n## ", start + len(heading))
        end = nxt + 1 if nxt >= 0 else len(text)
        (self.dir / name).write_text(text[:start] + heading + "\n\n" + body + "\n\n" + text[end:], encoding="utf-8")

    def set_sensitive(self, value: str) -> None:
        self.edit(README, "| Giao dịch nhạy cảm | Có — chuyển tiền, giữ tiền trên số dư |", f"| Giao dịch nhạy cảm | {value} |")

    def test_concurrency_not_applicable(self) -> None:
        self.replace_section(FLOWS, "## Kiểm soát đồng thời", "Không áp dụng: thử")
        self.assertFails(6, "dự án có giao dịch nhạy cảm (Hồ sơ quy mô) nên phải có bảng 'Kiểm soát đồng thời'")
        self.set_sensitive("Không — thử")
        rep, _ = chk.run(self.dir, gate=True)
        self.assertFalse([i.msg for i in rep.issues[6] if i.level == "FAIL"])

    def test_index_table_not_applicable(self) -> None:
        self.replace_section(DATA, "## Chỉ mục vật lý (Mục 2B — chốt ở 4.3)", "Không áp dụng: thử")
        self.assertClean(7, "thiếu bảng 'Chỉ mục vật lý'")

    def test_error_table_6a_not_applicable(self) -> None:
        self.replace_section(ERRORS, "## Bảng 6A — Kiểm thực đầu vào (tầng 1)", "Không áp dụng: thử")
        self.assertClean(8, "thiếu Bảng 6A")

    def test_no_flow_with_not_applicable(self) -> None:
        text = (self.dir / FLOWS).read_text(encoding="utf-8")
        cut = text.index("## Luồng 1")
        (self.dir / FLOWS).write_text(text[:cut], encoding="utf-8")
        self.assertFails(5, "chưa có mục '## Luồng N")
        (self.dir / FLOWS).write_text(text[:cut] + "## Luồng kỹ thuật\n\nKhông áp dụng: thử\n", encoding="utf-8")
        self.assertFails(5, "dự án có giao dịch nhạy cảm (Hồ sơ quy mô) nên phải vẽ luồng")
        self.set_sensitive("Không — thử")
        self.assertClean(5, "chưa có mục '## Luồng N")
        self.assertClean(5, "giao dịch nhạy cảm")

    def test_idempotency_key_only_for_sensitive(self) -> None:
        self.edit(CONTRACTS, "// Không Idempotency-Key: hủy lần hai gặp trạng thái CANCELLED, trả DOM_ORDER_NOT_CANCELLABLE, không ghi gì thêm\n", "")
        self.assertFails(4, "C-03: lệnh ghi thiếu header Idempotency-Key")
        self.set_sensitive("Không — thử")
        self.assertClean(4, "Idempotency-Key")

    def test_sqlite_has_no_for_update(self) -> None:
        path = self.dir / DATA
        lines = path.read_text(encoding="utf-8").splitlines()
        lines = [l.replace(l.split("|")[2], " SQLite, một file ") if l.startswith("| Hệ quản trị |") else l for l in lines]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFails(6, "SQLite không có 'FOR UPDATE'")

    def test_schema_not_derivable_warns(self) -> None:
        text = (self.dir / "03-architecture.md").read_text(encoding="utf-8")
        text = text.replace("CSDL chính → schema `", "CSDL chính → `")
        (self.dir / "03-architecture.md").write_text(text, encoding="utf-8")
        self.assertWarns(1, "không suy ra được schema của từng vùng")

    # -- sửa sau lần chạy thử dự án Gọn (2026-12-20)
    def test_invariant_traced_by_val_rule(self) -> None:
        self.edit(ERRORS, "| `DOM_ACCOUNT_NOT_ACTIVE` | Tầng 2 — `INV-LEDGER-05` (Luồng 2)",
                  "| `DOM_ACCOUNT_NOT_ACTIVE` | Tầng 2 — tài khoản khóa (Luồng 2)")
        self.assertFails(9, "INV-LEDGER-05 chưa có mã DOM_*")
        self.edit(ERRORS, "thuộc danh mục ISO-4217 được hỗ trợ | `VAL_INVALID_TRANSFER_AMOUNT` |",
                  "thuộc danh mục ISO-4217 được hỗ trợ; `INV-LEDGER-05` | `VAL_INVALID_TRANSFER_AMOUNT` |")
        self.assertClean(9, "INV-LEDGER-05 chưa có mã DOM_*")

    def test_auth_codes_use_standard_status(self) -> None:
        self.edit(ERRORS, "| `DOM_ACCOUNT_NOT_ACTIVE` |",
                  "| `TECH_UNAUTHENTICATED` | Tầng 3 — xác thực (`ADR-01`) | `403` | `NO` | Không đổi |\n| `DOM_ACCOUNT_NOT_ACTIVE` |")
        self.assertFails(8, "TECH_UNAUTHENTICATED: mã chuẩn")

if __name__ == "__main__":
    unittest.main()
