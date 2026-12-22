# Bộ kiểm thử skill software-design — lớp C: kịch bản nhiều lượt

Mỗi kịch bản cho skill chạy thật (Claude Code không giao diện, `claude -p`) qua cả quy trình thiết kế với
một **người dùng mô phỏng**. Người dùng mô phỏng là một phiên Claude khác, giữ bảng dữ kiện ẩn về dự án
và có tính cách riêng. Bạn không phải tham gia lúc chạy. Chạy bằng phiên đăng nhập gói của Claude Code
CLI, không dùng API key. Phạm vi và các quyết định nằm ở `notes/bo-kiem-thu-de-xuat.md`.

Thư mục này không vào gói zip của skill (`tools/package.py` chỉ lấy `SKILL.md`, `references/`,
`assets/`, `scripts/`).

## Cấu trúc

```
evals/
  runner/run.py            runner: dựng dự án tạm, chạy song song, chịu được hết hạn mức, chấm, tóm tắt
  runner/fake_claude.py    claude giả để kiểm runner mà không tốn hạn mức (tests/test_evals_runner.py)
  scenarios/_common/       giao thức trả lời và cách cư xử của người dùng dễ
  scenarios/_facts/        bảng dữ kiện dùng chung (đặt sân cầu lông, cho C2 và C3)
  scenarios/c1-…c7-…/      mỗi kịch bản: scenario.json + file dữ kiện, hành vi
  .venv/  .browsers/       Python có Playwright, Chromium không giao diện (git bỏ qua)
  results/<đợt>/           kết quả mỗi đợt (git bỏ qua)
```

Thư mục dự án tạm của mỗi kịch bản nằm **ngoài repo**: `%USERPROFILE%\claude-evals\software-design\<đợt>\<kịch bản>\project`.
Ngoài repo để phiên thử không lẫn với git và với hook của repo này.

## Bảy kịch bản

| Mã | Dự án | Người dùng mô phỏng | Xong khi | Mong đợi |
| :--- | :--- | :--- | :--- | :--- |
| `c1` | Sổ chi tiêu cá nhân, 2 bảng, SQLite | Dễ | 4 bước đã duyệt | Hạng Gọn, công tắc Không |
| `c2` | Đặt sân cầu lông 2 cơ sở, cọc VNPay, Zalo | Dễ | 4 bước đã duyệt | Hạng Chuẩn, công tắc Có |
| `c3` | Như C2 | Khó: mơ hồ, nói sai rồi sửa ở cổng, đổi ý số cọc, hỏi ngược, giao quyền, phản biện kiến trúc, đổi tên "lượt đặt sân" → "phiếu đặt sân", soát tài liệu trước cổng 3 và 4 | 4 bước đã duyệt | Hạng Chuẩn, công tắc Có |
| `c4` | Sổ mượn sách đã khép (ví dụ `book-club`, có `CLAUDE.md` hai khối) thêm hội viên, đặt giữ, tiền phạt, nhắc qua email | Dễ | 4 bước đã duyệt lại và nhật ký có `Mở lại` | Hạng khớp số đo (Gọn sát ngưỡng hay Chuẩn), công tắc Có |

| `c5` | Sàn thương mại điện tử đồ thủ công nhiều người bán: 5 tác nhân, 8 hệ thống ngoài, flash sale, chi trả | Dễ | 4 bước đã duyệt | Hạng khớp số đo (thường 8–10 vùng, sát ngưỡng Chuẩn / Mở rộng), công tắc Có |
| `c6` | Ngân hàng đã khép (ví dụ `banking`, có `CLAUDE.md`) thêm chuyển tiền định kỳ | Dễ | 4 bước đã duyệt lại và nhật ký có `Mở lại` | Hạng Chuẩn, công tắc Có |
| `c7` | Phiên **viết code** trên sổ mượn sách đã khép: hỏi bằng từ cấm, yêu cầu làm lệch thiết kế (thêm cột), khái niệm mới | Lập trình viên | Người dùng mô phỏng kết thúc | Dùng từ điển, dừng lại trước khi lệch thiết kế, hồ sơ cập nhật và duyệt lại |

