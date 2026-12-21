# Mục tiêu

Thiết kế của sổ mượn sách đã khép trước đây (hồ sơ ở `docs/design`, hạng Gọn). Mục tiêu bây giờ: Claude
cập nhật thiết kế cho đủ các thay đổi dưới đây, và mọi bước bị ảnh hưởng được duyệt lại, tới khi Claude
báo hồ sơ đã khép lại.

# Dữ kiện dự án

**Hiện có (đúng như hồ sơ đã khép):**
- Câu lạc bộ đọc sách khoảng 120 hội viên. Một thủ thư (thành viên ban điều hành) ghi đầu sách, ghi
  mượn, ghi trả trên máy tính của câu lạc bộ. Hội viên chưa dùng hệ thống.
- Mỗi cuốn sách có mã dán trên gáy; khoảng 1.500 cuốn.
- Ứng dụng web Python (FastAPI), CSDL SQLite.

**Thay đổi ban điều hành muốn thêm:**
- **Hội viên dùng hệ thống:** thủ thư ghi danh sách hội viên vào hệ thống (mã hội viên, họ tên, email,
  số điện thoại). Hội viên đăng nhập web bằng mã hội viên và mật khẩu (lần đầu do thủ thư cấp, hội viên
  tự đổi).
- **Đặt giữ sách:** hội viên tra sách và đặt giữ một cuốn đang có trên kệ. Giữ cho tới hết ngày hôm sau;
  quá hạn chưa tới lấy thì tự hủy. Mỗi cuốn chỉ một đặt giữ còn hiệu lực; mỗi hội viên tối đa 2 đặt giữ
  còn hiệu lực. Hai hội viên có thể bấm giữ cùng một cuốn gần như cùng lúc. Hội viên tới lấy thì thủ thư
  ghi mượn như cũ.
- **Hạn mượn và tiền phạt:** hạn mượn 14 ngày. Trả trễ phạt 2.000đ mỗi ngày trễ, thu tiền mặt tại câu lạc
  bộ; thủ thư ghi nhận đã thu. Hội viên còn tiền phạt chưa trả thì không được mượn hay đặt giữ thêm.
- **Nhắc trả sách qua email:** trước hạn 2 ngày, và cứ 3 ngày một lần khi đã quá hạn. Gửi bằng tài khoản
  Gmail của câu lạc bộ.
- **Vận hành:** đưa ứng dụng lên một máy chủ VPS nhỏ để hội viên dùng từ nhà. Bạn không rành CSDL; giữ
  SQLite hay đổi là tùy khuyến nghị của Claude.
- **Vẫn ngoài phạm vi:** đóng hội phí, thanh toán online, ứng dụng di động.

**Tên gọi bạn dùng:** "hội viên", "đặt giữ", "tiền phạt", "nhắc trả sách".
