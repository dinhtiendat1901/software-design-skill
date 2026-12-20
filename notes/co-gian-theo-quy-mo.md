# Co giãn theo quy mô dự án — rà soát và phương án

Ngày 2026-12-20. Bản rà soát dựa trên việc đọc hướng dẫn (`references/`), mẫu (`assets/templates/`) và
code các script kiểm (`scripts/`) ở commit `0edf386`. Chưa chạy thử một dự án rất nhỏ hay rất lớn qua cả
4 bước; các con số về số lượt hỏi là ước lượng từ hướng dẫn và từ các lần chạy thử trước.

## 1. Kết luận

Skill hiện được thiết kế cho **một cỡ dự án**: vừa, khoảng 3–6 vùng nghiệp vụ, 1–7 container (ví dụ
ngân hàng 4 vùng, nha khoa 4 vùng, nhà xe 4 vùng). Nó có vài chỗ co giãn rời rạc:
- Bước 2: lưu đồ và vòng đời có bộ lọc, có dòng thoát "Không có quy trình qua bộ lọc".
- Bước 3.1: luật "chống vống kiến trúc" luôn đặt phương án gọn làm mốc.
- Bước 3.2: tự suy ra cấu hình lưu trữ, cho phép hạ xuống mức cô lập 1 khi "MVP rất nhỏ".
- Bước 4: chỉ vẽ luồng trọng yếu, bảng Nhóm 3 chỉ có khi có mầm.

Nhưng không có một **biến quy mô** nào được hỏi, ghi lại và đọc bởi các bước. Số bước, số cổng duyệt,
danh sách đầu ra và các kiểm tra của script là cố định. Hệ quả:
- **Dự án rất nhỏ** (ví dụ 2 bảng, 4–5 cột mỗi bảng) vẫn đi đủ 4 bước, khoảng 10–12 điểm dừng, 12–13
  file, 8–10 sơ đồ. Vài chỗ script ép làm điều vô nghĩa hay mâu thuẫn với chính hướng dẫn (mục 2).
- **Dự án lớn** (10+ vùng, nhiều hệ thống con) đụng giới hạn "một sơ đồ, một bảng, một file cho cả hệ
  thống" (mục 3), và Bước 2 kéo rất dài vì làm tuần tự từng vùng.

## 2. Chỗ cứng với dự án nhỏ

Ví dụ xuyên suốt: ứng dụng ghi chú cá nhân, 2 bảng (`NOTE`, `TAG`), 1 tác nhân, không hệ thống ngoài,
không tiền, không tranh chấp đồng thời.

| # | Chỗ cứng | Ở đâu | Hệ quả với dự án 2 bảng |
| :--- | :--- | :--- | :--- |
| N1 | Luôn đủ 4 bước, 4 cổng duyệt; Bước 2 thêm điểm duyệt bản đồ vùng | `SKILL.md` bảng bước; `foundations.md` mục 4; `step-2` mục 3c | 5 lần duyệt chính thức cho một ứng dụng một màn hình |
| N2 | Bước 2 bắt buộc Sơ đồ 1A, Sơ đồ 1B, Hồ sơ Vùng, điểm duyệt Mục 1 | `step-2` mục 2; `check_step2.py` (FAIL khi thiếu 1A, 1B) | Một vùng duy nhất vẫn phải có sơ đồ ranh giới và sơ đồ trao đổi một nút, không mũi tên |
| N3 | Bước 3.1 là điểm dừng bắt buộc với bảng đánh đổi 2–3 phương án | `step-3` mục 3b, 4 | Đáp án hiển nhiên (một tiến trình, một CSDL) vẫn phải bày bảng và chờ chọn |
| N4 | Mỗi bước con 3.1, 3.2, 3.3 phải có ít nhất một ADR | `step-3` mục 10; `check_step3.py:283` (FAIL) | Ép viết ADR cho bước không có ngã rẽ thật (3.3 không có kênh nào) |
| N5 | Dòng "Luật biên dữ liệu" cho `_REF` và ADR nhắc `_REF` | `check_step3.py:519–527` (FAIL / WARN) | Một vùng thì không có `_REF` nào, vẫn phải ghi |
| N6 | Mức cô lập 1 (chung schema) được cho phép nhưng script cấm hai vùng chung schema | `step-3` mục 5 ý 3 ↔ `check_step3.py:507–511` (FAIL "phá Single-Writer") | Hướng dẫn và script mâu thuẫn khi MVP nhỏ có từ 2 vùng |
| N7 | Ma trận Giao tiếp bắt buộc | `check_step3.py:537` | Không có kênh nào vẫn phải có bảng |
| N8 | Bước 4 bắt buộc ít nhất một `sequenceDiagram` | `check_step4.py:846` (FAIL) | Hướng dẫn nói chỉ vẽ luồng trọng yếu, nhưng không có lối thoát như Bước 2; ứng dụng CRUD phải vẽ một luồng gượng |
| N9 | Bước 4 bắt buộc bảng Kiểm soát đồng thời, bảng Chỉ mục, bảng chỉ mục hợp đồng, vỏ lỗi JSON đủ 6 khóa, Bảng 6A, 6B | `check_step4.py:656, 747, 970, 999, 1007, 1021` | Bộ đồ nghề cho hệ thống có tiền và tranh chấp, áp nguyên cho ứng dụng ghi chú |
| N10 | Mọi lệnh ghi phải có `Idempotency-Key` hay một dòng lý do miễn | `step-4` mục 5, 10; `check_step4.py` | Mỗi API thêm/sửa/xóa ghi chú cần một dòng miễn |
| N11 | SQLite chỉ được nhắc tên | `step-3` mục 5; `step-4` mục 6, 8 | Bảng kiểu dữ liệu không có SQLite; `FOR UPDATE`, `SKIP LOCKED` không dùng được trên SQLite |
| N12 | Câu xác nhận ở 4.1, sau 4.3, lượt đóng sổ câu treo | `step-4` mục 3b, 13 | Thêm 3 điểm dừng cho quyết định gần như không có |
| N13 | Script đọc schema từ chữ `schema x` / `database x` ở bảng Cư trú | `check_step4.py` `load_architecture` | Mức cô lập 1 ghi "chung schema" thì script không suy ra được schema, nên lặng lẽ bỏ qua đối chiếu thực thể ↔ bảng (kiểm tra yếu đi mà không báo) |

