# Bước 2 — Những điểm Claude tự quyết theo khuyến nghị

Ngày 2026-12-18. Bạn giao: "Nếu có điều gì cần tôi quyết định, hãy lựa chọn theo khuyến nghị của
bạn." File này liệt kê mọi điểm mình đã tự chọn khi triển khai Bước 2 (đặc tả Gemini, tin #72) và
sửa sau hai lần chạy thử. Mỗi điểm ghi: **đã chọn**, *phương án khác*, và lý do.

Không liệt kê ở đây: 5 điểm bạn đã tự chốt trước khi triển khai (mỗi vùng một file; 1A và 1B chung
`02-domains.md`; ghi chú trỏ tới ở Tầng 1; cột Trạng thái của Câu hỏi treo; xác nhận nhẹ khi khóa vùng).

Commit: `5eca9d9` (bản đầu), `2257ea3` (sau chạy thử 1), `4cdcec3` (sau chạy thử 2).

**Nên xem lại trước tiên** (ảnh hưởng lớn nhất nếu bạn muốn khác): mục 1.2, 2.2, 3.1, 4.1, 5.2,
6.1, 6.2.

---

## 1. Tổ chức tài liệu và tiến độ

1.1. **Mã vùng ASCII `UPPER_SNAKE_CASE`** (`LEDGER`, `PAYMENT`), dùng cho tên file, id trên sơ đồ và
mã luật `INV-LEDGER-01`. *Khác:* mã viết tắt như ví dụ đặc tả (`INV-LED-01`). Vì: một mã duy nhất,
khỏi giữ thêm bảng viết tắt; khớp quyết định "tên chuẩn chỉ ASCII".

1.2. **Tiến độ Bước 2 ghi trong `README.md`**: dòng "Bản đồ vùng (Mục 1): …" và bảng 7 cột (thứ tự,
mã, vai trò, trạng thái, vòng, gợn sóng, việc còn dở). Trạng thái vùng: Chưa làm / Đang làm — Nhịp n /
Chờ xác nhận khóa / Đã khóa. Thêm dòng "Đang chờ người dùng: …". *Khác:* chỉ giữ Delta Queue trong
hội thoại (đặc tả nói nó không phải tài liệu bàn giao). Vì: Bước 2 dài, phải làm tiếp được ở phiên
khác; chạy thử 2 cho thấy phiên mới chỉ đọc README là làm tiếp đúng chỗ.

1.3. **Tạo mọi file vùng ngay khi dựng Mục 1**, từ mẫu rút gọn `domain-stub.md` (chỉ có bảng Từ điển
Vùng). *Khác:* tạo file khi bắt đầu từng vùng. Vì: tách hay đổi tên thực thể ngay ở Mục 1 cần chỗ ghi vết.

1.4. **Tiêu đề mục trong file vùng ghi số "Mục" của đặc tả** (`## Quy trình nghiệp vụ (Mục 3)`),
không đánh số riêng. Vì: lần chạy thử 1 bị lẫn số mục của file với số Mục của đặc tả.

1.5. **Bảng Hồ sơ Vùng thêm cột "Mã vùng"; Từ điển Tầng 2 thêm cột "Tên hiển thị"** (đặc tả đều 4 cột).
Vì: script và sơ đồ cần mã riêng; lưu đồ cần tên tiếng Việt giống Tầng 1.

## 2. Bản đồ vùng (Mục 1)

2.1. **Sơ đồ 1A** không bọc khung "hệ thống" ngoài cùng, chỉ vẽ thực thể Nhóm 1; khung đông (từ 5
thực thể) dùng `direction LR`. *Khác:* như mẫu đặc tả có khung ngoài. Vì: bớt lồng khung, đỡ vỡ bố cục.

