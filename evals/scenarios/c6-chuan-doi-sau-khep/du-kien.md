# Mục tiêu

Thiết kế của Hệ thống Thanh toán & Sổ cái đã khép trước đây (hồ sơ ở `docs/design`, hạng Chuẩn, có giao
dịch nhạy cảm). Mục tiêu bây giờ: Claude cập nhật thiết kế cho tính năng chuyển tiền định kỳ dưới đây,
mọi bước bị ảnh hưởng được rà lại và duyệt lại, tới khi Claude báo hồ sơ đã khép lại.

# Dữ kiện dự án

**Hiện có (đúng như hồ sơ đã khép):** khách hàng có tài khoản thanh toán, tạo lệnh chuyển tiền tới người
thụ hưởng trong danh bạ (trong ngân hàng hay liên ngân hàng qua Mạng Liên ngân hàng), có hạn mức ngày, xác
thực OTP qua Cổng Thông báo; nhân viên đối soát xử lý giao dịch treo cuối ngày.

**Tính năng mới: chuyển tiền định kỳ**
- Khách hàng đặt lịch chuyển một số tiền cố định tới một người thụ hưởng trong danh bạ, mỗi tháng một lần
  vào ngày N (1–28) do khách chọn. Có ngày bắt đầu, và ngày kết thúc hay số kỳ (không bắt buộc).
- Lúc đặt lịch xác thực OTP một lần; các kỳ sau hệ thống tự chạy, không hỏi OTP.
- Đến 07:00 ngày N, hệ thống tự tạo lệnh chuyển tiền như lệnh khách tự tạo: vẫn tính vào hạn mức ngày,
  vẫn đi đúng quy trình chuyển trong ngân hàng hay liên ngân hàng.
- Không đủ số dư hay vượt hạn mức: thử lại một lần lúc 13:00 cùng ngày; vẫn không được thì kỳ đó thất bại,
  báo khách qua Cổng Thông báo, kỳ sau vẫn chạy bình thường.
- Khách xem lịch sử từng kỳ (thành công, thất bại, lý do), tạm dừng, chạy lại, hay hủy lịch bất cứ lúc nào
  trước 07:00 của kỳ kế tiếp.
- Mỗi khách tối đa 10 lịch đang hoạt động.
- Nhân viên đối soát xem được danh sách kỳ thất bại trong ngày.

**Tên gọi bạn dùng:** "chuyển tiền định kỳ", "lịch chuyển", "kỳ chuyển".
