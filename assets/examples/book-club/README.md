<!-- software-design:state -->
# Tài liệu thiết kế — Sổ mượn sách câu lạc bộ

Thư mục này là bộ tài liệu thiết kế trước khi triển khai, do skill `software-design` duy trì.
Mở các file dưới đây bằng trình xem Markdown có hỗ trợ Mermaid.

| Bước | Nội dung | Trạng thái | Tài liệu |
| :--- | :--- | :--- | :--- |
| 1 | Bối cảnh hệ thống & Thực thể hạt nhân | Đã duyệt (2026-12-20) | [Bối cảnh & Thực thể](01-context.md) · [Từ điển](glossary.md) |
| 2 | Phân tích & phân rã vùng nghiệp vụ + hành vi | Đã duyệt (2026-12-20) | [Bản đồ vùng](02-domains.md) · [Các vùng](domains/) |
| 3 | Kiến trúc tổng thể (HLD) | Đã duyệt (2026-12-20) | [Kiến trúc](03-architecture.md) · [ADR](adr.md) |
| 4 | Thiết kế chi tiết (LLD) | Đã duyệt (2026-12-20) | [Dữ liệu](04-data.md) · [Hợp đồng](04-contracts.md) · [Luồng](04-flows.md) · [Mã lỗi](04-errors.md) |

Câu hỏi treo của mọi bước: [open-questions.md](open-questions.md)

## Hồ sơ quy mô

Chốt ở cổng Bước 1. Số đo lúc chốt: 1 tác nhân, 0 hệ thống ngoài, 2 thực thể hạt nhân.

| Mục | Giá trị | Ghi chú |
| :--- | :--- | :--- |
| Hạng | Gọn | Mọi số đo trong ngưỡng Gọn |
| Giao dịch nhạy cảm | Không — một thủ thư thao tác, không có tiền hay chỗ giữ | Bảng Kiểm soát đồng thời và luồng kỹ thuật ghi `Không áp dụng`; `Idempotency-Key` tùy chọn |

Lịch sử đổi hạng: chưa có.

## Tiến độ Bước 2

Bản đồ vùng (Mục 1): Không áp dụng — hạng Gọn, một vùng

| Thứ tự | Mã vùng | Vai trò | Trạng thái | Vòng | Gợn sóng | Việc còn dở (Delta Queue) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `LENDING` | Core | Đã khóa | 1 | 0 | — |

Đang chờ người dùng: —

## Tiến độ Bước 3

| Bước con | Nội dung | Trạng thái | ADR |
| :--- | :--- | :--- | :--- |
| 3.1 | Phong cách kiến trúc & khối thực thi | Đã chốt | `ADR-01` |
| 3.2 | Lưu trữ & cô lập dữ liệu | Đã chốt | `ADR-02` |
| 3.3 | Giao tiếp & chịu lỗi | Đã chốt | Không có ngã rẽ: một vùng, không có hệ thống ngoài |
| 3.4 | Hợp nhất `C4Container` & cổng duyệt | Đã chốt | — |

Đang chờ người dùng: —

Ghi chú cho bước con sau: —

## Tiến độ Bước 4

| Bước con | Nội dung | Trạng thái | ADR |
| :--- | :--- | :--- | :--- |
| 4.1 | CSDL vật lý & `erDiagram` Chặng 3 | Đã chốt | — |
| 4.2 | Hợp đồng 3 đường biên | Đã chốt | — |
| 4.3 | Luồng kỹ thuật, khóa đồng thời, chỉ mục | Đã chốt | — |
| 4.4 | Mã lỗi, khớp 3 chiều, đóng sổ | Đã chốt | — |

Đang chờ người dùng: —

Ghi chú cho bước con sau: —

## Bàn giao lập trình

Hồ sơ thiết kế đã khép ngày 2026-12-20. Viết code ở **phiên mới** (ngữ cảnh sạch), chỉ nạp các file
dưới đây; skill thiết kế không viết code.

| Thứ tự | File | Dùng để |
| :--- | :--- | :--- |
| 1 | `04-data.md` | Migration: bảng, khóa, `CHECK`, chỉ mục |
| 2 | `04-contracts.md` | API và DTO |
| 3 | `04-flows.md` | Không có luồng kỹ thuật riêng (`Không áp dụng`) |
| 4 | `04-errors.md` | Kiểm thực đầu vào, mã lỗi, vỏ lỗi |
| 5 | `adr.md` | Ràng buộc kiến trúc phải giữ, phương án đã loại |
| 6 | `03-architecture.md`, `domains/*.md`, `glossary.md` | Nghĩa nghiệp vụ, bất biến khi cần |

Ràng buộc ADR phải giữ khi viết code:

| ADR | Ràng buộc xuống code |
| :--- | :--- |
| `ADR-01` | Không thêm tiến trình nền khi chưa có việc chạy theo lịch; mọi lệnh ghi đi qua module `LENDING` |
| `ADR-02` | Mọi bảng ở schema `main`; giao dịch ghi mở bằng `BEGIN IMMEDIATE`; sao lưu file CSDL mỗi tuần |

Câu hỏi treo đã Hoãn: `OQ-01` — nhắc trả quá hạn bằng tin nhắn để phiên bản sau.

Việc phải có trước khi viết code: Không có.

Luật dùng từ điển khi triển khai: ghi ở `CLAUDE.md` của gốc dự án (khối `software-design:luat-tu-dien`).
Khi trả lời, gọi khái niệm bằng đúng từ của từ điển (Tên hiển thị, lần đầu kèm Thuật ngữ chuẩn); từ chưa
có trong từ điển thì giải thích ở cuối câu trả lời.

Luật giữ thiết kế đồng bộ khi triển khai: ghi ở `CLAUDE.md` của gốc dự án (khối `software-design:dong-bo`).
Hồ sơ này là nguồn sự thật: việc code lệch hồ sơ thì cập nhật thiết kế trước bằng skill `software-design`
(mở lại bước sớm nhất bị chạm, rà lại các bước sau), rồi mới code.

## Nhật ký cổng duyệt

| Ngày | Bước | Sự kiện | Ghi chú |
| :--- | :--- | :--- | :--- |
| 2026-12-20 | 1 | Xin duyệt | Script kiểm 0 FAIL; hạng đề xuất Gọn (1 tác nhân, 0 hệ thống ngoài, 2 thực thể hạt nhân) |
| 2026-12-20 | 1 | Duyệt | Đạt 8/8 tiêu chí; người dùng chốt hạng Gọn, không có giao dịch nhạy cảm |
| 2026-12-20 | 2 | Xin duyệt | Một vùng `LENDING`, không có bản đồ vùng (hạng Gọn); 3 bất biến |
| 2026-12-20 | 2 | Duyệt | Đạt 10/10 tiêu chí |
| 2026-12-20 | 3 (chung cổng với 4) | Xin duyệt | Một ứng dụng web, SQLite mức cô lập 1; 2 ADR; ma trận không áp dụng |
| 2026-12-20 | 3+4 | Xin duyệt | 2 bảng, 4 hợp đồng, không luồng kỹ thuật, 6 mã lỗi; đóng `OQ-02` |
| 2026-12-20 | 3+4 | Duyệt | Đạt mọi tiêu chí Bước 3 và 4; `OQ-01` đã Hoãn từ Bước 1; ghi mục Bàn giao lập trình |