Ước lượng chi phí hiện tại cho dự án 2 bảng: khoảng 10–12 điểm dừng chờ người dùng, 12–13 file
(gồm `CLAUDE.md`), 8–10 sơ đồ Mermaid. Phần lớn đầu ra Bước 3–4 là khung trống ghi "không có".

## 3. Chỗ cứng với dự án lớn

| # | Chỗ cứng | Ở đâu | Hệ quả với 10+ vùng |
| :--- | :--- | :--- | :--- |
| L1 | Một `C4Context` cho cả hệ thống; tối đa 4 khối một hàng; quy tắc dời nhãn cho 4 tác nhân | `step-1` mục 4 | Hệ sinh thái 8 tác nhân, 6 hệ thống ngoài thành sơ đồ chật, nhãn chồng |
| L2 | Sơ đồ 1A, 1B: một sơ đồ cho cả hệ thống | `step-2` mục 2 | 12 vùng, 40 thực thể trên một 1A; 1B thành mạng nhện, sơ đồ quá rộng |
| L3 | Bước 2 làm tuần tự từng vùng, khoảng 7 lượt mỗi vùng | `step-2` mục 3–10; lần chạy thử: 28–30 lượt cho 4 vùng | 12 vùng ước khoảng 80–90 lượt, nhiều phiên; không có cách chia vùng cho nhiều phiên làm song song |
| L4 | Một `C4Container`, một bảng Cư trú, một ma trận Giao tiếp, một bảng ADR | `step-3` mục 2 | 7 container đã cần 2–4 lần dời nhãn; 20 container hay vài hệ thống con không vẽ được trên một sơ đồ |
| L5 | `04-data.md`, `04-contracts.md`, `04-flows.md`, `04-errors.md` mỗi thứ một file | `step-4` mục 2 | 12 schema, 100+ hợp đồng, 30 luồng trong 4 file khổng lồ; khó đọc, khó sửa đồng thời |
| L6 | Một `open-questions.md`, một `README.md` trạng thái | `foundations.md` mục 2 | Hàng trăm câu treo, nhật ký dài; mục tiến độ Bước 2 một bảng cho mọi vùng |
| L7 | Giả định một hệ thống | `step-1` mục 4 ("chỉ tách khi hệ sinh thái quá lớn, hỏi trước") | Không có cách tổ chức nhiều hệ thống con (mỗi hệ thống một bộ hồ sơ, một tầng tổng quan) |
| L8 | Từ điển Tầng 1 tối đa 8 `Domain Concept` | `step-1` mục 5 | Ổn cho dự án lớn (khái niệm đi xuống Tầng 2); không phải chỗ cứng thật |

## 4. Chỗ cứng chung (mọi quy mô)

