# Sửa sau đợt kiểm thử nhiều lượt — Những điểm Claude tự quyết theo khuyến nghị

Ngày 2026-12-21. Bạn giao (lệnh /goal): "Hãy sửa hết các vấn đề mà chúng ta phát hiện được trong đợt kiểm
thử vừa rồi. Nếu có điểm gì cần tôi đưa ra quyết định, hãy lựa chọn theo khuyến nghị của bạn." Danh sách
vấn đề: `notes/ket-qua-dem-2026-12-21.md`. File này ghi mọi điểm mình tự chọn: **đã chọn**, *phương án
khác*, lý do.

**Nên xem lại trước tiên:** 2.1 (hạng sát ngưỡng), 1.2 (cầu dao thành FAIL ở cổng), 3.1 (render không
giao diện cần Playwright), 4.1 (hai cảnh báo mới ở Bước 4).

## 1. Cổng duyệt và cảnh báo

1.1. **Luật chung cho `WARN` ở cổng** (`foundations.md` mục 4): xét từng cái, sửa hay giữ có lý do; `WARN`
nói phải hỏi người dùng thì hỏi trước khi xin duyệt; `WARN` còn giữ thì nêu ở phần trình bày. *Khác:* nâng
mọi `WARN` thành FAIL ở `--gate`. Vì: nhiều `WARN` là lời khuyên đúng có lúc phải giữ (lưu đồ 6 nút); ép FAIL
sẽ buộc làm điều vô nghĩa.

1.2. **Cầu dao 3 vòng thành FAIL ở `--gate`** khi cột Vòng quá 3 mà README thiếu dòng `Cầu dao \`MÃ\`: <lựa
chọn>`; tương tự cho vùng bị gợn sóng từ 2 lần (`Gợn sóng \`MÃ\`: …`). Đang làm thì vẫn WARN. *Khác:* chỉ
thêm câu vào hướng dẫn. Vì: hai lần chạy C3 và một lần C5 đều bỏ qua cầu dao dù hướng dẫn đã nói "dừng và
hỏi"; chỉ có script mới chặn được chắc.

1.3. **Nhãn `[Giả định — người dùng để lại]`** cho giả định người dùng đã chọn để lại ở cổng: script báo INFO
thay cho WARN; Bước 4 ghi thêm vào "Việc phải có trước khi viết code". *Khác:* bỏ nhãn khi duyệt như
`(Claude đề xuất)`. Vì: điều chưa chốt mà bỏ nhãn thì người viết code tưởng là đã chốt.

## 2. Hạng quy mô

2.1. **Hạng sát ngưỡng: chấp nhận cả hai kết quả, nói rõ với người dùng.** Ở C4, 3/8 lượt giữ Gọn vì vẽ 4
thực thể hạt nhân (đúng luật). Đã chọn: `scale.py` có `near_boundary()`, script kiểm báo `INFO sát ngưỡng`, luật
nền mục 8.1 dặn nêu điều đó khi báo hạng kèm khái niệm nào sẽ đẩy lên hạng trên; kỳ vọng của C4 đổi thành
"hạng khớp số đo". *Khác:* thêm dấu hiệu khác (có tiền, có tranh chấp) vào tiêu chí hạng; hay hướng dẫn luôn vẽ
khái niệm có vòng đời thành thực thể hạt nhân. Vì: quyết định 2.3 cũ đã tách rủi ro (công tắc) khỏi cỡ (hạng),
và mọi lượt C4 đều bật công tắc nên an toàn vẫn đủ; đổi tiêu chí hạng là thay đổi lớn cần bạn quyết riêng.

2.2. **Ngưỡng 1 (hệ thống ngoài, vùng) không báo sát ngưỡng.** Vì: gần như dự án Gọn nào cũng chạm, báo thì ồn.

2.3. **Cảnh báo số thực thể Chặng 1 theo hạng:** hạng Mở rộng cảnh báo khi quá 20 (thay vì 10).

## 3. Sơ đồ

3.1. **`render_check.py --headless`** dùng Playwright để render khi không có công cụ trình duyệt; Python đang chạy
không có Playwright thì chuyển sang Python ở `SOFTWARE_DESIGN_RENDER_PYTHON`; không có thì báo cách cài và thoát
mã 2. Skill hỏi người dùng có cài không, không tự cài. *Khác:* tự cài Playwright; dùng Node (`mermaid-cli`). Vì:
cài gói vào máy người dùng là việc họ nên đồng ý; Python đã là yêu cầu sẵn có của skill.

3.2. **Bỏ `evals/runner/render_headless.py`**, runner dùng chính `render_check.py --headless` của skill. Vì: một
đường render, kiểm luôn đường skill dùng.

3.3. **Hướng dẫn tách `erDiagram` Chặng 3 quá rộng theo cụm bảng** (tiêu đề `Schema \`x\` — <cụm>`, quan hệ sang
cụm khác không vẽ đường, ghi ở chú thích FK); `sequenceDiagram` quá rộng thì gộp `participant` cùng tầng hay
tách hai luồng. Script đã gộp mọi khối của một schema nên không phải sửa.

