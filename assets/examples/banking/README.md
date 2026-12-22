<!-- software-design:state -->
# Tài liệu thiết kế — Hệ thống Thanh toán & Sổ cái

Thư mục này là bộ tài liệu thiết kế trước khi triển khai, do skill `software-design` duy trì.
Mở các file dưới đây bằng trình xem Markdown có hỗ trợ Mermaid.

| Bước | Nội dung | Trạng thái | Tài liệu |
| :--- | :--- | :--- | :--- |
| 1 | Bối cảnh hệ thống & Thực thể hạt nhân | Đã duyệt (2026-12-18) | [Bối cảnh & Thực thể](01-context.md) · [Từ điển](glossary.md) |
| 2 | Phân tích & phân rã vùng nghiệp vụ + hành vi | Đã duyệt (2026-12-18) | [Bản đồ vùng](02-domains.md) · [Các vùng](domains/) |
| 3 | Kiến trúc tổng thể (HLD) | Đã duyệt (2026-12-19) | [Kiến trúc](03-architecture.md) · [ADR](adr.md) |
| 4 | Thiết kế chi tiết (LLD) | Đã duyệt (2026-12-20) | [Dữ liệu](04-data.md) · [Hợp đồng](04-contracts.md) · [Luồng](04-flows.md) · [Mã lỗi](04-errors.md) |

Câu hỏi treo của mọi bước: [open-questions.md](open-questions.md)

## Hồ sơ quy mô

Chốt ở cổng Bước 1. Số đo lúc chốt: 2 tác nhân, 2 hệ thống ngoài, 5 thực thể hạt nhân.

| Mục | Giá trị | Ghi chú |
| :--- | :--- | :--- |
| Hạng | Chuẩn | 5 thực thể hạt nhân (Gọn tối đa 4), 2 hệ thống ngoài (Gọn tối đa 1) |
| Giao dịch nhạy cảm | Có — chuyển tiền, giữ tiền trên số dư | Bật khóa đồng thời, `Idempotency-Key`, `UNKNOWN_TIMEOUT` ở Bước 4 |

Lịch sử đổi hạng: chưa có.

## Tiến độ Bước 2

Bản đồ vùng (Mục 1): Đã duyệt (2026-12-18)

| Thứ tự | Mã vùng | Vai trò | Trạng thái | Vòng | Gợn sóng | Việc còn dở (Delta Queue) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `LEDGER` | Core | Đã khóa | 2 | 0 | — |
| 2 | `PAYMENT` | Core | Đã khóa | 1 | 0 | — |
| 3 | `PROFILE` | Supporting | Đã khóa | 1 | 0 | — |
| 4 | `RECON` | Supporting | Đã khóa | 1 | 0 | — |

Đang chờ người dùng: —

## Tiến độ Bước 3

| Bước con | Nội dung | Trạng thái | ADR |
| :--- | :--- | :--- | :--- |
| 3.1 | Phong cách kiến trúc & khối thực thi | Đã chốt | `ADR-01` |
| 3.2 | Lưu trữ & cô lập dữ liệu | Đã chốt | `ADR-02` |
| 3.3 | Giao tiếp & chịu lỗi | Đã chốt | `ADR-03`, `ADR-04`, `ADR-05` |
| 3.4 | Hợp nhất `C4Container` & cổng duyệt | Đã chốt | — |

Đang chờ người dùng: —

Ghi chú cho bước con sau: —

## Tiến độ Bước 4

| Bước con | Nội dung | Trạng thái | ADR |
| :--- | :--- | :--- | :--- |
| 4.1 | CSDL vật lý & `erDiagram` Chặng 3 | Đã chốt | `ADR-06`, `ADR-07`, `ADR-08` |
| 4.2 | Hợp đồng 3 đường biên | Đã chốt | — |
| 4.3 | Luồng kỹ thuật, khóa đồng thời, chỉ mục | Đã chốt | `ADR-09`, `ADR-10`, `ADR-11`, `ADR-12` |
| 4.4 | Mã lỗi, khớp 3 chiều, đóng sổ | Đã chốt | — |

Đang chờ người dùng: —

Ghi chú cho bước con sau: —

## Bàn giao lập trình

Hồ sơ thiết kế đã khép ngày 2026-12-20. Viết code ở **phiên mới** (ngữ cảnh sạch), chỉ nạp các
file dưới đây; skill thiết kế không viết code.

| Thứ tự | File | Dùng để |
| :--- | :--- | :--- |
| 1 | `04-data.md` | Migration: bảng, khóa, `CHECK`, chỉ mục, hạn dọn bảng Nhóm 3 |
| 2 | `04-contracts.md` | API, DTO, cổng module, cổng đối tác, sự kiện |
| 3 | `04-flows.md` | Ranh giới giao dịch, khóa đồng thời, nhánh lỗi, tham số kỹ thuật |
| 4 | `04-errors.md` | Kiểm thực đầu vào, mã lỗi, vỏ lỗi, `Retryable` |
| 5 | `adr.md` | Ràng buộc kiến trúc phải giữ, phương án đã loại |
| 6 | `03-architecture.md`, `domains/*.md`, `glossary.md` | Nghĩa nghiệp vụ, vòng đời, bất biến khi cần |

Ràng buộc ADR phải giữ khi viết code:

| ADR | Ràng buộc xuống code |
| :--- | :--- |
| `ADR-01` | Mỗi vùng một module có cổng công khai; cấm import lớp nội bộ hay đọc bảng xuyên module |
| `ADR-02` | Khối tham chiếu chỉ giữ định danh; cấm khóa ngoại và `JOIN` xuyên schema; mỗi schema chỉ module chủ được ghi |
| `ADR-03` | Transactional Outbox trên chính PostgreSQL; không dựng Kafka hay RabbitMQ |
| `ADR-04` | Idempotent Receiver ở biên API; không tự giải tỏa tiền khi đối tác không trả lời |
| `ADR-05` | Kết quả quyết toán lấy qua tệp SFTP hằng ngày |
| `ADR-06` | Mọi bảng `PK uuid`, UUIDv7 sinh ở ứng dụng |
| `ADR-07` | Tiền `numeric(19,4)` kèm `currency`; cấm số thực cho tiền |
| `ADR-08` | Đối soát chỉ đọc bảng `recon` (`received_events`, `settlement_lines`) |
| `ADR-09` | Tạo lệnh lấy khóa tư vấn theo `customer_id` trước khi cộng `DAILY_SPENT` |
| `ADR-10` | Bộ chuyển Outbox của mỗi vùng chỉ ghi `outbox_events` của vùng mình; phía nhận lọc trùng |
| `ADR-11` | Xác nhận lệnh: đóng bản ghi chống trùng sau cùng; bộ quét chạy tiếp lệnh dở dang, không tự gửi lại sang liên ngân hàng |
| `ADR-12` | Kết luận đối soát: ghi kết luận trước, `applied_at` sau cùng; bộ quét chạy tiếp hồ sơ dở dang |

Câu hỏi treo đã Hoãn: `OQ-05` — nạp hồ sơ khách từ hệ thống quầy để phiên bản sau.

Việc phải có trước khi viết code: tài liệu kỹ thuật kết nối Mạng Liên ngân hàng (định dạng lệnh, mTLS,
mã lỗi) và Cổng Thông báo cho các Adapter của `C-08`, `C-09`, `C-10`; tài khoản môi trường thử của hai
đối tác.

Luật dùng từ điển khi triển khai: ghi ở `CLAUDE.md` của gốc dự án (khối `software-design:luat-tu-dien`).
Khi trả lời, gọi khái niệm bằng đúng từ của từ điển (Tên hiển thị, lần đầu kèm Thuật ngữ chuẩn); từ chưa
có trong từ điển thì giải thích ở cuối câu trả lời.

Luật giữ thiết kế đồng bộ khi triển khai: ghi ở `CLAUDE.md` của gốc dự án (khối `software-design:dong-bo`).
Hồ sơ này là nguồn sự thật: việc code lệch hồ sơ thì cập nhật thiết kế trước bằng skill `software-design`
(mở lại bước sớm nhất bị chạm, rà lại các bước sau), rồi mới code.

## Nhật ký cổng duyệt

| Ngày | Bước | Sự kiện | Ghi chú |
| :--- | :--- | :--- | :--- |
| 2026-12-18 | 1 | Xin duyệt | Script kiểm 0 FAIL, 0 WARN; script render 0 nhãn chồng |
| 2026-12-18 | 1 | Duyệt | Đạt 8/8 tiêu chí; 2 câu hỏi treo chuyển sang Bước 2 và Bước 4 |
| 2026-12-18 | 2 (Mục 1) | Xin duyệt | 4 vùng (2 Core, 2 Supporting); `BALANCE` tách về vùng `LEDGER`; thêm `RECON_BATCH` |
| 2026-12-18 | 2 (Mục 1) | Duyệt | Đạt tiêu chí 1; không có điểm Claude đề xuất |
| 2026-12-18 | 2 | Xin duyệt | Script kiểm 0 FAIL, 0 WARN; script render 0 nhãn chồng; đóng `OQ-01`, thêm `OQ-03` tới `OQ-05` |
| 2026-12-18 | 2 | Duyệt | Đạt 10/10 tiêu chí; vùng `LEDGER` chạy 2 vòng (thêm `EXPIRED_PENDING_RECON` sau khi chốt `INV-LEDGER-02`) |
| 2026-12-19 | 3 | Xin duyệt | Script kiểm 0 FAIL, 0 WARN; script render 0 nhãn chồng; 5 ADR; đóng `OQ-04`, dời `OQ-05` về Bước 1, thêm `OQ-06`, `OQ-07` cho Bước 4 |
| 2026-12-19 | 3 | Duyệt | Đạt 8/8 tiêu chí; người dùng để `OQ-05` chờ, chưa mở lại Bước 1 |
| 2026-12-20 | 4 | Xin duyệt | Script kiểm 0 FAIL, 0 WARN; script render 0 nhãn chồng; 4 schema, 17 hợp đồng, 8 luồng, 31 mã lỗi; ADR `ADR-06` tới `ADR-12`; đóng `OQ-02`, `OQ-03`, `OQ-06`, `OQ-07`; hỏi người dùng về `OQ-05` |
| 2026-12-20 | 4 | Duyệt | Đạt 10/10 tiêu chí; người dùng chọn Hoãn `OQ-05` sang phiên bản sau; ghi mục Bàn giao lập trình |