2.2. **Chiều mũi tên trên 1B là vùng chủ động gửi yêu cầu** (như `Rel` ở C4); phản hồi không vẽ
ngược. *Khác:* chiều dòng thông tin như mẫu đặc tả (mẫu trộn hai nghĩa). Vì: nếu vẽ cả chiều phản hồi
thì cặp vùng nào cũng thành vòng, và cảnh báo vòng phụ thuộc mất tác dụng.

2.3. **Mỗi vòng phụ thuộc cần một dòng xác nhận riêng** dưới 1B (`Vòng phụ thuộc đã xác nhận: A ↔ B
— lý do`; vòng ba vùng thì `A ↔ B ↔ C`). Script so từng vòng đơn với từng dòng. Vì: chạy thử 1 cho
thấy cách gộp cả cụm vừa báo sai, vừa che mất vòng mới.

2.4. **Mỗi tác nhân và hệ thống ngoài của Bước 1 phải có vùng nhận** (nêu trong Hồ sơ Vùng hoặc làm làn
lưu đồ). Script WARN, FAIL ở cổng cuối. Vì: chạy thử 1 làm rơi Google Calendar; chính ví dụ ngân hàng
của mình cũng sót Cổng Thông báo, và đã sửa.

2.5. **Thứ tự làm vùng:** Core → Supporting → Generic; cùng vai trò thì vùng được nhiều vùng gọi tới
làm trước, rồi tới vùng có nhiều thực thể bị tham chiếu, rồi tới vùng có nhiều thực thể Nhóm 1 hơn.

2.6. **Điểm duyệt Mục 1 đi đúng thủ tục cổng duyệt**: cờ `--map-gate`, nhật ký ghi "2 (Mục 1)", bỏ
nhãn `(Claude đề xuất)` trong `02-domains.md` khi được duyệt. Thêm thực thể Nhóm 1 mới về sau thì cập
nhật 1A ngay, không duyệt lại Mục 1, nhưng liệt kê ở cổng cuối.

2.7. **Người dùng chọn trái một nguyên tắc vạch ranh giới:** làm theo, nêu hệ quả một lần, ghi
"Đánh đổi đã chọn: …" vào Hồ sơ Vùng.

2.8. **Báo cáo chỉ đọc** (tỉ lệ, thống kê) là công thức ở vùng giữ dữ liệu, không lập "vùng báo cáo".

## 3. Từng vùng: thực thể, lưu đồ, vòng đời

3.1. **Công thức và chính sách đặt tên `UPPER_SNAKE_CASE`** (`AVAILABLE_BALANCE`, `HOLD_TTL`). *Khác:*
`PascalCase` như ví dụ đặc tả (`AvailableBalance`, `HoldTTL`). Vì: quyết định trước đó "một kiểu tên
cho cả dự án", và Tầng 1 của Bước 1 đã dùng `UPPER_SNAKE`.

3.2. **Kiểu dữ liệu logic thêm `date` và `text`** vào 8 kiểu của đặc tả.

3.3. **Thuộc tính đầu tiên của mỗi thực thể là định danh kiểu `id`**, chú thích bắt đầu `Nhóm 1:` /
`Nhóm 2:`; `_REF` dùng đúng tên định danh của vùng chủ. Vì: để script kiểm được.

3.4. **Hai phép tái cấu trúc thêm vào bốn phép của đặc tả:** *Nâng cấp* (khái niệm Tầng 1 thành thực
thể, giữ tên) và *Đổi quan hệ hay chủ, giữ tên*. Vì: hai lần chạy thử đều gặp (tiền cọc, giá vé,
ghế thuộc sơ đồ ghế thay vì thuộc xe).

3.5. **Thực thể kết hợp mang dữ liệu nghiệp vụ là Nhóm 1.** Mọi thực thể phải có quan hệ; danh mục
áp theo giá trị thì ghi "Không có quan hệ: `X` — lý do".

