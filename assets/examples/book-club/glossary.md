# Từ điển

> Tầng dưới kế thừa tầng trên, không định nghĩa lại khái niệm đã có. Mọi thực thể trên mọi
> `erDiagram` phải có dòng trong Từ điển, tên khớp từng ký tự với cột Thuật ngữ chuẩn.

## Tầng 1 — Từ điển Cốt lõi

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại | Định nghĩa nghiệp vụ | Phân biệt & từ cấm dùng lẫn |
| :--- | :--- | :--- | :--- | :--- |
| `LIBRARIAN` | Thủ thư | Actor | Thành viên ban điều hành được giao ghi đầu sách và ghi mượn, trả cho hội viên. | Không gọi là "admin" hay "quản trị viên"; hội viên mượn sách không dùng hệ thống. |
| `BOOK` | Đầu sách | Entity (Seed) | Một cuốn sách vật lý của câu lạc bộ, có mã dán trên gáy. | Không gọi là "tựa sách": hai cuốn cùng tựa là hai đầu sách khác mã. |
| `LOAN` | Lượt mượn | Entity (Seed) | Một lần một hội viên mượn một đầu sách, từ lúc mượn tới lúc trả. | Không gọi là "phiếu mượn" hay "đơn mượn". |
