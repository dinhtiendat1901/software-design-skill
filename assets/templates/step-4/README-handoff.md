## Bàn giao lập trình

<!-- Thêm mục này vào README.md ngay sau khi người dùng duyệt Bước 4 (trước "Nhật ký cổng duyệt"). -->

Hồ sơ thiết kế đã khép ngày {{YYYY-MM-DD}}. Viết code ở **phiên mới** (ngữ cảnh sạch), chỉ nạp các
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
| `{{ADR-01}}` | {{…}} |

Câu hỏi treo đã Hoãn: {{`OQ-xx` — lý do / Không có}}.

Việc phải có trước khi viết code: {{tài liệu API đối tác còn thiếu, đường mạng, tài khoản đối tác… / Không có}}.

Luật dùng từ điển khi triển khai: ghi ở `CLAUDE.md` của gốc dự án (khối `software-design:luat-tu-dien`).
Khi trả lời, gọi khái niệm bằng đúng từ của từ điển (Tên hiển thị, lần đầu kèm Thuật ngữ chuẩn); từ chưa
có trong từ điển thì giải thích ở cuối câu trả lời.

Luật giữ thiết kế đồng bộ khi triển khai: ghi ở `CLAUDE.md` của gốc dự án (khối `software-design:dong-bo`).
Hồ sơ này là nguồn sự thật: việc code lệch hồ sơ thì cập nhật thiết kế trước bằng skill `software-design`
(mở lại bước sớm nhất bị chạm, rà lại các bước sau), rồi mới code.
