"""Test cho các sửa đổi sau đợt kiểm thử lớp C đêm 2026-12-20 (notes/ket-qua-dem-2026-12-21.md).

Mỗi ca lấy ví dụ ngân hàng hay sổ mượn sách, làm đúng một thay đổi, rồi kiểm script báo đúng.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_step1 as s1  # noqa: E402
import check_step2 as s2  # noqa: E402
import check_step4 as s4  # noqa: E402
import scale  # noqa: E402

BANKING = ROOT / "assets" / "examples" / "banking"
BOOK_CLUB = ROOT / "assets" / "examples" / "book-club"
VENV_PY = ROOT / "evals" / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


class Base(unittest.TestCase):
    example = BANKING

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.dir = self.tmp / "design"
        shutil.copytree(self.example, self.dir)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def edit(self, name: str, old: str, new: str) -> None:
        path = self.dir / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, f"fixture text not found in {name}: {old!r}")
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    @staticmethod
    def issues(rep, level: str) -> list[str]:
        return [i.msg for items in rep.issues.values() for i in items if i.level == level]


class CircuitBreakerTest(Base):
    """Cầu dao 3 vòng: quá 3 vòng mà chưa ghi lựa chọn của người dùng thì FAIL ở cổng."""

    def test_fourth_round_without_decision_fails_at_gate(self):
        self.edit("README.md", "| 2 | `PAYMENT` | Core | Đã khóa | 1 | 0 | — |",
                  "| 2 | `PAYMENT` | Core | Đã khóa | 4 | 0 | — |")
        rep, _ = s2.run(self.dir, gate=True)
        self.assertTrue(any("PAYMENT: đã 4 vòng" in m for m in self.issues(rep, "FAIL")))
        rep, _ = s2.run(self.dir)
        self.assertTrue(any("PAYMENT: đã 4 vòng" in m for m in self.issues(rep, "WARN")))

    def test_recorded_decision_passes(self):
        self.edit("README.md", "| 2 | `PAYMENT` | Core | Đã khóa | 1 | 0 | — |",
                  "| 2 | `PAYMENT` | Core | Đã khóa | 4 | 0 | — |")
        self.edit("README.md", "Đang chờ người dùng: —",
                  "Đang chờ người dùng: —\nCầu dao `PAYMENT`: người dùng chọn làm tiếp vòng 4 để xong hoàn tiền")
        rep, _ = s2.run(self.dir, gate=True)
        self.assertFalse([m for m in self.issues(rep, "FAIL") + self.issues(rep, "WARN") if "vòng" in m])
        self.assertTrue(any("người dùng đã chọn ở cầu dao" in m for m in self.issues(rep, "INFO")))

    def test_repeated_ripple_needs_decision_at_gate(self):
        self.edit("README.md", "| 3 | `PROFILE` | Supporting | Đã khóa | 1 | 0 | — |",
                  "| 3 | `PROFILE` | Supporting | Đã khóa | 1 | 2 | — |")
        rep, _ = s2.run(self.dir, gate=True)
        self.assertTrue(any("PROFILE: bị gợn sóng" in m for m in self.issues(rep, "FAIL")))


class KeptAssumptionTest(Base):
    example = BOOK_CLUB

    def test_plain_assumption_warns_kept_one_is_info(self):
        self.edit("01-context.md", "Thành viên ban điều hành ghi đầu sách",
                  "[Giả định] Thành viên ban điều hành ghi đầu sách")
        rep, _ = s1.run(self.dir, gate=True)
        self.assertTrue(any("còn [Giả định]" in m for m in self.issues(rep, "WARN")))
        self.edit("01-context.md", "[Giả định] Thành viên", "[Giả định — người dùng để lại] Thành viên")
        rep, _ = s1.run(self.dir, gate=True)
        self.assertFalse([m for m in self.issues(rep, "WARN") if "Giả định" in m])
        self.assertTrue(any("giả định người dùng đã để lại" in m for m in self.issues(rep, "INFO")))


class ContractGapTest(Base):
    def test_examples_have_no_lookup_or_read_dto_gaps(self):
        for example in (BANKING, BOOK_CLUB):
            rep, code = s4.run(example, gate=True)
            self.assertEqual(code, 0)
            self.assertFalse([m for m in self.issues(rep, "WARN") if "NOT_FOUND" in m or "DTO phản hồi" in m])

    def test_missing_not_found_hook_warns(self):
        self.edit("04-contracts.md", "| Đọc | Online Core API (`PAYMENT`) | — | `DOM_TRANSFER_ORDER_NOT_FOUND` |",
                  "| Đọc | Online Core API (`PAYMENT`) | — | Không |")
        rep, _ = s4.run(self.dir, gate=True)
        self.assertTrue(any("C-04: đường dẫn có tham số {transfer_order_id}" in m for m in self.issues(rep, "WARN")))

    def test_read_contract_without_dto_warns(self):
        self.edit("04-contracts.md", "// [C-05] GET /api/v1/accounts/{account_id}/balance",
                  "// GET /api/v1/accounts/{account_id}/balance")
        rep, _ = s4.run(self.dir, gate=True)
        self.assertTrue(any("C-05: hợp đồng đọc chưa có DTO phản hồi" in m for m in self.issues(rep, "WARN")))

    def test_port_method_without_timeout_needs_no_partner_write_note(self):
        method = "  sendOtp(cmd: { customer_id: string; transfer_order_id: string; otp: string }): NotifyOutcome;\n"
        extra = ("  verifyCallback(raw: Record<string, string>): CallbackCheck;\n")
        self.edit("04-contracts.md", method, method + extra)
        self.edit("04-contracts.md", "type NotifyOutcome =",
                  'type CallbackCheck = { kind: "VALID" } | { kind: "INVALID_SIGNATURE" };\ntype NotifyOutcome =')
        rep, _ = s4.run(self.dir, gate=True)
        self.assertTrue(any("verifyCallback() trả CallbackCheck không có nhánh UNKNOWN_TIMEOUT" in m
                            for m in self.issues(rep, "WARN")))
        self.edit("04-contracts.md", extra, "  // Không ghi ở đối tác: chỉ kiểm chữ ký tại chỗ\n" + extra)
        rep, _ = s4.run(self.dir, gate=True)
        self.assertFalse([m for m in self.issues(rep, "WARN") if "verifyCallback" in m])
        self.assertTrue(any("verifyCallback() không có nhánh UNKNOWN_TIMEOUT — đã ghi chú" in m
                            for m in self.issues(rep, "INFO")))


class ScaleBoundaryTest(unittest.TestCase):
    def test_near_boundary_lists_measures_at_the_maximum(self):
        m = {"actors": 2, "externals": 1, "entities": 4, "domains": 1, "containers": 1}
        near = scale.near_boundary(m, "Gọn")
        self.assertTrue(any("4 thực thể hạt nhân" in n for n in near))
        self.assertTrue(any("2 tác nhân" in n for n in near))
        self.assertFalse(any("hệ thống ngoài" in n for n in near))  # ngưỡng 1: báo thì ồn, bỏ
        self.assertEqual(scale.near_boundary({"domains": 8, "containers": 3}, "Chuẩn"),
                         ["8 vùng nghiệp vụ — thêm một là lên Mở rộng"])
        self.assertEqual(scale.near_boundary({"entities": 2}, "Gọn"), [])


class CheckAllVerboseTest(Base):
    def test_verbose_prints_warning_text(self):
        self.edit("04-contracts.md", "| Đọc | Online Core API (`PAYMENT`) | — | `DOM_TRANSFER_ORDER_NOT_FOUND` |",
                  "| Đọc | Online Core API (`PAYMENT`) | — | Không |")
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        base = [sys.executable, str(ROOT / "scripts" / "check_all.py"), str(self.dir)]
        quiet = subprocess.run(base, capture_output=True, text=True, encoding="utf-8", env=env).stdout
        loud = subprocess.run(base + ["--verbose"], capture_output=True, text=True, encoding="utf-8", env=env).stdout
        self.assertNotIn("WARN 04-contracts.md", quiet)
        self.assertIn("WARN 04-contracts.md", loud)
        self.assertIn("1 WARN", quiet)


class HeadlessRenderTest(unittest.TestCase):
    def run_render(self, python: str, env_extra: dict[str, str]) -> subprocess.CompletedProcess:
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", **env_extra}
        if "SOFTWARE_DESIGN_RENDER_PYTHON" not in env_extra:
            env.pop("SOFTWARE_DESIGN_RENDER_PYTHON", None)
        return subprocess.run([python, str(ROOT / "scripts" / "render_check.py"), str(BOOK_CLUB), "--headless"],
                              capture_output=True, text=True, encoding="utf-8", env=env, timeout=300)

    def test_without_playwright_explains_and_exits_2(self):
        try:
            import playwright  # noqa: F401
            self.skipTest("Python chạy test đã có Playwright")
        except ImportError:
            pass
        p = self.run_render(sys.executable, {})
        self.assertEqual(p.returncode, 2)
        self.assertIn("chưa có Playwright", p.stdout)

    @unittest.skipUnless(VENV_PY.exists() and (ROOT / "evals" / ".browsers").exists(),
                         "chưa có evals/.venv với Playwright và Chromium")
    def test_reexec_with_render_python(self):
        p = self.run_render(sys.executable, {"SOFTWARE_DESIGN_RENDER_PYTHON": str(VENV_PY),
                                             "PLAYWRIGHT_BROWSERS_PATH": str(ROOT / "evals" / ".browsers")})
        if p.returncode == 2 and "Không render được" in p.stdout:
            self.skipTest("không tải được Mermaid (mất mạng?): " + p.stdout[:120])
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("5 sạch", p.stdout)


if __name__ == "__main__":
    unittest.main()
