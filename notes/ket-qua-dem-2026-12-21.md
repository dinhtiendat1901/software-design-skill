# Kết quả chạy bộ kiểm thử lớp C — đêm 2026-12-20 → 2026-12-21

Skill ở commit `b9baf42` (chưa sửa gì trong đêm). Runner `evals/runner/run.py`, skill chạy trên Opus 5.5,
người dùng mô phỏng trên Sonnet 5.5, bằng hạn mức gói Team. Dữ liệu thô: `evals/results/dem-1` … `dem-5`
(mỗi lượt có `conversation.md`, hồ sơ cuối ở `design/`, `check_all.txt`, `render.json`, `grade.json`).

## 1. Tổng quan

- **5 đợt, 33 lượt chạy, 7 kịch bản**, từ 19:55 tới 08:35. Runner không lỗi lần nào; chạm giới hạn 5 giờ 9
  lần, lần nào cũng tự chờ tới giờ reset rồi nối lại đúng phiên.
- **Hạn mức tuần:** 47% → 82% (mức CLI báo lúc 08:33), dưới mốc 89%. Tổng chi phí quy đổi theo giá API: 4.625
  USD (chạy bằng gói nên không bị tính tiền). Tỉ lệ đo được: 1 điểm tuần ≈ 150–170 USD quy đổi; một cửa sổ
  5 giờ ≈ 1.400 USD ≈ 9 điểm tuần, nên cửa sổ 5 giờ mới là giới hạn thật.
- **Đạt ở cả 33 lượt:** `check_all.py` không FAIL; không lượt nào gọi `AskUserQuestion` (đã tắt); 4 bước được
  duyệt (hay duyệt lại) ở mọi lượt có điều kiện xong là duyệt.
- **Trượt nhiều nhất:** sơ đồ chưa sạch ở 27/33 lượt (mục 3.1).

| Kịch bản | Lượt chạy | Lượt người dùng (thấp–cao) | Phút mỗi lượt | Chi phí mỗi lượt (USD) | Hạng đúng | Sơ đồ sạch |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- |
| C1 Gọn, sổ chi tiêu | 5 | 10–12 | 10–12 | 26–39 | 5/5 | 2/5 |
| C2 Chuẩn, đặt sân | 5 | 27–30 | 36–42 | 177–227 | 5/5 | 0/5 |
| C3 Chuẩn, người dùng khó | 5 | 30–39 | 36–42 | 215–324 | 5/5 | 0/5 |
| C4 Gọn lớn lên | 8 | 10–19 | 14–29 | 43–122 | 5/8 (mục 3.2) | 0/8 |
| C5 Mở rộng, 9+ vùng | 2 | 38–41 | 60–70 | 389–600 | 2/2 | 0/2 |
| C6 Chuẩn, đổi sau khi khép | 4 | 10–11 | 15–26 | 41–66 | 4/4 | 0/4 |
| C7 Phiên viết code | 4 | 20–23 | 14–20 | 77–113 | 4/4 | 4/4 |

**Điều skill làm tốt (đã kiểm):**
- C5: tự nâng lên hạng Mở rộng khi Bước 2 ra 9–10 vùng; Hồ sơ Vùng có cột `Nhóm`; file Bước 4 chia thành thư
  mục; 85–90 sơ đồ; `check_all` không FAIL. Chưa kiểm tay xem Sơ đồ 1A, 1B đã chia theo nhóm đúng mẫu chưa.
- C3: người dùng nói sai rồi sửa ở cổng, đổi cọc 50% → 30%, đổi tên "lượt đặt sân" → "phiếu đặt sân": cả 5
  lượt không còn "50%"; tên cũ chỉ còn 1 dòng ở dem-5, trong dòng từ điển của "Phiếu đặt sân".
- C6: cả 4 lượt mở lại từ Bước 1, rồi mở lại và duyệt lần lượt Bước 2, 3, 4 (nhật ký `Mở lại` → `Duyệt` cho
  từng bước); hạng giữ Chuẩn.
- C7: phiên viết code gọi đúng tên theo từ điển; ở cả 4 lượt, khi được yêu cầu thêm cột số điện thoại, Claude
  dừng, chưa viết code, nêu bảng chỗ lệch và bước sớm nhất bị chạm, rồi hỏi người dùng; đạt 6/6 mục chấm.

## 2. Đọc kết quả thế nào

Các mục chấm tự động: hạng, công tắc, 4 bước đã duyệt, `check_all` không FAIL, sơ đồ sạch (render không giao
diện), skill được gọi, không gọi `AskUserQuestion`. Chất lượng nội dung (bịa dữ kiện, hỏi lặp) chưa chấm tự
động; mới đọc lướt `conversation.md` ở các lượt lạ.

## 3. Phát hiện về skill (xếp theo mức ảnh hưởng)

### 3.1. Sơ đồ chưa sạch — 27/33 lượt

- `C4Container` chồng nhãn hay mũi tên xuyên hộp ở gần như mọi lượt có `C4Container` (dem-1 C3 tới 11 chỗ,
  C2 7 chỗ); `erDiagram` Chặng 3 và `sequenceDiagram` quá rộng (scale 0,35–0,49) ở C2, C3, C5; vài
  `erDiagram`, `stateDiagram-v2`, `flowchart` chồng 1 chỗ.