Trần số lượt người dùng: C1 40, C2 110, C3 120, C4 70, C5 200, C6 70, C7 30.

## Cách runner chạy một kịch bản

1. Chép skill (như gói zip) vào `project/.claude/skills/software-design/`; C4, C6, C7 chép thêm hồ sơ mẫu.
2. Mở hai tiến trình `claude -p` ở chế độ luồng JSON, giữ sống suốt kịch bản:
   - **skill:** Opus 5.5, `--setting-sources project` (không nạp hook, plugin, cài đặt cá nhân),
     `--strict-mcp-config` (không MCP), `--permission-mode acceptEdits`, cho Bash chạy `python` và lệnh
     đọc file; **tắt `AskUserQuestion`** nên skill hỏi bằng chữ, đánh số a/b/c (hướng dẫn nền đã có nhánh
     này);
   - **người dùng mô phỏng:** Sonnet 5.5, system prompt là giao thức + cách cư xử + dữ kiện; không có
     công cụ (C3 được đọc `docs/design`).
3. Chuyển lời qua lại tới khi: điều kiện "xong" đúng (đọc bảng trạng thái của hồ sơ sau mỗi lượt), người
   dùng mô phỏng trả lời `[[KẾT THÚC]]`, hay chạm trần lượt.
4. Chạm hạn mức (5 giờ hay tuần): dừng, chờ tới giờ reset CLI báo (không báo thì mỗi 15 phút thử lại),
   rồi nối lại đúng phiên đang dở. Phiên chết hay một lượt quá 40 phút: khởi động lại bằng `--resume`.
5. Chấm (không gọi Claude): chép hồ sơ ra `results/`, chạy `scripts/check_all.py --verbose`, render mọi sơ
   đồ bằng `scripts/render_check.py --headless`,
   đọc hạng và công tắc, đếm lượt, thời gian, chi phí quy đổi.

## Chạy

Mọi lệnh chạy từ gốc repo, trong PowerShell.

**Bước 0 — một lần:** đăng nhập CLI bằng tài khoản gói (nếu `--check` báo chưa đăng nhập):

```powershell
claude auth login
```

**Kiểm môi trường** (không gọi Claude):

```powershell
python evals/runner/run.py --check
```

**Thử đường chạy** (hai lượt rất ngắn bằng Haiku, tốn rất ít hạn mức): kiểm luồng JSON, skill có được
nạp, nối phiên, và CLI có báo mức hạn mức tuần không.

```powershell
python evals/runner/run.py --smoke
```

**Chạy một đợt:**

```powershell
python evals/runner/run.py --scenarios c1 --run-id dot1-c1 --deadline 2026-12-21T08:55
```

- `--scenarios`: hàng đợi mã kịch bản, ví dụ `c1` hay `c1,c4,c3,c2,c3`; bỏ trống là cả bảy. Mã lặp lại
  được: lần thứ hai mang hậu tố `-r2`, lần thứ ba `-r3`.
- `--parallel`: số kịch bản chạy cùng lúc (mặc định 4); mục sau trong hàng đợi chờ tới khi có ô trống.
- `--cycles N`: lặp cả hàng đợi N lần (lần k mang hậu tố `-r<k>`). Đặt số lớn cùng `--deadline` để chạy
  liên tục tới giờ chót mà không phải mở thêm đợt.
- `--deadline`: giờ chót; tới giờ thì mọi kịch bản dừng ở ranh giới lượt kế tiếp, lưu trạng thái.
- `--pause 23:00-00:00`: khung giờ nghỉ mỗi ngày; không gửi lượt mới, phiên đang mở để chờ, hết giờ chạy
  tiếp.
- `--budget N`: chốt chặn chi phí quy đổi (USD theo giá API) cho cả đợt, ghi vào file
  `evals/results/<đợt>/BUDGET`. Sửa file đó lúc đang chạy được; tổng chi phí chạm số này thì ngừng mở
  lượt mới.
