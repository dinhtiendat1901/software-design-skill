<!-- software-design:dong-bo:bat-dau — khối do skill software-design ghi khi duyệt Bước 4. Ghi lại khối thì thay đúng phần giữa hai dấu này, không đụng phần khác của CLAUDE.md. -->
## Luật giữ thiết kế đồng bộ khi triển khai

Hồ sơ thiết kế trong `{{docs/design}}` là **nguồn sự thật**. Code và hồ sơ phải luôn khớp nhau.

**Trước khi viết code lệch hồ sơ, dừng lại.** Lệch là khi việc sắp làm thêm, đổi hay bỏ một thứ hồ sơ
đã chốt:
- bảng, cột, kiểu, ràng buộc, chỉ mục (`04-data.md`);
- API, cổng module, cổng đối tác, sự kiện, DTO (`04-contracts.md`);
- ranh giới giao dịch, khóa, luồng (`04-flows.md`); mã lỗi (`04-errors.md`);
- thực thể, quy tắc, bất biến, trạng thái, vòng đời, vai trò (`domains/*.md`, `glossary.md`);
- container, kho dữ liệu, kênh giao tiếp, quyết định kiến trúc (`03-architecture.md`, `adr.md`);
- tác nhân, hệ thống ngoài, phạm vi, tính năng mới (`01-context.md`).

Khi đó:
1. Nói rõ chỗ lệch: tài liệu nào, phần tử nào, đổi thành gì.
2. Hỏi người dùng một câu lựa chọn: `Cập nhật thiết kế trước` (khuyến nghị) / `Làm theo hồ sơ hiện tại`
   / `Bỏ thay đổi`.
3. Cập nhật thiết kế bằng skill `software-design` (thủ tục "Thay đổi sau khi thiết kế khép"): mở lại
   bước sớm nhất bị chạm, rà lại các bước sau, duyệt lại. Chỉ viết code cho phần đó sau khi hồ sơ đã
   được duyệt lại.
4. Chỉ đổi chữ mà không đổi nghĩa (tên hiển thị, lỗi chính tả, chú thích) thì sửa thẳng tài liệu và ghi
   dòng `Sửa chữ Bước N` vào Nhật ký cổng duyệt trong `{{docs/design}}/README.md`.

**Phát hiện code đã lệch hồ sơ** (ai đó sửa tay trước đó): báo người dùng chỗ lệch và hỏi một câu lựa
chọn: `Đưa thay đổi của code vào hồ sơ` / `Sửa code theo hồ sơ`. Không tự chọn thay người dùng.

**Xong một việc có chạm phần đã thiết kế:** đối chiếu lại code vừa viết với các tài liệu trên, và báo
ngắn trong câu trả lời rằng hồ sơ vẫn khớp, hay chỗ nào còn phải cập nhật.

Luật này không áp cho chi tiết hồ sơ để tự do: cách tổ chức lớp, hàm, tệp bên trong một module, thư
viện phụ trợ, code kiểm thử.
<!-- software-design:dong-bo:ket-thuc -->