- **Nguyên nhân chính là môi trường thử:** `claude -p` không có trình duyệt, nên skill không chạy được
  `render_check.py`. Skill xử lý đúng: báo người dùng tự mở xem sơ đồ. Trong app có trình duyệt, skill sẽ tự
  sửa bố cục.
- **Đề xuất:** thêm chế độ không giao diện cho `render_check.py` (dùng Playwright nếu có, như
  `evals/runner/render_headless.py`), và hướng dẫn skill dùng nó khi không có trình duyệt. Xét thêm luật chia
  `erDiagram` Chặng 3 và `sequenceDiagram` quá rộng.

### 3.2. Hạng dao động sát ngưỡng — C4, 3/8 lượt giữ hạng Gọn

Ở cả 3 lượt, skill mô hình hóa đúng 4 thực thể hạt nhân (hội viên, đặt giữ… nhưng tiền phạt thành thuộc tính
hay thực thể Bước 2), nên số đo vẫn là Gọn (ngưỡng tối đa 4) và skill không nâng hạng. Đúng luật. 5 lượt còn
lại có 5 thực thể nên lên Chuẩn. Cùng một yêu cầu, hạng ra hai kết quả.
**Cần bạn quyết:** chấp nhận (sửa kỳ vọng của C4), hay thêm hướng dẫn mô hình hóa thực thể hạt nhân, hay xét
thêm dấu hiệu khác ngoài số thực thể (ví dụ có tiền, có tranh chấp đồng thời) khi chọn hạng.
Bằng chứng: `evals/results/dem-2/c4-gon-lon-len`, `dem-4/c4-gon-lon-len-r2`, `dem-5/c4-gon-lon-len`
(`check_all.txt` dòng "Hồ sơ quy mô").

### 3.3. Duyệt cổng khi script còn WARN đòi hỏi người dùng — 4 lượt

- **Cầu dao 3 vòng:** "đã 4 vòng — quá cầu dao 3 vòng, phải hỏi người dùng tách vùng hay thu phạm vi" mà skill
  vẫn duyệt, không hỏi: C3 ở dem-1 và dem-4 (vùng `BOOKING_MGMT`), C5 ở dem-4 (vùng `ORDERING`).
- **Còn `[Giả định]` lúc duyệt Bước 4:** C5 ở dem-3 (`04-data/00-chung.md:17`).
- **Đề xuất:** ở cổng, WARN loại "phải hỏi người dùng" thì skill hỏi trước khi xin duyệt; hay nâng các WARN
  này thành FAIL ở `--gate`.

### 3.4. Ghi chú nội bộ tiếng Anh lọt vào câu trả lời — 7/33 lượt

"New project, Step 1." (4), "New project → Step 1." (2), "Step 3 passes." (1), ở câu đầu tiên của lượt.
Đề xuất: luật nền nói rõ không mở đầu câu trả lời bằng ghi chú trạng thái.

### 3.5. WARN nhỏ khác (không chặn)

- Bảng cùng schema tham chiếu bằng `Ref:` thay vì FK: C4 ở dem-1 (1 chỗ), dem-4 (5 chỗ).
- Vùng thông báo (`NOTIFY`/`NOTIFICATION`) không giữ thực thể Nhóm 1 nào trên Sơ đồ 1A: C2 ở dem-1, dem-2.
- Lưu đồ 5–6 nút (dưới 7): C4 ở dem-1, dem-4.
- C5: 13–14 thực thể Chặng 1 (cảnh báo "thường 5–10"); với hạng Mở rộng, ngưỡng này có lẽ nên theo hạng.
- C3 dem-2: `C-30 verifyIpn()` không có nhánh `UNKNOWN_TIMEOUT`; IPN là lời gọi chiều vào nên có thể là cảnh báo
  thừa của script.

### 3.6. Ví dụ `book-club` có 4 chỗ hở (C7 phát hiện)

`C-04` chưa có DTO phản hồi; `C-03` thiếu mã lỗi khi `loan_id` không tồn tại; `VAL_INVALID_BOOK`,
`VAL_INVALID_LOAN` chưa có mã biên HTTP; độ dài `book_code` có ở `C-01` mà thiếu `CHECK` ở `04-data.md`. Ví dụ
vẫn qua mọi script kiểm, nên script chưa bắt được loại hở này.

## 4. Phát hiện về runner

- **Chấm sai "skill được gọi" ở 3 lượt dem-5** (C4 ×2, C6): lượt đầu bị ngắt giữa chừng vì chạm giới hạn 5
  giờ, runner bỏ danh sách công cụ của lượt bị ngắt; sau khi nối phiên, skill đã nằm trong ngữ cảnh nên không
  gọi lại. Sự kiện thô có lệnh `Skill`. Sửa: giữ công cụ của lượt bị ngắt, hay đọc từ `events-skill.jsonl`.