## 4. Hợp đồng, mã lỗi, ví dụ

4.1. **Hai cảnh báo mới ở `check_step4.py` (WARN, không FAIL):** hợp đồng Biên 1A có tham số đường dẫn mà Error
Hooks không có mã `*_NOT_FOUND`; hợp đồng đọc Biên 1A không có khối DTO. *Khác:* FAIL; hay không kiểm. Vì: C7 cho
thấy người viết code vấp đúng hai chỗ này; nhưng có trường hợp hợp lệ (đường dẫn có tham số mà không tra cứu).

4.2. **Sửa ví dụ ngân hàng cho qua hai cảnh báo mới:** thêm `DOM_TRANSFER_ORDER_NOT_FOUND`, `DOM_ACCOUNT_NOT_FOUND`,
`DOM_DISCREPANCY_CASE_NOT_FOUND` (`404`; lệnh hay tài khoản của khách khác trả như không có, để không lộ dữ liệu)
và DTO cho `C-04`, `C-05`. Dòng nhật ký cũ ghi "31 mã lỗi" giữ nguyên vì là vết lịch sử.

4.3. **Ví dụ sổ mượn sách:** DTO `C-04`, `DOM_LOAN_NOT_FOUND` cho `C-03` (đọc lượt mượn trước khi `UPDATE`),
`CHECK length <= 20` cho `book_code`, câu quy ước `VAL_*` → `400`.

4.4. **Quy ước `VAL_*` → `400` ghi thành một câu dưới tiêu đề Bảng 6A** (mẫu và hai ví dụ), không thêm dòng ở 6B.
Vì: hướng dẫn đã cấm `VAL_*` ở 6B; chỉ thiếu câu nói ra cho người đọc hồ sơ.

4.5. **Ghi chú miễn `UNKNOWN_TIMEOUT`:** `// Không ghi ở đối tác: <lý do>` ngay trên phương thức; script báo
INFO. Cùng kiểu với `// Không Idempotency-Key: <lý do>` đã có.

4.6. **Luật `Ref:` và FK:** tham chiếu cùng schema luôn là FK, kể cả hạng Gọn chung schema `main`.

4.7. **Vùng thông báo:** gửi thông báo không phải lý do lập vùng, trừ khi giữ thực thể Nhóm 1 riêng (đăng ký
nhận tin…). Thêm vào `step-2` mục 4.1 cạnh luật "báo cáo chỉ đọc".

## 5. Lời nói với người dùng

5.1. **Luật "nói tiếng Việt, không mở đầu bằng ghi chú trạng thái nội bộ"** ghi ở hai chỗ: luật bất biến của
`SKILL.md` (luôn nạp) và `foundations.md` mục 3.3. Vì: 7/33 lượt có câu kiểu "New project, Step 1.".

## 6. Bộ kiểm thử

6.1. `check_all.py --verbose` (in cả nội dung WARN) — runner dùng để lưu vào `check_all.txt`.
6.2. Runner: nhận "skill được gọi" từ sự kiện thô và từ lượt bị ngắt vì hạn mức; `--cycles N` lặp hàng đợi;
đặt biến môi trường để phiên skill render được; kịch bản C4 xong khi có dòng `Mở lại` và 4 bước duyệt lại.
6.3. Người dùng khó ở C3: chỉ đính chính cọc 30% khi đã sang Bước 2.
6.4. **Không tự chạy lại kịch bản để xác nhận bản sửa** (tốn hạn mức gói; bạn tự khởi động, theo cách làm đã
thống nhất). Lệnh đề xuất ở cuối `notes/ket-qua-dem-2026-12-21.md`.

## 7. Sau đợt xác nhận `xac-nhan-1` (2026-12-21 chiều)

7.1. **Biên ngoài đông thì chia sơ đồ** (quá 4 tác nhân hay 4 hệ thống ngoài): Bước 1 hỏi tách ngay, Bước 3
chia sơ đồ khối theo cùng nhóm, không hỏi lại. *Khác:* giữ một sơ đồ, nới số khối một hàng lên 5–6. Vì:
màn 1280 px chỉ đủ 4 khối một hàng (đã đo ở đợt trước); C5 dò 70 bố cục vẫn không sạch.
7.2. **Câu hỏi phạm vi gợi 3–5 việc thường có** của hệ thống cùng loại. *Khác:* thêm một câu hỏi riêng
"còn tính năng nào?" ở cuối Bước 1. Vì: câu hỏi mở dễ được trả lời "hết rồi"; gợi ý cụ thể giúp người dùng
nhớ ra.
7.3. **Gợn sóng do quy tắc mới của chính vùng đó thì không hỏi gộp**, ghi `(Claude đề xuất)`, nêu ở cổng.
*Khác:* vẫn bắt hỏi. Vì: không có vùng thứ hai để gộp, câu hỏi vô nghĩa; C3 đã tự làm đúng như vậy.
7.4. **C5 chấm "hạng khớp số đo"** thay vì đòi Mở rộng. *Khác:* sửa dữ kiện C5 cho chắc chắn từ 9 vùng. Vì:
số vùng là lựa chọn mô hình hóa hợp lệ; ép 9 vùng là ép skill vẽ thêm vùng.

