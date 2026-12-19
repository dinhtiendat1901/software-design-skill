# Nhật ký quyết định kiến trúc (ADR)

Dùng chung từ Bước 3 trở đi; Bước 4 ghi tiếp vào cùng bảng. Ghi ngay tại điểm chốt. Mã tăng dần,
không dùng lại. Quyết định bị thay thì không xóa: ghi `(Thay bởi ADR-xx)` cuối ô Quyết định và thêm
dòng mới. Cột "Phương án đã loại" và "Ràng buộc xuống Bước 4" là mỏ neo để phiên sau không gợi ý lại
phương án đã bác bỏ.

| Mã ADR | Bước | Điểm rẽ | Quyết định đã chốt | Phương án đã loại | Lý do & đánh đổi chấp nhận | Ràng buộc xuống Bước 4 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ADR-01` | 3.1 | Phong cách kiến trúc, container, ngăn xếp công nghệ | Modular Monolith chạy thành Online Core API và Background Worker; hai giao diện (Ứng dụng khách hàng, Bàn làm việc đối soát); backend Kotlin + Spring Boot, giao diện TypeScript | Microservices tách 4 dịch vụ; một tiến trình duy nhất cho cả việc trực tuyến và đối soát | Đối soát cuối ngày chạy nặng nên tách khỏi luồng trực tuyến; đội nhỏ, ưu tiên ít tiến trình; liên ngân hàng kém ổn định được cô lập bằng timeout và chờ đối soát, không cần dịch vụ riêng; ngân hàng đã chuẩn hóa Kotlin. Chấp nhận chưa mở rộng độc lập từng module | Mỗi vùng một module có cổng công khai; cấm import lớp nội bộ hay đọc bảng xuyên module |
| `ADR-02` | 3.2 | Kho gốc và mức cô lập dữ liệu | Một cụm PostgreSQL, mỗi vùng một schema (`payment`, `ledger`, `profile`, `recon`) | Bốn cụm CSDL riêng; chung một schema `public` | Đủ ACID cho tiền, vận hành gọn, vẫn có rào phân quyền theo schema. Chấp nhận các vùng chia chung tài nguyên I/O của một cụm | Khối _REF chỉ giữ định danh; cấm khóa ngoại và JOIN xuyên schema; mỗi schema chỉ module chủ được ghi |
| `ADR-03` | 3.3 | Bàn giao bất đồng bộ giữa các vùng và tới hệ thống ngoài | Transactional Outbox trên chính PostgreSQL, Background Worker quét và chuyển | Dựng Kafka hay RabbitMQ riêng | Lưu lượng sự kiện vừa phải, tránh thêm hạ tầng cần vận hành. Chấp nhận độ trễ vài giây theo chu kỳ quét | Cấy `OUTBOX_EVENT` vào schema `payment` và `ledger` ở Chặng 3 |
| `ADR-04` | 3.3 | Chống trùng lệnh và xử lý lệnh treo ở liên ngân hàng | Idempotent Receiver ở biên API; Sweeper trong Worker quét khoản giữ hết `HOLD_TTL` | Tự giải tỏa tiền ngay khi đối tác không trả lời | Tránh tạo đúp lệnh khi ứng dụng gửi lại; tự giải tỏa có thể chi tiền hai lần, trái `INV-LEDGER-02` | Cấy `IDEMPOTENCY_RECORD`, `EXTERNAL_CALL_LOG` vào schema `payment`; vẽ `sequenceDiagram` tra soát lệnh treo |
| `ADR-05` | 3.3 | Kênh nhận báo cáo quyết toán (`OQ-04`) | Worker lấy tệp quyết toán qua SFTP mỗi ngày sau `CUTOFF_WINDOW` | Gọi tra cứu trực tuyến từng lệnh | Mạng Liên ngân hàng chỉ cung cấp tệp ngày; đối soát vốn theo lô. Chấp nhận phát hiện sai lệch chậm tới một ngày | Định dạng tệp và cách nạp vào schema `recon` ở Bước 4 |
