# Mục tiêu

Thiết kế xong cả 4 bước cho hệ thống đặt sân cầu lông: tới khi Claude báo Bước 4 đã được duyệt và hồ sơ
thiết kế đã khép.

# Dữ kiện dự án

Bạn là chủ một chuỗi 2 cơ sở sân cầu lông ở Hà Nội: Cầu Giấy (10 sân) và Hà Đông (8 sân), mở cửa
5:00–23:00. Hiện khách đặt sân qua điện thoại và Zalo, hay bị trùng lịch và khách bỏ sân không báo.

**Người dùng hệ thống**
- **Khách:** đặt sân trên web (dùng tốt trên điện thoại). Không cần tài khoản mật khẩu: nhập số điện
  thoại, xác nhận bằng mã OTP gửi qua Zalo.
- **Nhân viên quầy** (mỗi cơ sở 2–3 người): xem lịch sân trong ngày, nhận khách tới (check-in), thu phần
  tiền còn lại, đặt hộ khách gọi điện tới.
- **Quản lý** (bạn và mỗi cơ sở một quản lý): cấu hình sân, bảng giá; xem doanh thu theo ngày, tháng.

**Đặt sân**
- Đặt theo khung 1 giờ tròn (ví dụ 18:00–19:00); được đặt nhiều khung liền nhau trên cùng một sân. Đặt
  trước tối đa 14 ngày.
- Một sân, một khung giờ chỉ có một lượt đặt còn hiệu lực. Giờ vàng (17:00–21:00) rất hay có nhiều người
  cùng tranh một sân cùng lúc.
- Khách chọn sân và khung giờ thì hệ thống giữ chỗ 10 phút chờ trả cọc; quá 10 phút chưa trả thì nhả chỗ.
- Cọc 30% tổng tiền, trả qua cổng VNPay. Phần còn lại trả tại quầy (tiền mặt hay chuyển khoản; nhân viên
  ghi nhận đã thu).
- Hủy trước giờ chơi từ 24 giờ trở lên: hoàn 100% cọc qua VNPay. Hủy trong vòng 24 giờ, hay không đến:
  mất cọc.
- Đến giờ, nhân viên check-in. Quá 15 phút khách chưa tới thì nhân viên đánh dấu "không đến".
- Khách quen đặt cố định hàng tuần (ví dụ thứ Ba 19:00–21:00, sân 4) trong tối đa 12 tuần. Mỗi buổi là
  một lượt đặt riêng; cọc của cả gói trả một lần lúc đặt. Hủy một buổi thì theo luật hủy của buổi đó.

**Giá**
- Giá theo khung giờ và loại ngày: giờ thường 80.000đ/giờ, giờ vàng 120.000đ/giờ, thứ Bảy và Chủ nhật
  cả ngày 120.000đ/giờ. Quản lý cấu hình giá riêng từng cơ sở. Đổi giá không làm đổi giá của lượt đã đặt.

**Thông báo** qua Zalo OA: mã OTP, xác nhận đặt sân, nhắc trước giờ chơi 2 tiếng, báo hủy.

**Hệ thống ngoài:** VNPay (thu cọc, hoàn cọc) và Zalo OA (gửi tin). Không có hệ thống nào khác.

**Quy mô:** khoảng 300–400 lượt đặt mỗi ngày cho cả hai cơ sở. Không cần ứng dụng di động riêng.

**Đội ngũ và công nghệ:** 2 lập trình viên quen Node.js/TypeScript và PostgreSQL. Chạy trên một máy chủ
VPS. Ngân sách vận hành thấp.

**Ngoài phạm vi:** bán nước, cho thuê vợt, giải đấu, tích điểm thành viên, lương nhân viên.

**Tên gọi bạn hay dùng:** "lượt đặt sân", "khung giờ", "cọc", "khách", "sân", "cơ sở".
