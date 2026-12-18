# Từ điển

> Tầng dưới kế thừa tầng trên, không định nghĩa lại khái niệm đã có. Mọi thực thể trên mọi
> `erDiagram` phải có dòng trong Từ điển, tên khớp từng ký tự với cột Thuật ngữ chuẩn.

## Tầng 1 — Từ điển Cốt lõi

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại | Định nghĩa nghiệp vụ | Phân biệt & từ cấm dùng lẫn |
| :--- | :--- | :--- | :--- | :--- |
| `CUSTOMER` | Khách hàng | Entity (Seed) / Actor | Cá nhân hoặc tổ chức đã đăng ký hồ sơ hợp lệ để mở và sở hữu tài khoản giao dịch trên hệ thống. | Phân biệt với khách vãng lai chưa định danh; không gọi là `User` hay `Member` ở tầng nghiệp vụ sổ cái. |
| `RECONCILIATION_OFFICER` | Nhân viên Đối soát | Actor | Nhân viên vận hành theo dõi giao dịch treo và xử lý sai lệch giữa sổ cái với kết quả quyết toán liên ngân hàng. | Không phải kế toán tổng hợp; không gọi là `Admin` hay `Operator` chung chung. |
| `INTERBANK_NETWORK` | Mạng Liên ngân hàng | External System | Hệ thống bên ngoài định tuyến lệnh chuyển tiền sang ngân hàng khác và trả về kết quả quyết toán. | Khác với ngân hàng của người thụ hưởng; không gọi là "cổng thanh toán". |
| `NOTIFICATION_GATEWAY` | Cổng Thông báo (SMS/Push) | External System | Dịch vụ bên ngoài chuyển phát mã OTP và thông báo biến động số dư tới thiết bị của Khách hàng. | Chỉ chuyển phát; nội dung và thời điểm gửi do hệ thống quyết định. Không gọi là "SMS server". |
| `ACCOUNT` | Tài khoản thanh toán | Entity (Seed) | Đơn vị lưu giữ tiền gắn với một `CUSTOMER` và một loại tiền tệ xác định để thực hiện thu chi. | Khác với tài khoản đăng nhập ứng dụng (`LoginCredential`); không gọi là `Wallet`. |
| `BALANCE` | Số dư | Entity (Seed) | Lượng tiền hiện có của một `ACCOUNT`, dùng để kiểm soát lệnh chi. → Bước 2: tách thành `LEDGER_ENTRY` và `BALANCE_HOLD`, số dư khả dụng thành công thức `AVAILABLE_BALANCE` (vùng `LEDGER`). | Bản nháp Chặng 1, có thể được tách thành bút toán và phong tỏa ở Chặng 2; không gọi là "tiền trong ví". |
| `TRANSFER_ORDER` | Lệnh chuyển tiền | Entity (Seed) | Yêu cầu trích tiền từ một `ACCOUNT` nguồn sang một tài khoản đích với số tiền xác định, do `CUSTOMER` khởi tạo. | Khác với bút toán hạch toán phát sinh sau đó; không gọi chung chung là `Bill` hay `Request`. |
| `BENEFICIARY` | Người thụ hưởng | Entity (Seed) | Tài khoản đích mà `CUSTOMER` lưu trong danh bạ để chuyển tiền nhiều lần. | Chỉ là mục danh bạ, không phải `CUSTOMER` của hệ thống; không gọi là "người nhận" chung chung. |
| `CUTOFF_WINDOW` | Thời điểm khóa sổ ngày | Domain Concept | Mốc thời gian cố định hằng ngày để chốt danh sách giao dịch đưa vào phiên đối soát với Mạng Liên ngân hàng. | Quy tắc thời gian toàn cục, không phải thực thể lưu riêng ở Bước 1. |
| `DAILY_LIMIT` | Hạn mức ngày | Domain Concept | Tổng số tiền tối đa một `CUSTOMER` được chuyển ra trong một ngày. | Khác với hạn mức mỗi lệnh; không gọi là `quota`. |

## Tầng 2 — Từ điển Vùng

Mỗi vùng nghiệp vụ có bảng Tầng 2 ở mục "Từ điển Vùng" trong file của vùng:
[LEDGER](domains/LEDGER.md) · [PAYMENT](domains/PAYMENT.md) · [PROFILE](domains/PROFILE.md) ·
[RECON](domains/RECON.md).
