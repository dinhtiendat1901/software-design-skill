# Kết quả chạy bộ kiểm thử lớp C — đêm 2026-12-20 → 2026-12-21

Skill ở commit `2c6eeba` (chưa sửa gì trong đêm). Runner `evals/runner/run.py`, skill chạy trên Opus 5.5,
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

Chạy C1, C3, C4, C5, C7 song song trên bản `d3f3573`, chờ hạn mức 5 giờ một lần (reset 12:30). Hạn mức tuần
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

Chạy C1, C4, C5 song song trên bản `0ea31b1`, không phải chờ hạn mức: cửa sổ 5 giờ 46% → 90%, hạn mức tuần
9% → 13%. Chi phí quy đổi khoảng 827 USD, riêng C5 là 753 USD.

| Kịch bản | Lượt | Đạt | Hạng | check_all (lúc chạy → chấm lại) | Sơ đồ |
| :--- | ---: | :--- | :--- | :--- | :--- |
| C1 | 13 | 7/7 | Gọn | 0 FAIL, 0 WARN | 5/5 sạch |
| C4 | 11 | 7/7 | Gọn, khớp số đo | 0 FAIL, 1 WARN (`BOOK_HOLD` có phải Nhóm 2?) | 12/12 sạch |
| C5 | 45 | 7/7 | Chuẩn (8 vùng), khớp số đo | 2 WARN → 1 WARN (15 thực thể) | 70/70 sạch |

**Bản sửa `0ea31b1` đã có tác dụng**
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
