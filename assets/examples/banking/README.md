<!-- software-design:state -->
# Tài liệu thiết kế — Hệ thống Thanh toán & Sổ cái

Thư mục này là bộ tài liệu thiết kế trước khi triển khai, do skill `software-design` duy trì.
Mở các file dưới đây bằng trình xem Markdown có hỗ trợ Mermaid.

| Bước | Nội dung | Trạng thái | Tài liệu |
| :--- | :--- | :--- | :--- |
| 1 | Bối cảnh hệ thống & Thực thể hạt nhân | Đã duyệt (2026-12-18) | [Bối cảnh & Thực thể](01-context.md) · [Từ điển](glossary.md) |
| 2 | Phân tích & phân rã vùng nghiệp vụ + hành vi | Đã duyệt (2026-12-18) | [Bản đồ vùng](02-domains.md) · [Các vùng](domains/) |
| 3 | Kiến trúc tổng thể (HLD) | Chưa bắt đầu | — |
| 4 | Thiết kế chi tiết (LLD) | Chưa bắt đầu | — |

Câu hỏi treo của mọi bước: [open-questions.md](open-questions.md)

## Tiến độ Bước 2

Bản đồ vùng (Mục 1): Đã duyệt (2026-12-18)

| Thứ tự | Mã vùng | Vai trò | Trạng thái | Vòng | Gợn sóng | Việc còn dở (Delta Queue) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `LEDGER` | Core | Đã khóa | 2 | 0 | — |
| 2 | `PAYMENT` | Core | Đã khóa | 1 | 0 | — |
| 3 | `PROFILE` | Supporting | Đã khóa | 1 | 0 | — |
| 4 | `RECON` | Supporting | Đã khóa | 1 | 0 | — |

Đang chờ người dùng: —

## Nhật ký cổng duyệt

| Ngày | Bước | Sự kiện | Ghi chú |
| :--- | :--- | :--- | :--- |
| 2026-12-18 | 1 | Xin duyệt | Script kiểm 0 FAIL, 0 WARN; script render 0 nhãn chồng |
| 2026-12-18 | 1 | Duyệt | Đạt 8/8 tiêu chí; 2 câu hỏi treo chuyển sang Bước 2 và Bước 4 |
| 2026-12-18 | 2 (Mục 1) | Xin duyệt | 4 vùng (2 Core, 2 Supporting); `BALANCE` tách về vùng `LEDGER`; thêm `RECON_BATCH` |
| 2026-12-18 | 2 (Mục 1) | Duyệt | Đạt tiêu chí 1; không có điểm Claude đề xuất |
| 2026-12-18 | 2 | Xin duyệt | Script kiểm 0 FAIL, 0 WARN; script render 0 nhãn chồng; đóng `OQ-01`, thêm `OQ-03` tới `OQ-05` |
| 2026-12-18 | 2 | Duyệt | Đạt 10/10 tiêu chí; vùng `LEDGER` chạy 2 vòng (thêm `EXPIRED_PENDING_RECON` sau khi chốt `INV-LEDGER-02`) |
