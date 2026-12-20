# Nhật ký quyết định kiến trúc (ADR)

Dùng chung từ Bước 3 trở đi; Bước 4 ghi tiếp vào cùng bảng. Ghi ngay tại điểm chốt. Mã tăng dần,
không dùng lại. Quyết định bị thay thì không xóa: ghi `(Thay bởi ADR-xx)` cuối ô Quyết định và thêm
dòng mới.

| Mã ADR | Bước | Điểm rẽ | Quyết định đã chốt | Phương án đã loại | Lý do & đánh đổi chấp nhận | Ràng buộc xuống Bước 4 & code |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ADR-01` | 3.1 | Phong cách kiến trúc, container, ngăn xếp công nghệ | Một ứng dụng web duy nhất (Python, FastAPI, trang HTML) chạy module `LENDING` | Tách API và tiến trình nền: chưa có việc nền; ứng dụng di động riêng: thủ thư dùng máy tính của câu lạc bộ | Một người dùng, ít tiến trình dễ vận hành và sao lưu | Không thêm tiến trình nền khi chưa có việc chạy theo lịch; mọi lệnh ghi đi qua module `LENDING` |
| `ADR-02` | 3.2 | Kho gốc và mức cô lập dữ liệu | SQLite một file, mức cô lập 1, chung schema `main` | PostgreSQL trên máy chủ riêng: thừa cho một người dùng; kho phụ trợ (Redis): không có bài toán cần | Một người ghi, dữ liệu vài nghìn dòng; sao lưu bằng chép file | Mọi bảng ở schema `main`; giao dịch ghi mở bằng `BEGIN IMMEDIATE`; sao lưu file CSDL mỗi tuần |