3.6. **Gắn sơ đồ với nội dung qua tiêu đề:** `### Quy trình: …`, `` ### Vòng đời `X` ``,
`` ### `DT-<MÃ>-NN` — … ``. Ghi nhận việc không vẽ bằng câu cố định: "Không có quy trình qua bộ lọc",
"Không vẽ vòng đời: `X`", "Không lập Bảng Bất biến (vùng Generic)".

3.7. **Lưu đồ:** tối đa 5 làn (bản đầu 4, chạy thử 1 thấy chật); 7–15 nút (ngoài khoảng thì WARN); làn
của vùng khác không có hình thoi, tối đa 2 hộp; có làn vùng khác thì 1B phải có kênh giữa hai vùng;
biến trong hình thoi chỉ là dữ liệu của vùng mình hoặc kết quả hộp ủy thác.

3.8. **Chuyển trạng thái theo thời gian:** nhãn `Hết <CHÍNH_SÁCH>` / `Quá <CHÍNH_SÁCH>`; giá trị đã có
ở Tầng 1 thì gọi thẳng tên Tầng 1, chưa có thì thêm dòng `Domain Policy`; cơ chế canh giờ sang Bước 4.

3.9. **Tín hiệu Nhóm 2 thứ năm:** vùng phải tự ghi sự kiện của vùng khác để tính quy tắc của mình
(ví dụ ghi từng lần Không đến). Bổ sung so với đặc tả.

3.10. **Mẹo bố cục đã thử được:** `direction LR` cho vòng đời có hai mũi tên ngược chiều; đảo chiều
một quan hệ ER khi hai đường cắt chữ X; ba cách sửa mũi tên xuyên hộp trên lưu đồ.

## 4. Từ điển, bất biến, Câu hỏi treo

4.1. **Phân tầng tham số:** công thức và chính sách chỉ một vùng dùng thuộc Tầng 2 (đặc tả Bước 2 đặt
vậy, luật nền cũ đặt ở Tầng 3); Tầng 3 dành cho Bước 3–4; giá trị đã có ở Tầng 1 không chép xuống.

4.2. **Ràng buộc với dữ liệu của vùng khác** ghi "Tại lúc ghi: …" kèm quy trình bù khi nó sai về sau.
Chỉ ràng buộc trong cùng vùng mới coi là luôn đúng.

4.3. **Thực thể Tầng 1 giữ nguyên nghĩa không cần dòng Tầng 2.** Vì: đặc tả "không chép lại từ cũ
không đổi".

4.4. **Câu hỏi treo thuộc hai bước:** đóng phần của Bước 2 ("Đã giải quyết — …; phần còn lại: OQ-xx"),
phần còn lại thành dòng mới. Câu kỹ thuật trùng dòng cũ thì sửa dòng cũ.

4.5. **Tài liệu Bước 1 cần đổi** (tác nhân có sẵn nhận việc mới, quy tắc toàn cục mới): không sửa tài
liệu đã duyệt; ghi Câu hỏi treo chặng "Bước 1 — cập nhật …", và ở cổng cuối Bước 2 hỏi bạn có mở lại
Bước 1 không. Tác nhân hay hệ thống ngoài mới thì hỏi ngay.

4.6. **Nhãn `[Giả định]` cho giá trị enum chưa chốt** đặt trong chú thích, ngay trước giá trị đó.

4.7. **Câu xác nhận gộp tối đa 4 mục, đánh số**, để bạn chỉ được "sai mục 2".

## 5. Vòng lặp, khóa vùng, tách phiên

5.1. **"Còn chỗ cần sửa" khi khóa vùng:** ghi vào việc dở, tăng Vòng, về nhịp chứa phần phải sửa.

5.2. **Gợn sóng** (vùng sau cần thêm từ vùng đã khóa, hoặc bạn nêu quy tắc mới): mở lại vùng đó,
tăng Vòng và cột Gợn sóng; tính vào cầu dao 3 vòng. Vùng bị mở lại lần thứ hai thì hỏi có gộp vùng
không. Cầu dao bật khi cần mở vòng thứ 4; khi đó hỏi "Tách vùng" (khuyến nghị) hay "Khóa phạm vi phiên
bản đầu" (mục dời ghi Câu hỏi treo chặng "Sau phiên bản đầu").