## 8. Sau đợt xác nhận `xac-nhan-2` (2026-12-21 chiều)

8.1. **Một sơ đồ C4 chứa tối đa 4 tác nhân và 3 hệ thống ngoài; sơ đồ bối cảnh luôn dùng hàng 4 ô.**
*Khác:* giữ ngưỡng 4 và tìm mẹo bố cục cho hàng 4 hệ thống ngoài. Vì: ma trận 32 sơ đồ cho thấy hàng 4 hệ
thống ngoài luôn có mũi tên xuyên hộp, còn hàng 4 ô sạch với mọi tổ hợp nhỏ hơn. Tìm mẹo chính là việc dò bố
cục mà skill đang dặn tránh.
8.2. **Bước 3 dùng cùng ngưỡng 3 hệ thống ngoài**, dù chưa đo riêng trên sơ đồ khối. *Khác:* giữ 4 cho tới
khi đo được. Vì: hàng hệ thống ngoài của sơ đồ khối có cùng hình học; ngưỡng thấp hơn chỉ bớt một WARN khi
chia, không ép chia.
8.3. **Không nhắc "chỉ tách khi người dùng đồng ý" khi biên ngoài đông.** *Khác:* luôn nhắc. Vì: luật đã
buộc hỏi ngay ở mục 4; lời nhắc lặp lại ở mọi dự án lớn chỉ thêm một dòng phải giải thích ở cổng.
8.4. **Luật ngôn ngữ đặt ở đầu "Luôn làm trước tiên"**, chỗ model đọc ngay trước khi viết dòng đầu.
*Khác:* thêm một script chặn dòng tiếng Anh. Vì: lỗi chỉ còn ở dòng đầu tiên, sửa ngay chỗ sinh ra nó là đủ;
nếu đợt sau vẫn còn thì mới tính tới cách khác.

## 9. Sau đợt phủ `xac-nhan-4` (2026-12-22 rạng sáng)

9.1. **Chạy không giao diện thì chụp ảnh bằng `render_check.py --headless --shots`.** *Khác:* bỏ bước xem
ảnh khi không có trình duyệt và nêu ở cổng. Vì: script đã có Chromium; thêm chụp ảnh chỉ vài chục dòng, mà
bỏ bước này thì người dùng phải tự mở sơ đồ ra soi.
9.2. **Chữ tràn ra ngoài khung sơ đồ làm `clean` = false**, như nhãn chồng. *Khác:* chỉ cảnh báo. Vì: phần
chữ đó không đọc được ở bất kỳ trình xem nào, và sửa chỉ tốn một lần rút nhãn.
9.3. **Sửa nhãn bị cắt bằng cách rút nhãn, không dời bằng `$offsetX`.** *Khác:* cho phép cả hai. Vì: thử trên
ví dụ book-club, dời 60 thì script chấm sạch nhưng ảnh cho thấy mũi tên vắt ngang chữ; rút nhãn thì sạch cả
hai cách xem, và bảng Phạm vi đã liệt kê đủ việc.
9.4. **Sửa tài liệu bằng Edit, Write; thay hàng loạt qua nhiều file thì ghi script ra file rồi chạy.**
*Khác:* cấm hẳn script. Vì: đổi tên qua vài chục file bằng Edit tốn hàng chục lượt gọi; script ghi ra file
thì người dùng vẫn đọc được trước khi duyệt.
9.5. **Đợt chạy lại gồm C1, C2, C3, C6.** *Khác:* chỉ C2, C3, C6 như đợt phủ. Vì: lỗi nhãn bị cắt chỉ hiện ở
hồ sơ Gọn; C1 rẻ nhất (khoảng 30 USD quy đổi) mà vẫn có sơ đồ bối cảnh hẹp.
9.6. **Nhãn `[Giả định]` trong dấu nháy ngược không tính là giả định còn sót.** *Khác:* chỉ bỏ qua thêm ô
Việc còn dở của bảng tiến độ. Vì: dấu nháy ngược là cách viết tên nhãn ở mọi file, không riêng bảng tiến
độ; giả định thật thì luôn viết trần theo mục 3.6.
9.7. **Không chạy thật lại sau hai sửa cuối.** *Khác:* chạy lại C3, C6 (khoảng 390 USD quy đổi, 50 phút).
Vì: sửa script kiểm đã có unit test và chấm lại; câu dặn UTF-8 chỉ được thử khi kịch bản tình cờ đổi tên
hàng loạt, nên một đợt chạy chưa chắc đã chạm tới nó.