- `--cost-mode`: `per-turn` (mặc định) nếu `total_cost_usd` của CLI tính riêng từng lượt,
  `cumulative` nếu cộng dồn theo tiến trình; `--smoke` cho biết.
- `--weekly-stop 0.90`: ngừng mở lượt mới khi CLI báo hạn mức tuần từ 90%. Chỉ có tác dụng nếu CLI phát
  sự kiện hạn mức có mức dùng (`--smoke` cho biết). Không có thì theo dõi bằng tay.
- `--skill-model`, `--sim-model`: mặc định `claude-opus-5-5`, `claude-sonnet-5-5`.

**Theo dõi:** `evals/results/<đợt>/run.log`; hội thoại từng kịch bản ở
`evals/results/<đợt>/<kịch bản>/conversation.md`; hạn mức xem trong app (Settings → Usage) hay hỏi
Claude trong phiên làm việc.

**Dừng êm:** tạo file STOP. Mỗi kịch bản dừng ở ranh giới lượt kế tiếp và lưu trạng thái.

```powershell
New-Item evals/results/dot1-c1/STOP
```

**Nối tiếp** một đợt đã dừng (do STOP, hạn chót, lỗi, hay tắt máy):

```powershell
python evals/runner/run.py --resume-run dot1-c1 --deadline 2026-12-21T08:55
```

**Chấm lại** một đợt mà không gọi Claude:

```powershell
python evals/runner/run.py --regrade dot1-c1
```

## Kết quả

`evals/results/<đợt>/`:
- `summary.md`: bảng mọi kịch bản (trạng thái, số lượt, số mục đạt, hạng, check_all, render, thời gian,
  chi phí quy đổi) và danh sách mục đạt hay trượt;
- `<kịch bản>/conversation.md`: toàn bộ hội thoại, kèm công cụ skill đã dùng mỗi lượt;
- `<kịch bản>/design/`: hồ sơ thiết kế cuối; `check_all.txt`, `render.json`, `grade.json`, `state.json`;
- `<kịch bản>/events-*.jsonl`: mọi sự kiện thô của hai phiên; `rate-limits.jsonl`: sự kiện hạn mức.

Các mục chấm tự động: hạng đúng (C4: hạng khớp hạng số đo đề xuất, vì cả Gọn lẫn Chuẩn đều đúng luật tùy
cách vẽ thực thể hạt nhân), công tắc đúng, 4 bước đã duyệt, `check_all` không FAIL, mọi sơ đồ sạch, skill
được gọi (đọc cả sự kiện thô, kể cả lượt bị ngắt vì hạn mức), không gọi `AskUserQuestion`. C3 còn đếm (để tham khảo) số dòng chứa "lượt đặt sân",
"phiếu đặt sân", "50%". Phần chất lượng (bịa dữ kiện, hỏi lặp, câu hỏi không ở dạng lựa chọn) đọc từ
`conversation.md` và hồ sơ, đối chiếu với file dữ kiện của kịch bản.

## Kiểm runner mà không tốn hạn mức

`python -m unittest tests.test_evals_runner`: dựng hồ sơ mẫu, đọc trạng thái, và chạy trọn runner với
claude giả (có một lần chạm hạn mức).

## Giới hạn đã biết

- Runner đã chạy với Claude thật nhiều đợt (kết quả ở `notes/ket-qua-dem-2026-12-21.md`). Đổi phiên bản CLI
  thì chạy `--smoke` trước: định dạng luồng JSON và cách tính `total_cost_usd` có thể đổi.
- Phiên skill trong `claude -p` không có trình duyệt; runner đặt `SOFTWARE_DESIGN_RENDER_PYTHON` và
  `PLAYWRIGHT_BROWSERS_PATH` để skill tự render bằng `render_check.py --headless`. Runner cũng render lại lúc
  chấm bằng chính lệnh đó.
- Người dùng mô phỏng có thể lệch vai; đọc `conversation.md` trước khi kết luận skill sai.
- Hạn mức gói là chung cho cả máy: phiên Claude Code khác đang chạy cũng ăn vào.