- **Không có điểm đo quy mô.** Không bước nào hỏi hay suy ra "dự án này cỡ nào", nên không có chỗ để
  rẽ nhánh.
- **Script không biết điều gì là "không áp dụng".** Chỉ Bước 2 có dòng thoát chuẩn ("Không có quy
  trình qua bộ lọc"). Ở Bước 3–4, đầu ra hoặc có đủ, hoặc FAIL; không có cách ghi "không áp dụng vì …"
  để script chấp nhận.
- **Mức nghiêm cố định theo kiểu hệ thống có tiền.** Các luật mạnh nhất của Bước 4 (`UNKNOWN_TIMEOUT`,
  khóa, `Idempotency-Key`, vỏ lỗi đầy đủ) bật cho mọi dự án, không theo dấu hiệu rủi ro.

## 5. Phương án co giãn

### 5.1. Nguyên tắc

1. **Quy mô là một quyết định được ghi lại**, như hệ quản trị hay phong cách kiến trúc: Claude đề xuất
   từ dữ kiện đo được, người dùng chốt bằng một câu hỏi lựa chọn, ghi vào `README.md`. Mọi bước và mọi
   script đọc giá trị này.
2. **Hai lớp co giãn:**
   - *Hạng quy mô* (Gọn / Chuẩn / Mở rộng) quyết định khung: số bước, số cổng, cách chia file.
   - *Công tắc theo dấu hiệu* quyết định từng bộ luật, độc lập với hạng: có tiền hay giữ chỗ → bật khóa
     đồng thời, `Idempotency-Key`, `UNKNOWN_TIMEOUT`; có hệ thống ngoài → cổng đối tác; có tiến trình
     nền → Outbox. Dự án nhỏ mà có tiền vẫn được bảo vệ đủ; dự án lớn mà chỉ đọc thì không bị ép.
3. **Mọi đầu ra không áp dụng có một dòng thoát chuẩn**: `Không áp dụng: <lý do>`, như dòng "Không có quy
   trình qua bộ lọc" của Bước 2. Script nhận dòng này thay cho bảng hay sơ đồ.
4. **Hạng được nâng giữa chừng.** Khi dữ kiện vượt ngưỡng (Bước 2 tách ra vùng thứ 2 trong dự án Gọn),
   Claude báo và hỏi nâng hạng; nâng hạng chỉ thêm đầu ra, không làm lại phần đã duyệt.

### 5.2. Ba hạng và tiêu chí

Đo ở cuối Bước 1 (đã đủ dữ kiện: thực thể hạt nhân, tác nhân, hệ thống ngoài, phạm vi), đề xuất ở cổng
duyệt Bước 1, chốt cùng lúc với duyệt.

| Hạng | Dấu hiệu (gợi ý) | Hình dạng điển hình |
| :--- | :--- | :--- |
| **Gọn** | ≤ 4 thực thể hạt nhân, ≤ 2 tác nhân, ≤ 1 hệ thống ngoài, dự kiến 1 vùng | Một tiến trình, một CSDL (có thể SQLite) |
| **Chuẩn** | Còn lại (mặc định, đúng như skill hiện nay) | 2–8 vùng, Modular Monolith hay API + Worker |
| **Mở rộng** | ≥ 9 vùng dự kiến, hay nhiều hệ thống con độc lập, hay nhiều đội | Nhiều hệ thống con, nhiều container, có thể tách dịch vụ |

### 5.3. Khung theo hạng

| Phần | Gọn | Chuẩn | Mở rộng |
| :--- | :--- | :--- | :--- |
| Số bước, cổng duyệt | Bước 1; Bước 2 không có điểm duyệt bản đồ vùng; **Bước 3 + 4 gộp một cổng** | Như hiện nay | Như hiện nay, thêm cổng duyệt theo nhóm vùng ở Bước 2 |
| Bước 2 | Một file vùng; bỏ 1A, 1B, Hồ sơ Vùng (thay bằng một dòng trong `02-domains.md`) | Như hiện nay | 1A, 1B theo **nhóm vùng**, thêm sơ đồ tổng quan nhóm; tiến độ cho phép nhiều phiên làm song song các vùng không phụ thuộc |
| Bước 3.1 | Không bày bảng đánh đổi; một câu xác nhận cấu hình khuyến nghị (một tiến trình, một CSDL) | Điểm dừng bắt buộc như hiện nay | Như hiện nay, thêm sơ đồ `C4Container` theo hệ thống con |
| Bước 3.2–3.3 | Mức cô lập 1 hay 2 tùy chọn; không luật `_REF` khi một vùng; ma trận chỉ dòng `External` (hay "Không áp dụng") | Như hiện nay | Ma trận chia theo vùng nguồn; ADR có bảng chỉ mục |
| ADR | Chỉ ghi cho ngã rẽ thật; không ép mỗi bước con một ADR | Như hiện nay | Như hiện nay |
| Bước 4 | Một file `04-design.md` gộp: dữ liệu, hợp đồng dạng bảng, mã lỗi rút gọn (một bảng); luồng 0..n | 4 file như hiện nay | Chia thư mục: `04-data/<schema>.md`, `04-contracts/<vùng>.md`, `04-flows/<vùng>.md`, mỗi thư mục có trang chỉ mục |
| Hệ quản trị | Thêm cột SQLite vào bảng kiểu; mẫu khóa SQLite (`BEGIN IMMEDIATE`, một người ghi) | Như hiện nay | Như hiện nay |

Công tắc theo dấu hiệu áp cho mọi hạng (ghi ở bảng "Hồ sơ quy mô" trong `README.md`, mỗi công tắc một
dòng kèm lý do): tiền / giữ chỗ / tranh chấp; hệ thống ngoài; tiến trình nền và Outbox; nhiều kênh vào.

### 5.4. Thay đổi trong script

- Đọc hạng và công tắc từ `README.md`; mỗi kiểm tra bắt buộc gắn điều kiện hạng / công tắc.
- Nhận dòng `Không áp dụng: <lý do>` thay cho bảng, sơ đồ, mục luồng (thay cho N4, N5, N7, N8, N9).
- Sửa các mâu thuẫn không phụ thuộc hạng, nên làm trước:
  - N6: mức cô lập 1 ghi ở ADR 3.2 thì cho nhiều vùng chung schema;
  - N8: cho 0 luồng khi có dòng "Không có luồng qua bộ lọc";
  - N5: luật `_REF` chỉ đòi khi có từ 2 vùng;
  - N13: không suy ra được schema thì báo WARN, không lặng lẽ bỏ qua đối chiếu.
- Hạng Mở rộng: script đọc được thư mục `04-data/` thay cho file `04-data.md` (tương tự cho hợp đồng,
  luồng); render check gom theo thư mục.

### 5.5. Lộ trình đề xuất

1. **Giai đoạn 1 — sửa mâu thuẫn, thêm dòng thoát** (N5, N6, N8, N11, N13 và dòng `Không áp dụng`). Nhỏ,
   có lợi cho cả hạng Chuẩn, không đổi khung.
2. **Giai đoạn 2 — hạng Gọn và công tắc theo dấu hiệu**, kèm một lần chạy thử với dự án 2 bảng (đo số
   lượt, số file trước và sau).
3. **Giai đoạn 3 — hạng Mở rộng** (chia sơ đồ theo nhóm vùng, chia file Bước 4 theo thư mục, làm song
   song các vùng ở Bước 2), kèm một lần chạy thử với dự án 10+ vùng. Đây là phần lớn nhất.

## 6. Quyết định đã chốt (người dùng chốt ngày 2026-12-20)

1. **Số hạng:** ba hạng Gọn / Chuẩn / Mở rộng. Thiết kế đủ cả ba ngay để giá trị ghi trong `README.md`
   ổn định; hạng Mở rộng vẫn làm sau cùng (giai đoạn 3).
2. **Lúc chốt hạng:** ở cổng duyệt Bước 1. Claude đo từ tài liệu Bước 1 (thực thể hạt nhân, tác nhân,
   hệ thống ngoài) rồi đề xuất; người dùng chốt cùng lúc với duyệt Bước 1.
3. **Hạng Gọn:** gộp Bước 3 và Bước 4 thành một cổng duyệt; câu xác nhận giữa bước vẫn giữ khi có ngã rẽ
   thật. Dự án Gọn còn 3 lần duyệt thay vì 5.
4. **Thứ tự:** làm và commit riêng giai đoạn 1 (sửa chỗ hướng dẫn lệch script, thêm dòng `Không áp
   dụng`), rồi mới sang giai đoạn 2 (hạng Gọn, công tắc theo dấu hiệu, chạy thử dự án 2 bảng).

Đã triển khai cả ba giai đoạn, cộng phần nhận diện đổi hạng người dùng bổ sung giữa chừng. Bản đúng
là `references/foundations.md` mục 8 và đoạn "Theo hạng" của các file hướng dẫn bước. Những điểm Claude
tự quyết (có chỗ lệch ghi chú này, ví dụ hạng Gọn vẫn giữ 4 file `04-*.md`) nằm ở
`notes/dong-bo-va-co-gian-lua-chon-tu-quyet.md`.