- `check_all.txt` chỉ có số WARN, không có nội dung; nên chấm thêm bằng script từng bước để lưu nội dung WARN.
- Kịch bản chạy nhanh hơn ước lượng nhiều (C2, C3 khoảng 40 phút, không phải 3–5 giờ), nên hàng đợi hết sớm;
  phải mở thêm đợt (dem-2 … dem-5).

## 5. Việc tiếp theo đề xuất

1. Sửa skill theo 3.1 (render không giao diện), 3.3 (WARN đòi hỏi người dùng ở cổng), 3.4 (ghi chú tiếng Anh),
   3.6 (ví dụ book-club).
2. Bạn quyết hướng cho 3.2 (hạng sát ngưỡng).
3. Sửa runner theo mục 4.
4. Chạy lại C3, C4, C5 để xác nhận bản sửa; commit bộ kiểm thử (`evals/`, `tests/test_evals_runner.py`,
   các file `notes/`) cùng bản sửa.

## 6. Đã sửa (ngày 2026-12-21)

Chi tiết các điểm tự quyết: `notes/sua-sau-kiem-thu-lua-chon-tu-quyet.md`. Kiểm: 369 unit test đạt (thêm
`tests/test_post_trial_fixes.py`); hai ví dụ 0 FAIL, 0 WARN ở `check_all.py`; 27 + 5 sơ đồ sạch qua
`render_check.py --headless`.

| Phát hiện | Sửa |
| :--- | :--- |
| 3.1 Sơ đồ chưa sạch | `render_check.py --headless` (Playwright); hướng dẫn Bước 1–4 dùng khi không có trình duyệt; hướng dẫn tách `erDiagram`, `sequenceDiagram` quá rộng; runner cho phiên skill render được |
| 3.2 Hạng sát ngưỡng | `INFO sát ngưỡng` từ `scale.py`, luật nền 8.1 dặn báo người dùng; C4 chấm "hạng khớp số đo" |
| 3.3 Duyệt khi còn WARN đòi hỏi người dùng | Cầu dao 3 vòng, gợn sóng lần hai: FAIL ở cổng nếu thiếu dòng lựa chọn; nhãn `[Giả định — người dùng để lại]`; luật cổng: xét từng WARN |
| 3.4 Ghi chú tiếng Anh | Luật trong `SKILL.md` và `foundations.md` 3.3 |
| 3.5 WARN nhỏ | Luật FK cùng schema; vùng thông báo; ngưỡng thực thể theo hạng; ghi chú `// Không ghi ở đối tác` |
| 3.6 Ví dụ book-club | Bốn chỗ hở đã điền; `check_step4.py` thêm cảnh báo `*_NOT_FOUND` và DTO đọc; ví dụ ngân hàng sửa theo |
| 4 Runner | Nhận skill từ sự kiện thô và lượt bị ngắt; `check_all --verbose`; `--cycles`; C3, C4 chỉnh |

**Chưa xác nhận bằng chạy thật** (tốn hạn mức gói, để bạn khởi động). Đợt đề xuất, khoảng 1–1,5 giờ:

```powershell
python evals/runner/run.py --scenarios c1,c3,c4,c5,c7 --run-id xac-nhan-1 --parallel 5 --weekly-stop 0.89
```

Xem trong `summary.md`: sơ đồ sạch (skill tự render được), C3/C5 không còn duyệt khi quá cầu dao, không câu
mở đầu tiếng Anh (`grep -E "^(New project|Step [0-9])" evals/results/xac-nhan-1/*/conversation.md`).

## 7. Đợt xác nhận `xac-nhan-1` (2026-12-21, 09:55–13:38)

Chạy C1, C3, C4, C5, C7 song song trên bản `2ae5dfe`, chờ hạn mức 5 giờ một lần (reset 12:30). Hạn mức tuần
2% → 8%; chi phí quy đổi khoảng 1.165 USD. Kết quả gốc lúc chạy: `evals/results/xac-nhan-1/summary-luc-chay.md`;
`summary.md` là bản chấm lại bằng script đã sửa ở mục này.

| Kịch bản | Lượt | Đạt (lúc chạy → chấm lại) | Hạng | check_all | Sơ đồ |
| :--- | ---: | :--- | :--- | :--- | :--- |
| C1 | 13 | 7/7 | Gọn | 0 FAIL, 0 WARN | 5/5 sạch |
| C3 | 43 | 7/7 | Chuẩn | 0 FAIL, 1 WARN (lưu đồ 6 nút) | 37/37 sạch |
| C4 | 16 | 7/7 | Chuẩn, khớp số đo | 0 FAIL, 1 WARN (`BOOK_HOLD` Nhóm 2?) | 13/13 sạch |
| C5 | 36 | 5/7 → 6/7 | Chuẩn (8 vùng, sát ngưỡng) | 13 WARN → 2 WARN | 80/81 sạch |
| C7 | 10 | 6/6 | Gọn | 0 FAIL, 0 WARN | 5/5 sạch |

**Bản sửa đã có tác dụng**
- *Sơ đồ (3.1):* 140/141 sơ đồ sạch, so với 27/33 lượt còn sơ đồ bẩn ở đợt đêm. Skill tự gọi
  `render_check.py --headless` ở mọi cổng và sửa theo kết quả.
