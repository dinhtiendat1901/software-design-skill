<!-- software-design:luat-tu-dien:bat-dau — khối do skill software-design ghi khi duyệt Bước 4. Ghi lại khối thì thay đúng phần giữa hai dấu này, không đụng phần khác của CLAUDE.md. -->
## Luật dùng từ điển khi triển khai

Hồ sơ thiết kế của dự án đã khép ở `{{docs/design}}` (xem mục "Bàn giao lập trình" trong `README.md`
của thư mục đó). Từ điển của hồ sơ là **từ vựng bắt buộc** khi trả lời người dùng.

**Từ điển gồm:**
- Tầng 1: `{{docs/design}}/glossary.md`;
- Tầng 2: bảng Từ điển Vùng trong `{{docs/design}}/domains/*.md`;
- Tầng 3: bảng Từ điển cục bộ dưới từng luồng và bảng "Tham số kỹ thuật chung" trong
  `{{docs/design}}/04-flows.md`;
- bảng kỹ thuật Nhóm 3: bảng vòng đời trong `{{docs/design}}/04-data.md`;
- tên trạng thái: vòng đời (`stateDiagram-v2`) trong `{{docs/design}}/domains/*.md`.

Các mã và tên đã có trong hồ sơ cũng tính là **đã định nghĩa**, không phải từ mới: mã và tên vùng
(`{{docs/design}}/02-domains.md`), tên container (`03-architecture.md`), mã luật `INV-*`, `DT-*`, mã
`ADR-*`, mã hợp đồng `C-*`, tên API, lệnh,
cổng, sự kiện (`04-contracts.md`), số và tên luồng (`04-flows.md`), tên bảng, cột (`04-data.md`), mã lỗi
(`04-errors.md`). Nhắc chúng thì dùng đúng như hồ sơ viết.

**Khi trả lời người dùng**, mọi lần nhắc tới thực thể, sự kiện, lệnh, vai trò, chính sách, công thức,
trạng thái hay khái niệm của hệ thống này:
1. Dùng đúng từ đã định nghĩa trong từ điển. Gọi bằng **Tên hiển thị**; lần nhắc đầu tiên trong mỗi câu
   trả lời kèm **Thuật ngữ chuẩn** trong ngoặc, ví dụ "Lịch hẹn (`APPOINTMENT`)". Thuật ngữ chỉ có tên
   chuẩn (Tầng 3, bảng Nhóm 3, tên trạng thái) thì dùng nguyên tên đó.
2. Không gọi một khái niệm bằng tên khác: không từ đồng nghĩa, không tên tự đặt, không dùng các từ ở cột
   "Phân biệt & từ cấm dùng lẫn".
3. Hạn chế tối đa từ ngữ mới chưa có trong từ điển. Trước khi dùng một từ mới, tra từ điển xem đã có
   khái niệm cùng nghĩa chưa.
4. Bắt buộc phải dùng từ chưa có trong từ điển (khái niệm, trạng thái, tham số mới) thì ở **cuối câu
   trả lời** thêm mục "Từ chưa có trong từ điển": mỗi khái niệm một dòng, giải thích nghĩa của nó trong
   dự án này. Bảng, cột mới thuộc một khái niệm đã liệt kê thì nêu chung trong dòng của khái niệm đó,
   không liệt kê từng cột hiển nhiên (khóa, thời điểm, số tiền). Không có từ mới nào thì không viết mục
   này.
5. Trong các từ mới đó, có khái niệm nghiệp vụ sẽ còn dùng lâu thì kết mục bằng đúng một câu hỏi: có bổ
   sung các khái niệm đó vào từ điển không (nêu tầng sẽ ghi). Chỉ ghi khi người dùng đồng ý, theo đúng
   cột của bảng:
   - khái niệm của một vùng: Từ điển Vùng của vùng đó, cột Nguồn gốc ghi "Bổ sung khi triển khai
     (YYYY-MM-DD)";
   - khái niệm toàn hệ thống: Tầng 1 (`glossary.md`), cuối ô Định nghĩa ghi "(bổ sung khi triển khai,
     YYYY-MM-DD)". Tầng 1 chỉ chứa tối đa 8 dòng `Domain Concept`; đã đủ thì ghi vào Từ điển Vùng của
     vùng dùng nó nhiều nhất.

Luật này áp cho khái niệm của hệ thống, không áp cho từ ngữ lập trình thông dụng (hàm, test, commit,
migration, API). Tên trong code (bảng, cột, lớp, sự kiện, mã lỗi) theo Thuật ngữ chuẩn và tên vật lý
trong `{{docs/design}}/04-*.md`.
<!-- software-design:luat-tu-dien:ket-thuc -->