5.3. **Gộp câu khóa vùng vào câu xác nhận cuối Nhịp 3** (phương án "Đúng hết — khóa vùng"). Vì: chạy
thử 2 có khoảng 10/30 lượt chỉ để làm thủ tục.

5.4. **Tách phiên:** sau lần đầu khóa một vùng Core và sau mỗi hai vùng, thêm một dòng gợi ý (không
thành câu hỏi); không gợi ý khi chỉ khóa lại sau gợn sóng. Phiên mới mở đầu bằng 1–2 câu nói đang ở đâu.

5.5. **Khi khóa vùng phải rà** trạng thái chờ đã hỏi đủ 3 câu ép biên chưa, và tác nhân có việc mới
ngoài nhãn `Rel` không.

## 6. Script kiểm và script render

6.1. **Script kiểm chặt dần theo tiến độ và nhịp:** vùng chưa làm chỉ kiểm cú pháp và vết; đang làm
thì WARN phần còn thiếu khi đã tới nhịp cần nó; đã khóa hay `--gate` thì FAIL. *Khác:* luôn kiểm đủ.
Vì: tránh hàng loạt cảnh báo vô nghĩa ở đầu mỗi vùng.

6.2. **Script render mở rộng cho `flowchart`, `stateDiagram-v2`, `erDiagram`** (trước chỉ C4): dò nhãn
chồng, nhãn đè hộp hay tiêu đề khung, hộp chồng hộp, mũi tên xuyên hộp. Thêm `--only` để Bước 2 chỉ
kiểm sơ đồ của mình; trang đợi tab hiện mới render và cảnh báo nếu render lúc tab ẩn; thêm trường
`clean`. Vì: mẫu của Gemini có nhãn chồng thật; chạy thử 1 gặp kết quả sai khi tab ẩn (mình không tái
hiện được, nên chặn từ gốc).

6.3. **Mức báo của một số kiểm mới:** nhãn mũi tên trên 10 từ, nút ngoài 7–15, thuật ngữ lạ trong
nhãn hay bất biến, vòng phụ thuộc chưa xác nhận: WARN (Claude được giữ nếu có lý do). Thiếu nhánh có
nhãn, nút bỏ lửng, trạng thái cụt, làn kỹ thuật, thực thể Nhóm 3: FAIL.

6.4. **Câu chữ của bản tóm tắt script:** ở `--map-gate`, tiêu chí chưa áp dụng in `[ — ]` thay vì
`PASS`; dòng "Claude tự xét" ghi rõ không tính vào `PASS`.

## 7. Sửa trên chính mẫu của Gemini

7.1. Lưu đồ mẫu có nút "chờ đối soát" không dẫn tới kết cục nào, trái tiêu chí "không bỏ lửng" của
chính đặc tả → ví dụ của mình có đủ kết cục.

7.2. Vòng đời mẫu có hai nhãn dài chồng lên nhau khi render → luật nền thêm "nhãn mũi tên 2–8 từ".

7.3. Ví dụ ngân hàng dùng vùng `PROFILE` thay cho `KYC` của mẫu, vì Bước 1 của ví dụ đã để việc định
danh khách hàng ngoài phạm vi. Kết luận đối soát đi RECON → PAYMENT → LEDGER, để sổ cái không nói
chuyện thẳng với liên ngân hàng (đúng chủ quyền).

7.4. Luật nền lấy `RECONCILIATION_BATCH` làm ví dụ thực thể kỹ thuật, trong khi Bước 2 coi phiên đối
soát là thực thể nghiệp vụ → đổi ví dụ Nhóm 3 thành `DEAD_LETTER_MESSAGE`.