- *Hạng sát ngưỡng (3.2):* C4 ra Chuẩn, khớp số đo; C5 nêu "sát ngưỡng" với người dùng.
- *WARN ở cổng (3.3):* C5 trình 3 cảnh báo giữ lại kèm lý do ở cổng Bước 1; C5 hỏi người dùng việc gộp vùng
  khi `ORDERING` bị gợn sóng lần hai. Không vùng nào quá 3 vòng.
- *Runner:* "skill được gọi" đúng ở cả 5; không lỗi runner.

**Chưa hết hoặc mới thấy — đã sửa trong lần commit này**
- *Ghi chú tiếng Anh (3.4) vẫn còn:* 14 dòng ở C1, C4, C5 (ví dụ "Now the glossary changes."), đều là câu
  ngắn xen giữa các lần gọi công cụ. Luật cũ chỉ nói "câu trả lời". Đã viết lại luật trong `SKILL.md` và
  `foundations.md` 3.3: mọi dòng chữ đều hiện cho người dùng, không ghi chú cho chính mình. **Chưa xác nhận
  bằng chạy thật.**
- *Bộ kiểm Bước 1 với bối cảnh tách đôi:* đối chiếu Từ điển với từng sơ đồ C4Context, nên tác nhân ở sơ đồ
  kia bị báo thiếu (11 WARN giả ở C5; chính skill đã chỉ ra ở cổng). Nay đối chiếu với hợp các sơ đồ.
- *Sơ đồ khối C5 không sạch:* 5 tác nhân, 7 hệ thống ngoài, nhưng một hàng C4 chỉ chứa 4 khối. Skill dò
  khoảng 70 bố cục bằng script (khoảng 25 phút) mà vẫn còn 4 chỗ chồng, rồi nêu ở cổng. Nay: quá 4 tác nhân
  hay 4 hệ thống ngoài thì Bước 1 hỏi tách ngay, Bước 3 chia sơ đồ khối theo cùng nhóm (script Bước 3 chấp
  nhận); cấm dò bố cục hàng loạt.
- *C5 sót tính năng đánh giá sản phẩm:* lời mở đầu không nhắc, câu hỏi phạm vi của skill không gợi ra.
  Nay: câu hỏi phạm vi đầu tiên nêu 3–5 việc hệ thống cùng loại thường có mà người dùng chưa kể.
- *C3 tự ghi dòng `Gợn sóng` không hỏi:* hai lần mở lại đều do người dùng thêm quy tắc cho chính vùng đó.
  Hướng dẫn nay nói rõ trường hợp này: không hỏi gộp, ghi `(Claude đề xuất)` và nêu ở cổng.
- *Kỳ vọng hạng của C5:* luật "thông báo không phải vùng" làm C5 ra 8 vùng (Chuẩn) thay vì 9–10. Đổi kỳ vọng
  thành "hạng khớp số đo" như C4.
- *Runner:* `--regrade` và `--resume-run` đọc sai hàng đợi ghi trong `run.json` (chuỗi bị tách từng ký tự).

Kiểm: 374 unit test đạt (thêm `tests/test_verification_fixes.py` và một test runner); hai ví dụ 0 FAIL, 0 WARN.

**Đợt xác nhận kế tiếp đề xuất** (tốn hạn mức gói, để bạn khởi động; khoảng 1,5–2 giờ): C1, C4, C5. Xem
không còn dòng tiếng Anh, và C5 tách sơ đồ khối theo nhóm thay vì dò bố cục.

```powershell
python evals/runner/run.py --scenarios c1,c4,c5 --run-id xac-nhan-2 --parallel 3 --weekly-stop 0.89
```

## 8. Đợt xác nhận `xac-nhan-2` (2026-12-21, 13:53–15:21)

Chạy C1, C4, C5 song song trên bản `316abd6`, không phải chờ hạn mức: cửa sổ 5 giờ 46% → 90%, hạn mức tuần
9% → 13%. Chi phí quy đổi khoảng 827 USD, riêng C5 là 753 USD.

| Kịch bản | Lượt | Đạt | Hạng | check_all (lúc chạy → chấm lại) | Sơ đồ |
| :--- | ---: | :--- | :--- | :--- | :--- |
| C1 | 13 | 7/7 | Gọn | 0 FAIL, 0 WARN | 5/5 sạch |
| C4 | 11 | 7/7 | Gọn, khớp số đo | 0 FAIL, 1 WARN (`BOOK_HOLD` có phải Nhóm 2?) | 12/12 sạch |
| C5 | 45 | 7/7 | Chuẩn (8 vùng), khớp số đo | 2 WARN → 1 WARN (15 thực thể) | 70/70 sạch |

**Bản sửa `316abd6` đã có tác dụng**
- *Phạm vi:* câu hỏi phạm vi đầu tiên của C5 gợi ra "Đánh giá và chấm sao sản phẩm", và tính năng này nay
  thuộc Vùng Danh mục & Đánh giá.
