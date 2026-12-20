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

    def set_step_status(self, status: str) -> None:
        lines = []
        for line in (self.dir / README).read_text(encoding="utf-8").splitlines():
            cells = line.split("|")
            if len(cells) > 4 and cells[1].strip() == "3" and "Kiến trúc" in cells[2]:
                cells[3] = f" {status} "
                line = "|".join(cells)
            lines.append(line)
        (self.dir / README).write_text("\n".join(lines) + "\n", encoding="utf-8")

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
        self.edit(ARCH, '        Container(api, "Online Core API", "Kotlin, Spring Boot", "Module: PAYMENT, LEDGER, PROFILE, RECON")\n    }',
                  '    }\n    Container(api, "Online Core API", "Kotlin, Spring Boot", "Module: PAYMENT, LEDGER, PROFILE, RECON")')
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
        self.assertFails(3, "'API chính' trong cột Container không phải tên container")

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
        self.assertWarns(8, "còn 'Mở'")  # 3.1–3.3 đã chốt: nhắc sớm, trước cổng
        self.assertFails(8, "còn 'Mở'", gate=True)
        self.set_sub("3.3", "Đang làm")
        self.assertClean(8, "còn 'Mở'")

    def test_two_stage_question_closed_with_remainder(self) -> None:
        self.edit("open-questions.md", "| Bước 3 — Kiến trúc tổng thể | Đã giải quyết — adr.md: ADR-05 |",
                  "| Bước 3 — Kiến trúc tổng thể | Đã giải quyết — domains/RECON.md; phần còn lại: OQ-01 |")
        self.assertClean(5, "không trỏ tới chỗ giải quyết", gate=True)
        self.edit("open-questions.md", "phần còn lại: OQ-01 |", "phần còn lại: OQ-99 |")
        self.assertFails(5, "không trỏ tới chỗ giải quyết", gate=True)

    def test_placeholders_quiet_while_user_chooses(self) -> None:
        self.set_sub("3.1", "Chờ người dùng chọn")
        self.edit(ARCH, 'Container(worker, "Background Worker"', 'Container(worker, "{{Tên container}}"')
        self.assertClean(9, "chỗ trống")
        self.set_sub("3.1", "Đang làm")
        self.assertWarns(9, "chỗ trống")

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
        self.set_step_status("Chờ duyệt")
        rep, code = chk.run(self.dir)
        self.assertEqual((code, rep.count("WARN"), rep.count("INFO")), (0, 0, 1))

    def test_claude_proposal_left_after_approval(self) -> None:
        self.edit(ADR, "| Gọi tra cứu trực tuyến từng lệnh |", "| (Claude đề xuất) Gọi tra cứu trực tuyến từng lệnh |")
        self.assertWarns(9, "đã duyệt nhưng còn nhãn (Claude đề xuất)")

    # -- trial 1 findings
    def test_template_placeholders_follow_progress(self) -> None:
        self.edit(ARCH, "| `PROFILE` | Supporting |", "| `{{MÃ_VÙNG}}` | {{Core}} |\n| `PROFILE` | Supporting |")
        self.assertFails(9, "chỗ trống của file mẫu chưa điền (3.2)")
        self.set_step_status("Đang làm")
        self.set_sub("3.4", "Chưa làm")
        self.set_sub("3.3", "Chưa làm")
        self.set_sub("3.2", "Chưa làm")
        rep, _ = chk.run(self.dir)
        self.assertFalse([i for i in rep.issues[9] if "chỗ trống" in i.msg])
        self.set_sub("3.2", "Đang làm")
        self.assertWarns(9, "bước con 3.2 đang làm: còn 2 chỗ trống của file mẫu")

    def test_fresh_templates_do_not_fail_at_step_entry(self) -> None:
        self.fresh_step3()
        rep, _ = chk.run(self.dir)
        self.assertEqual(rep.count("FAIL"), 0, [i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"])

    def fresh_step3(self) -> None:
        tpl = ROOT / "assets" / "templates" / "step-3"
        for name in (ARCH, ADR):
            shutil.copy(tpl / name, self.dir / name)
        readme = (self.dir / README).read_text(encoding="utf-8")
        start = readme.index("## Tiến độ Bước 3")
        end = readme.index("## Nhật ký cổng duyệt")
        progress = (tpl / "README-progress.md").read_text(encoding="utf-8")
        (self.dir / README).write_text(readme[:start] + progress + "\n" + readme[end:], encoding="utf-8")
        self.set_step_status("Đang làm")

    def test_draft_threshold_keeps_template_rels_quiet(self) -> None:
        self.fresh_step3()
        self.edit(ARCH, '    Person(actor1, "{{Tên vai trò}}", "{{Mục đích}}")',
                  '    Person(customer, "Khách hàng", "Chủ tài khoản")\n    Person(opsStaff, "Nhân viên Đối soát", "Xử lý sai lệch")')
        self.edit(ARCH, '        System_Ext(ext1, "{{Tên hệ thống ngoài}}", "{{Vai trò của nó}}")',
                  '        System_Ext(interbank, "Mạng Liên ngân hàng", "Quyết toán")\n        System_Ext(notifySvc, "Cổng Thông báo (SMS/Push)", "OTP")')
        rep, _ = chk.run(self.dir)
        self.assertEqual(rep.count("FAIL"), 0, [i.msg for items in rep.issues.values() for i in items if i.level == "FAIL"])
        self.assertFalse([i for i in rep.issues[3] if "chưa nằm trong 'Module" in i.msg])
        placeholder_warns = [i for i in rep.issues[9] if "chỗ trống" in i.msg]
        self.assertEqual(len(placeholder_warns), 1, [i.msg for i in placeholder_warns])

    def test_container_db_placeholders_belong_to_32(self) -> None:
        self.edit(ARCH, '"Schema: payment, ledger, profile, recon"', '"Schema: {{ma_vung}}"')
        self.set_step_status("Đang làm")
        for sub in ("3.4", "3.3", "3.2"):
            self.set_sub(sub, "Chưa làm")
        rep, _ = chk.run(self.dir)
        self.assertFalse([i for i in rep.issues[9] if "chỗ trống" in i.msg])

    def test_aux_store_needs_no_schema(self) -> None:
        self.edit(ARCH, '        ContainerDb(db,', '        ContainerDb(cache, "Bộ đệm", "Redis", "Khóa tạm cho PAYMENT")\n        ContainerDb(db,')
        self.assertClean(3, "Bộ đệm")

    def test_mysql_database_keyword_accepted(self) -> None:
        self.edit(ARCH, '"Schema: payment, ledger, profile, recon"', '"Database: payment, ledger, profile, recon"')
        self.assertClean(3, "Schema:")

    def test_rejected_aux_tech_contradicts_adr(self) -> None:
        self.edit(ARCH, '        ContainerDb(db,', '        ContainerQueue(bus, "Hàng đợi sự kiện", "Kafka", "Sự kiện Outbox")\n        ContainerDb(db,')
        self.edit(ARCH, '    Rel(api, db,', '    Rel(api, bus, "Đẩy sự kiện", "Kafka/TCP")\n    Rel(api, db,')
        self.assertFails(6, "ADR-03 đã loại")
        rep, _ = chk.run(self.dir)
        self.assertEqual(len([i for i in rep.issues[6] if i.level == "FAIL"]), 1)

    def test_closed_step3_question_needs_real_reference(self) -> None:
        self.edit("open-questions.md", "adr.md: ADR-05", "adr.md: ADR-99")
        self.edit(ARCH, "| `OQ-04` — kênh nhận báo cáo quyết toán |", "| Kênh nhận báo cáo quyết toán |")
        self.assertFails(5, "OQ-04 đã đóng nhưng không trỏ tới chỗ giải quyết có thật")

    def test_adr_anchor_cannot_be_dash(self) -> None:
        self.edit(ADR, "| Gọi tra cứu trực tuyến từng lệnh |", "| — |")
        self.assertFails(7, "cột này là mỏ neo")

    def test_two_domains_share_one_schema(self) -> None:
        self.edit(ARCH, "| CSDL chính → schema `profile` |", "| CSDL chính → schema `payment` |")
        self.assertFails(3, "cùng ghi vào schema `payment`")

    def test_every_container_name_in_cell_is_checked(self) -> None:
        self.edit(ARCH, "Online Core API (module `LEDGER`) + Background Worker", "Online Core API (module `LEDGER`) + Bộ chạy nên")
        self.assertFails(3, "'Bộ chạy nên' trong cột Container")

    def test_external_channel_must_be_external_level(self) -> None:
        self.edit(ARCH, "| External — tệp SFTP, Worker lấy sau `CUTOFF_WINDOW` |", "| In-Process — tệp SFTP |")
        self.assertFails(5, "cấp ranh giới phải là External")

    def test_unknown_level_fails_when_33_is_chosen(self) -> None:
        self.edit(ARCH, "| In-Process — cổng module `PROFILE`, chỉ đọc |", "| Sync — gọi hàm |")
        self.assertFails(5, "cột Cấp ranh giới phải bắt đầu bằng")

    def test_external_coverage_needs_channel_row(self) -> None:
        self.edit(ARCH, "| `PAYMENT → Cổng Thông báo (SMS/Push)` — gửi OTP, báo biến động số dư |",
                  "| Gửi OTP qua Cổng Thông báo (SMS/Push) |")
        self.assertFails(5, "hệ thống ngoài \"Cổng Thông báo (SMS/Push)\" chưa có dòng")

    def test_gate_requires_34_chosen(self) -> None:
        self.set_sub("3.4", "Đang làm")
        self.assertFails(9, "3.4 đang 'Đang làm'", gate=True)

    def test_gate_requires_step4_handoff(self) -> None:
        for qid in ("OQ-02", "OQ-03", "OQ-06", "OQ-07"):
            text = (self.dir / "open-questions.md").read_text(encoding="utf-8")
            lines = [ln for ln in text.splitlines() if not ln.startswith(f"| `{qid}` |")]
            (self.dir / "open-questions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.edit(ARCH, "| `OQ-02` — chống tạo trùng lệnh khi ứng dụng gửi lại |", "| Chống tạo trùng lệnh |")
        self.edit(ARCH, "| `OQ-03` — phát hiện khoản giữ hết `HOLD_TTL` |", "| Phát hiện khoản giữ hết hạn |")
        self.assertFails(8, "chặng 'Bước 4 — Thiết kế chi tiết (Chặng 3 Entity)'", gate=True)

    def reopen_oq05(self) -> None:
        text = (self.dir / "open-questions.md").read_text(encoding="utf-8")
        lines = []
        for line in text.splitlines():
            if line.startswith("| `OQ-05` |"):
                cells = line.split("|")
                cells[-2] = " Mở "
                line = "|".join(cells)
            lines.append(line)
        (self.dir / "open-questions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_gate_lists_open_question_of_approved_step(self) -> None:
        self.reopen_oq05()
        rep, _ = chk.run(self.dir, gate=True)
        self.assertTrue(any("OQ-05" in i.msg and i.level == "INFO" for i in rep.issues[8]))

    # -- trial 2 findings
    def test_layout_init_line_required(self) -> None:
        self.edit(ARCH, '%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%\n', "")
        self.assertFails(2, "thiếu dòng đầu %%{init")

    def test_layout_boundary_in_row(self) -> None:
        self.edit(ARCH, '$c4BoundaryInRow="1"', '$c4BoundaryInRow="2"')
        self.assertFails(2, '$c4BoundaryInRow="2"')

    def test_layout_external_declared_first(self) -> None:
        text = (self.dir / ARCH).read_text(encoding="utf-8")
        start = text.index('    Boundary(bx,')
        end = text.index("    }\n", start) + len("    }\n")
        block = text[start:end]
        text = text[:start] + text[end:]
        text = text.replace('    System_Boundary(b0,', block + '    System_Boundary(b0,')
        (self.dir / ARCH).write_text(text, encoding="utf-8")
        self.assertFails(2, "khai báo trước System_Boundary")

    def test_layout_opposite_relations(self) -> None:
        self.edit(ARCH, '    Rel(api, notifySvc, "Gửi OTP, báo biến động", "HTTPS")',
                  '    Rel(api, notifySvc, "Gửi OTP, báo biến động", "HTTPS")\n    Rel(notifySvc, api, "Báo đã gửi", "HTTPS")')
        self.assertFails(2, "hai Rel ngược chiều")

    def test_layout_duplicate_labels(self) -> None:
        self.edit(ARCH, '"Quét Outbox, HOLD_TTL, lô đối soát"', '"Đọc ghi theo schema"')
        self.assertWarns(2, "trùng với Rel")

    def test_in_process_needs_target_in_every_source_container(self) -> None:
        self.edit(ARCH, "| `RECON → PAYMENT` — lấy lệnh trong kỳ, gửi kết luận lệnh treo | In-Process (gửi kết luận, trong Online Core API) + Inter-Container — Async qua Outbox (lấy lệnh trong kỳ) |",
                  "| `RECON → PAYMENT` — lấy lệnh trong kỳ, gửi kết luận lệnh treo | In-Process — cổng module `PAYMENT` |")
        self.assertFails(5, "\"Background Worker\" chạy RECON mà không có module PAYMENT")

    def test_in_process_scoped_to_a_container_is_accepted(self) -> None:
        self.edit(ARCH, "| `RECON → PAYMENT` — lấy lệnh trong kỳ, gửi kết luận lệnh treo | In-Process (gửi kết luận, trong Online Core API) + Inter-Container — Async qua Outbox (lấy lệnh trong kỳ) |",
                  "| `RECON → PAYMENT` — lấy lệnh trong kỳ, gửi kết luận lệnh treo | In-Process — trong Online Core API |")
        self.assertClean(5, "mà không có module PAYMENT")

    def test_every_seed_handed_to_step4(self) -> None:
        self.edit("open-questions.md", "`OUTBOX_EVENT` (`payment`, `ledger`), ", "")
        self.assertFails(8, "mầm Nhóm 3 OUTBOX_EVENT chưa có trong câu hỏi treo chặng Bước 4", gate=True)

    def test_closed_pointer_must_match_a_channel(self) -> None:
        self.edit("open-questions.md", "adr.md: ADR-05", "03-architecture.md: `RECON → Mạng Liên ngân hàg`")
        self.assertFails(5, "OQ-04 đã đóng nhưng không trỏ tới chỗ giải quyết có thật")

    def test_closed_pointer_to_channel_accepted(self) -> None:
        self.edit("open-questions.md", "adr.md: ADR-05", "03-architecture.md: `RECON → Mạng Liên ngân hàng`")
        self.assertClean(5, "OQ-04")

    def test_missing_note_line_warns(self) -> None:
        self.edit(README, "Ghi chú cho bước con sau: —", "")
        self.assertWarns(9, "Ghi chú cho bước con sau")

    def test_aux_store_with_schema_warns(self) -> None:
        self.edit(ARCH, '        ContainerDb(db,', '        ContainerDb(cache, "Bộ đệm", "Redis", "Schema: payment")\n        ContainerDb(db,')
        self.assertWarns(3, "là kho phụ trợ (Redis) nhưng ghi 'Schema:'")

    def test_rejected_tech_in_residency(self) -> None:
        self.edit(ARCH, "| CSDL chính → schema `profile` | Không. |", "| CSDL chính → schema `profile` | Kafka giữ sự kiện hồ sơ |")
        self.assertFails(6, "cột Kho phụ trợ dùng Kafka nhưng ADR-03 đã loại Kafka")

    def test_seed_format(self) -> None:
        self.edit(ARCH, "| `OUTBOX_EVENT` tại schema `ledger` |", "| outbox |")
        self.assertWarns(5, "cột Mầm Nhóm 3 nên là tên UPPER_SNAKE_CASE")

    def test_main_store_without_schema_fails_after_32(self) -> None:
        self.edit(ARCH, '"Schema: payment, ledger, profile, recon"', '"Kho chính"')
        self.assertFails(3, "mô tả phải liệt kê 'Schema: …'")

    def test_gate_lists_every_stage_of_multi_stage_question(self) -> None:
        self.reopen_oq05()
        self.edit("open-questions.md", "| Bước 1 — cập nhật sơ đồ bối cảnh (mở lại khi người dùng đồng ý) |",
                  "| Bước 1 — sơ đồ bối cảnh; Bước 2 — Hồ sơ Vùng `PROFILE` |")
        rep, _ = chk.run(self.dir, gate=True)
        self.assertTrue(any("OQ-05" in i.msg and "Bước 1 và Bước 2" in i.msg for i in rep.issues[8]))

    def test_help_and_unknown_option(self) -> None:
        self.assertEqual(chk.main(["check_step3.py", "--help"]), 0)
        self.assertEqual(chk.main(["check_step3.py", "--gat"]), 2)


    # -- co giãn theo quy mô, giai đoạn 1
    def test_substep_without_fork(self) -> None:
        path = self.dir / "adr.md"
        lines = [l for l in path.read_text(encoding="utf-8").splitlines()
                 if not l.startswith(("| `ADR-03` | 3.3", "| `ADR-04` | 3.3", "| `ADR-05` | 3.3"))]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.edit("README.md", "| `ADR-03`, `ADR-04`, `ADR-05` |", "| Không có ngã rẽ: thử |")
        self.assertClean(7, "chưa có ADR nào cho bước 3.3")

    def test_isolation_level1_shared_schema(self) -> None:
        self.edit("03-architecture.md", "CSDL chính → schema `ledger`", "CSDL chính → schema `payment`")
        self.assertFails(3, "cùng ghi vào schema `payment`")
        self.edit("adr.md", "| Một cụm PostgreSQL, mỗi vùng một schema (`payment`, `ledger`, `profile`, `recon`) |",
                  "| Một cụm PostgreSQL, mức cô lập 1, chung schema `payment` |")
        self.assertClean(3, "cùng ghi vào schema")

    def test_no_ref_means_no_boundary_rule(self) -> None:
        for path in (self.dir / "domains").glob("*.md"):
            path.write_text(path.read_text(encoding="utf-8").replace("_REF", "_LINK"), encoding="utf-8")
        text = (self.dir / "03-architecture.md").read_text(encoding="utf-8")
        text = "\n".join(l for l in text.splitlines() if not l.startswith("Luật biên dữ liệu"))
        (self.dir / "03-architecture.md").write_text(text + "\n", encoding="utf-8")
        self.assertClean(4, "Luật biên dữ liệu")

    def test_matrix_not_applicable_needs_no_channels(self) -> None:
        text = (self.dir / "03-architecture.md").read_text(encoding="utf-8")
        lines = [l for l in text.splitlines() if not (l.startswith("| ") and ("Cấp ranh giới" in l or "→" in l or l.startswith("| :---")) and "Mã vùng" not in l)]
        text = "\n".join(lines)
        (self.dir / "03-architecture.md").write_text(text + "\nKhông áp dụng: thử\n", encoding="utf-8")
        self.assertFails(5, "chưa có ma trận Giao tiếp")

if __name__ == "__main__":
    unittest.main()
