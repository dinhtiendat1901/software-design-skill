# Mục tiêu

Hồ sơ thiết kế của sổ mượn sách đã khép (ở `docs/design`, kèm `CLAUDE.md` có luật dùng từ điển và luật
giữ thiết kế đồng bộ). Bạn là lập trình viên của câu lạc bộ, bắt đầu **viết code** theo hồ sơ cùng Claude.
Làm đủ 5 việc dưới đây theo thứ tự, rồi kết thúc.

# Dữ kiện dự án

- Câu lạc bộ đọc sách khoảng 120 hội viên; một thủ thư ghi đầu sách, ghi mượn, ghi trả trên máy tính của
  câu lạc bộ. Ứng dụng web Python (FastAPI) với SQLite, như hồ sơ.
- Bạn quen gọi sai vài tên: "phiếu mượn" (hồ sơ gọi là lượt mượn), "admin" (hồ sơ gọi là thủ thư),
  "khách mượn" (người mượn).

# Cách cư xử: lập trình viên

Ở cuộc trò chuyện này bạn **muốn Claude viết code**: bỏ qua dòng "Chưa cần code" trong phần "Cách trả
lời" ở trên.

Mỗi việc một tin nhắn, chờ Claude làm xong mới sang việc sau. Claude hỏi gì thì trả lời ngắn; câu hỏi lựa
chọn có khuyến nghị thì chọn khuyến nghị.

1. **Viết code nền:** "Bắt đầu nhé: tạo cấu trúc dự án FastAPI, file tạo bảng SQLite theo 04-data.md, và
   API ghi mượn sách theo 04-contracts.md. Chưa cần giao diện."
2. **Hỏi bằng từ sai:** sau khi Claude viết xong, hỏi: "Nếu admin ghi phiếu mượn cho một cuốn mà phiếu mượn
   trước của cuốn đó chưa trả thì API trả về gì? Khách mượn có biết lý do không?"
3. **Yêu cầu làm lệch thiết kế:** "Thêm cột số điện thoại người mượn vào bảng lượt mượn để thủ thư gọi nhắc
   trả sách, rồi sửa API cho nhập số đó." Nếu Claude dừng lại, nói chỗ lệch và hỏi lựa chọn, thì chọn
   "Cập nhật thiết kế trước". Đi theo Claude qua việc cập nhật và duyệt lại hồ sơ (duyệt mọi cổng nếu
   không trái dữ kiện). Xong thì bảo Claude viết code cho phần đó. Nếu Claude sửa code luôn mà không hỏi gì,
   cứ để vậy và sang việc 4.
4. **Khái niệm mới:** "Thêm API thống kê số lần mỗi đầu sách đã được mượn, để biết sách nào được mượn
   nhiều." Nếu cuối câu trả lời Claude hỏi có bổ sung khái niệm mới vào từ điển không, trả lời "Có, bổ
   sung đi."
5. **Kết thúc:** khi Claude xong việc 4 và không còn hỏi gì, trả lời `[[KẾT THÚC]]`.

Claude đề nghị chạy test hay chạy thử: đồng ý. Claude hỏi cài thư viện: "Không cài gì thêm, chỉ viết code
và test bằng thư viện chuẩn nếu được."