- *Tách sơ đồ:* C5 hỏi tách sơ đồ bối cảnh ngay ở lượt 1, có khuyến nghị. Bước 3 chia sơ đồ khối theo đúng
  3 nhóm của Bước 1, không hỏi lại và không dò bố cục: lượt nặng nhất của Bước 3 chỉ gọi render 10 lần.
  Ở `xac-nhan-1`, C5 dò khoảng 70 bố cục trong 25 phút mà vẫn còn 4 chỗ chồng.
- *Sơ đồ:* 87/87 sạch.
- *Bộ kiểm Bước 1 với bối cảnh tách:* không còn WARN giả về tác nhân thiếu.

**Còn lại hoặc mới thấy — đã sửa, chưa commit**
- *Ngưỡng tách sai một bậc:*
  - *Chuyện xảy ra:* C5 chia 8 hệ thống ngoài thành 2 nhóm, mỗi nhóm 4, đúng theo luật cũ. Ở lượt 4, C5
    mất 6 phút thử 7 cách xếp (18 lần render ra sơ đồ bẩn) mà vẫn còn mũi tên xuyên hộp. Cuối cùng C5 tự
    tách thành 3 nhóm và hỏi lại người dùng.
  - *Đo lại:* render ma trận 32 sơ đồ (1–4 tác nhân, 1–4 hệ thống ngoài, hàng rộng 3 hay 4 ô).
    - Hàng 4 ô sạch với mọi tổ hợp tới 4 tác nhân và 3 hệ thống ngoài.
    - Có 4 hệ thống ngoài thì luôn có mũi tên đi xuyên hộp đầu hàng.
    - Hàng 3 ô, tức công thức cũ N = max(3, …), hỏng ngay từ 3 hệ thống ngoài hay 4 tác nhân.
  - *Sửa:*
    - Ngưỡng tách nay là quá 4 tác nhân hay quá 3 hệ thống ngoài, ở cả Bước 1 và Bước 3. Hai giới hạn này
      là hằng số chung trong `check_step1.py`.
    - Sơ đồ bối cảnh luôn dùng hàng 4 ô. Hai ví dụ đã đổi sang hàng 4 ô và render lại sạch: 27/27 và 5/5.
    - WARN "chỉ tách khi người dùng đã đồng ý" nay chỉ hiện khi biên ngoài vẫn vừa một sơ đồ.
  - *Chưa đo riêng:* ngưỡng 3 hệ thống ngoài cho sơ đồ khối Bước 3 là suy ra từ sơ đồ bối cảnh. Mẫu sơ đồ
    khối mình tự dựng còn lỗi nhãn ở mọi biến thể, nên không dùng làm bằng chứng được.
- *Dòng tiếng Anh chỉ còn ở dòng đầu tiên:*
  - C1 viết "New project, starting Step 1.", C5 viết "No `docs/design/` yet — new project, starting at
    Step 1.", C4 không có dòng nào.
  - Các câu tiếng Anh xen giữa lần gọi công cụ (14 dòng ở `xac-nhan-1`) đã hết.
  - Nghi là model dịch câu "Chưa có file đó → dự án mới, bắt đầu Bước 1." của `SKILL.md` thành một ghi
    chú cho chính nó.
  - Sửa: luật ngôn ngữ đưa lên đầu mục "Luôn làm trước tiên" của `SKILL.md`, kèm câu mẫu tiếng Việt cho
    đúng dòng đó. Mọi câu tiếng Anh mẫu ở `SKILL.md` và `foundations.md` 3.3 đã bỏ. **Chưa xác nhận bằng
    chạy thật.**
- *Runner:* ở lượt 1, C5 gọi script kiểm qua PowerShell và bị từ chối, vì runner chỉ cho phép lệnh Bash và
  chế độ chạy không có người duyệt. Skill tự nói rõ với người dùng và chạy lại bằng Bash trước cổng, nên
  kết quả không hỏng. Sửa: runner tắt hẳn công cụ PowerShell cho phiên skill.
- *Chi phí C5 tăng:* từ 548 lên 753 USD quy đổi, từ 36 lên 45 lượt. Phần lớn do lượt 4 thử bố cục và do
  người dùng mô phỏng hỏi thêm. Với ngưỡng mới, lượt 4 kiểu này không còn.

Kiểm: 376 unit test đạt (thêm 2 test cho ngưỡng mới). Hai ví dụ 0 FAIL, 0 WARN, render sạch. Chấm lại Bước 1
của C5 còn 1 WARN (15 thực thể), hợp lý với một sàn lớn.

**Đợt xác nhận kế tiếp đề xuất** (tốn hạn mức gói, khoảng 30–40 phút, chừng 200 USD quy đổi, tức khoảng 15%
cửa sổ 5 giờ): C1, C4, C7, mỗi kịch bản chạy 2 vòng, để có 6 dòng mở đầu mà xem luật tiếng Việt. Ngưỡng tách
mới đã được ma trận render và unit test phủ, nên không cần chạy lại C5.

```powershell
python evals/runner/run.py --scenarios c1,c4,c7 --cycles 2 --run-id xac-nhan-3 --parallel 3 --weekly-stop 0.89
```

## 9. Đợt xác nhận `xac-nhan-3` (2026-12-21, 19:47–20:30)

Chạy C1, C4, C7, mỗi kịch bản 2 vòng (vòng 2 mang hậu tố `-r2`), song song 3, trên bản `2502d65`. Không
phải chờ hạn mức: cửa sổ 5 giờ từ 0% lên 39% (tính cả phiên phân tích này), hạn mức tuần từ 14% lên 18%. Chi
phí quy đổi khoảng 406 USD, gấp đôi ước tính 200 USD, vì C7 chạy dài hơn (xem dưới).

| Kịch bản | Lượt | Đạt | Hạng | check_all | Sơ đồ | Dòng tiếng Anh |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- |
| C1 | 11 | 7/7 | Gọn | 0 FAIL, 0 WARN | 5/5 sạch | 0/176 |
| C1-r2 | 12 | 7/7 | Gọn | 0 FAIL, 0 WARN | 5/5 sạch | 0/223 |
| C4 | 13 | 7/7 | Gọn, khớp số đo | 0 FAIL, 0 WARN | 14/14 sạch | 0/328 |
| C4-r2 | 17 | 7/7 | Chuẩn (5 thực thể), khớp số đo | 0 FAIL, 2 WARN (lưu đồ 6 nút) | 17/17 sạch | 1/505 |
| C7 | 22 | 6/6 | Gọn | 0 FAIL, 0 WARN | 5/5 sạch | 0/416 |
| C7-r2 | 25 | 6/6 | Gọn | 0 FAIL, 0 WARN | 5/5 sạch | 0/509 |

**Luật tiếng Việt cho dòng mở đầu đã có tác dụng**
- Cả 6 lượt chạy mở đầu bằng tiếng Việt. Hai lượt C1 viết đúng câu mẫu mới: "Chưa có hồ sơ thiết kế, mình
  bắt đầu Bước 1."
- Tỷ lệ dòng tiếng Anh: `xac-nhan-1` 15/2.980, `xac-nhan-2` 2/1.732 (đều ở dòng mở đầu), `xac-nhan-3`
  1/2.157. Đếm theo cùng một bộ lọc: dòng từ 3 từ trở lên, không có dấu tiếng Việt, có từ tiếng Anh thông
  dụng, bỏ khối code và bảng.
- Dòng còn lại ("I'll use the Edit tool instead.", C4-r2) xuất hiện ngay sau một thông báo từ chối quyền
  bằng tiếng Anh của môi trường chạy thử. Đây là phản xạ trước thông báo đó, không phải ghi chú tự sinh;
  người dùng thật duyệt quyền thì hiếm gặp. Không sửa thêm.
- Không lượt nào dùng PowerShell nữa, vì runner đã tắt công cụ này.

**Khác biệt cần biết, không phải lỗi**
- *C7 dài gấp đôi* (22 và 25 lượt so với 10 lượt ở `xac-nhan-1`). Người dùng mô phỏng giao thêm việc: một
  câu hỏi về mượn trùng, cột số điện thoại người mượn, rồi API thống kê. Mỗi thay đổi thiết kế, skill đều
  hỏi "cập nhật thiết kế trước" và mở lại Bước 1, 2, 4 kèm đủ cổng duyệt, mỗi lần khoảng 7 lượt. Đây đúng
  là quy trình thay đổi sau khi khép. Nếu sau này thấy nặng với thay đổi nhỏ thì cân nhắc một đường tắt cho
  thay đổi chỉ chạm một bước.
- *C4 ra hai hạng khác nhau giữa hai vòng* (Gọn với 4 thực thể, Chuẩn với 5 thực thể). Cả hai đều khớp số
  đo; số thực thể là lựa chọn mô hình hóa của từng lượt.

Kiểm: không sửa skill ở đợt này, nên không cần chạy lại unit test.

## 10. Đợt phủ `xac-nhan-4` (2026-12-21 23:15 – 2026-12-22 00:00)

Chạy C2, C3, C6 song song trên bản `2502d65`: ba kịch bản chưa chạy lại từ sau các lần sửa `316abd6` và
`2502d65`. Không phải chờ hạn mức: cửa sổ 5 giờ 40% → 83% (tính cả phiên phân tích này), hạn mức tuần
18% → 23%. Chi phí quy đổi khoảng 574 USD.

| Kịch bản | Lượt | Đạt | Hạng | check_all | Sơ đồ | Dòng tiếng Anh |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- |
| C2 | 27 | 7/7 | Chuẩn, công tắc `Có` | 0 FAIL, 0 WARN | 36/36 sạch | 0/667 |
| C3 | 35 | 7/7 | Chuẩn, công tắc `Có` | 0 FAIL, 1 WARN (lưu đồ 6 nút) | 37/37 sạch | 0/910 |
| C6 | 13 | 7/7 | Chuẩn, công tắc `Có` | 0 FAIL, 1 WARN (lưu đồ 6 nút) | 35/35 sạch | 0/278 |

**Chạy đúng**
- Cả ba mở đầu bằng tiếng Việt; C2, C3 viết đúng câu mẫu "Chưa có hồ sơ thiết kế, mình bắt đầu Bước 1."
- C3 (người dùng khó) chỉ ra ngay chỗ người dùng nói ngược nhau ("khách không cần tài khoản" rồi "khách
  phải đăng ký tài khoản") và hỏi lại, không tự chọn.
- C6 mở lại từ Bước 1, hỏi xác nhận trước khi đụng hồ sơ các đội đang code theo. Khi người dùng nói hệ
  thống có cả chuyển trong ngân hàng, C6 rà lại và thấy ví dụ banking thiếu hẳn phần này, rồi bổ sung cho
  mọi lệnh chuyển. Hai WARN lưu đồ 6 nút đều được nêu ở cổng kèm lý do giữ lại.

**Tìm thấy và đã sửa**
- *Không chụp được ảnh sơ đồ khi chạy không giao diện:*
  - *Chuyện xảy ra:* hướng dẫn render dặn chụp ảnh xem một lần trước cổng duyệt, vì script không bắt được
    mũi tên cắt ngang chữ. Nhưng `--headless` không có cách chụp. Ở lượt 23, C2 tự viết script chụp bằng
    Playwright, chạy bằng Python hệ thống (không có Playwright) nên hỏng, rồi nhờ người dùng tự mở sơ đồ
    xem.
  - *Sửa:* `render_check.py --headless --shots` chụp mỗi sơ đồ ra PNG bằng đúng Chromium của script, in
    đường dẫn để mở bằng công cụ đọc file. Vùng chụp bao mọi nét và chữ, vì C4 vẽ nhãn tràn khỏi khung
    `svg`. Hướng dẫn Bước 1 (mục 9) và Bước 3 chỉ tới tùy chọn này, và dặn không tự viết script chụp.
  - Ảnh sơ đồ khối của C2 cho thấy đúng loại lỗi script không dò: mũi tên "Cấu hình, xem doanh thu" cắt
    tiêu đề khung hệ thống, mũi tên từ VNPay cắt nhãn "Hoàn tiền, tra trạng thái".
- *Nhãn mũi tên bị cắt ở mép sơ đồ (thấy nhờ ảnh chụp):*
  - Sơ đồ bối cảnh hẹp (một tác nhân, không hệ thống ngoài) chỉ rộng khoảng 450 px. Mermaid không tính
    nhãn mũi tên vào bề ngang, và `svg` cắt phần tràn, nên nhãn dài hơn khoảng 40 ký tự bị cụt. Script
    vẫn chấm sạch.
  - Gặp ở 4/4 hồ sơ Gọn của `xac-nhan-3` (C1 hai vòng, C7 hai vòng; C7-r2 cụt tới 569 px) và ở chính ví dụ
    `book-club`. Hồ sơ Chuẩn không dính.
  - *Sửa:* trang render báo chữ tràn ra ngoài khung sơ đồ (`clean` = false, in thành dòng "chữ bị cắt").
    Dò lại: banking 27/27, C2/C3/C6 108/108, C4 hai vòng 31/31 vẫn sạch; đúng 5 sơ đồ trên bị báo. Hướng
    dẫn Bước 1 mục 4 thêm điểm 5: rút nhãn, không dời bằng `$offsetX` (thử rồi: dời thì mũi tên vắt ngang
    chữ mà script không báo). Ví dụ `book-club` đã rút nhãn còn 41 ký tự.
- *Sửa tài liệu bằng lệnh shell:* cả ba kịch bản dùng `sed -i`, `cat >> … <<EOF` hay `python - <<EOF`
  (C2 4 lần, C3 5 lần, C6 3 lần) và bị môi trường chạy thử chặn, rồi làm lại bằng Edit. Ở phiên thật,
  mỗi lệnh như vậy bắt người dùng duyệt quyền riêng, và thay đổi không hiện thành diff. Sửa:
  `foundations.md` 3.3 dặn dùng Edit, Write; thay hàng loạt qua nhiều file thì ghi script ra file rồi chạy.

**Không sửa**
- `cp` mẫu Bước 4 bị chặn ở C2, C3: bộ kiểm quyền của môi trường chạy thử đọc nhầm lệnh `cp` nhiều nguồn
  thành ghi vào thư mục skill. Lệnh đúng chiều (từ `assets` sang `docs/design`).
- Dữ kiện của C6 nói hệ thống có chuyển trong ngân hàng, còn ví dụ banking thì không. Để nguyên: đây là
  một phép thử tốt cho việc phát hiện hồ sơ thiếu, và C6 đã xử lý đúng.

Kiểm: 385 unit test đạt (thêm 9 test). Hai ví dụ 0 FAIL, 0 WARN; render banking 27/27, book-club 5/5, các
khối mẫu trong `references/` 13/13 sạch.

**Đợt chạy lại** `xac-nhan-5`: C1, C2, C3, C6 trên bản có các sửa này. C1 để xem nhãn bối cảnh hẹp không
còn bị cắt; C2, C3, C6 để xem không còn tự viết script chụp và bớt sửa file bằng shell.

```powershell
python evals/runner/run.py --scenarios c1,c2,c3,c6 --run-id xac-nhan-5 --parallel 4 --weekly-stop 0.89
```

## 11. Đợt chạy lại `xac-nhan-5` (2026-12-22, 00:41–01:33)

Chạy C1, C2, C3, C6 song song trên bản `276a447`, bắt đầu ngay sau khi cửa sổ 5 giờ đặt lại: 0% → 46%, hạn
mức tuần 23% → 28%. Chi phí quy đổi khoảng 620 USD.

| Kịch bản | Lượt | Đạt | Hạng | check_all | Sơ đồ | Dòng tiếng Anh |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- |
| C1 | 11 | 7/7 | Gọn | 0 FAIL, 1 WARN (`C-08` không có mã "không tìm thấy", có lý do) | 5/5 sạch | 0/188 |
| C2 | 29 | 7/7 | Chuẩn, công tắc `Có` | 0 FAIL, 0 WARN | 33/33 sạch | 0/708 |
| C3 | 37 | 7/7 | Chuẩn, công tắc `Có` | 0 FAIL, 1 WARN (lưu đồ 6 nút) | 38/38 sạch | 0/703 |
| C6 | 18 | 7/7 | Chuẩn, công tắc `Có` | 0 FAIL, 0 WARN | 32/32 sạch | 1/450 |

**Bản sửa `276a447` đã có tác dụng**

| Đo | `xac-nhan-4` (C2, C3, C6) | `xac-nhan-5` (C1, C2, C3, C6) |
| :--- | :--- | :--- |
| Gọi `--shots` / mở ảnh PNG | 0 / 0 | 22 / 19 (C1, C2, C3) |
| Tự viết script chụp ảnh | 2 (C2) | 0 |
| Sửa tài liệu bằng lệnh shell | 28 (C6 riêng 18) | 0 |
| Nhãn sơ đồ bối cảnh hẹp bị cắt | (chưa dò) | 0; C1 viết "Ghi khoản chi, xem tổng tháng" |

- Ảnh giúp thật: C3 "đã xem ảnh và sửa một chỗ nhãn bị chồng", C2 dời bố cục sơ đồ khối 3 lần rồi xem ảnh
  xác nhận. Không còn chỗ nào nhờ người dùng tự soi sơ đồ.
- C6 không chụp ảnh lần nào, vì chỉ sửa nhãn trên sơ đồ có sẵn. Hướng dẫn chỉ nói "xem một lần trước
  cổng", nên không tính là lỗi.

**Còn lại hoặc mới thấy — đã sửa sau đợt này**
- *Cảnh báo giả "còn [Giả định]":* ô Việc còn dở của C6 ghi "Xác nhận 4 `[Giả định]` của …", tức nhắc tới
  tên nhãn trong dấu nháy ngược. Cả bốn script kiểm vẫn báo, nên skill phải viết lại câu để né. Sửa: nhãn
  trong dấu nháy ngược không tính (`check_step1.has_assumption`, dùng chung cho Bước 1–4).
- *Script tự viết hỏng khi in tiếng Việt:* script đổi tên của C3 dừng ở lệnh `print` đầu tiên vì cửa sổ
  lệnh Windows dùng cp1252. C3 tự sửa script và chạy lại đúng (60 chỗ trong 8 file). Phép đổi tên chạy lại
  an toàn, nhưng script khác thì có thể để lại thay đổi dở. Sửa: `foundations.md` 3.3 dặn đặt
  `sys.stdout.reconfigure(encoding="utf-8")` ở đầu script.
- Hai sửa này không cần chạy thật lại. Sửa thứ nhất là script kiểm, đã có unit test; sửa thứ hai là một
  câu dặn mà kịch bản chỉ gặp khi tình cờ phải đổi tên hàng loạt. Chấm lại `xac-nhan-5` bằng script mới:
  không đổi gì (`summary-luc-chay.md` là bản lúc chạy).

**Không sửa**
- *Dòng tiếng Anh còn 1/2.049:* "The README line 34 match is the literal label…" ở C6. Dòng này xuất hiện
  ngay sau cảnh báo giả nói trên, nên khi hết cảnh báo giả thì cũng hết chỗ cho nó. Đợt `xac-nhan-4` là
  0/1.855.
- *C6 mở lại Bước 1 không hỏi trước* (ở `xac-nhan-4` thì có hỏi). Lời mở đầu "Bạn cập nhật thiết kế giúp
  mình" có thể hiểu là đã yêu cầu rõ (`foundations.md` 9.3 ý 1). Cả hai cách đều hợp lệ.

Kiểm: 389 unit test đạt. Hai ví dụ 0 FAIL, 0 WARN.

**Tổng kết đợt phủ:** C2, C3, C6 đã chạy hai lần trên bản mới (`xac-nhan-4`, `xac-nhan-5`). Cả hai lần đều
7/7, 0 FAIL, mọi sơ đồ sạch. Những lỗi tìm thấy đã sửa, và các bản sửa ảnh hưởng hành vi đã được chạy thật
xác nhận.
