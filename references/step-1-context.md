# Bước 1 — Bối cảnh hệ thống & Thực thể hạt nhân

## Mục lục
1. Mục tiêu: nguyên tắc hộp đen
2. Đầu ra
3. Trình tự chạy Bước 1
4. Quy chuẩn: Sơ đồ bối cảnh (`C4Context`) + Phạm vi
5. Quy chuẩn: Từ điển Cốt lõi
6. Quy chuẩn: `erDiagram` Chặng 1
7. Câu hỏi treo ở Bước 1
8. Rào chắn cứng
9. Checklist 8 tiêu chí & script kiểm
10. Ví dụ đầy đủ

---

## 1. Mục tiêu: nguyên tắc hộp đen

Cả hệ thống sắp xây là **một hộp đen duy nhất** ở trung tâm. Người dùng và Claude đứng bên ngoài
nhìn vào, trả lời dứt điểm 4 câu hỏi:

1. **Ranh giới phạm vi:** việc gì bên trong hộp (phần mềm tự động hóa/quản lý), việc gì bên ngoài
   (con người làm tay hoặc phần mềm khác chịu trách nhiệm)?
2. **Tác nhân & hệ thống ngoài:** vai trò người dùng nào, hệ thống bên thứ ba hay hệ thống có sẵn
   nào tương tác trực tiếp qua ranh giới?
3. **Luồng vào/ra cấp cao:** mỗi đối tượng bên ngoài gửi gì vào hộp và nhận gì ra?
4. **Ngôn ngữ gốc & thực thể hạt nhân:** thuật ngữ nào phải khóa định nghĩa ngay, thực thể kinh
   doanh bề mặt nào tạo nên bộ khung dữ liệu ban đầu?

## 2. Đầu ra

| Thành phần | File | Mẫu |
| :--- | :--- | :--- |
| 1. Sơ đồ bối cảnh (`C4Context`) + bảng Phạm vi | `01-context.md`, mục 1 | `assets/templates/step-1/01-context.md` |
| 2. Từ điển Cốt lõi (Tầng 1) | `glossary.md` | `assets/templates/step-1/glossary.md` |
| 3. Thực thể hạt nhân — `erDiagram` Chặng 1 | `01-context.md`, mục 2 | như thành phần 1 |
| Phụ lục: Câu hỏi treo | `open-questions.md` | `assets/templates/step-1/open-questions.md` |
| File trạng thái | `README.md` | `assets/templates/step-1/README.md` |

Ba thành phần chính dùng chung một bộ từ vựng:
- Mọi `Person` và `System_Ext` trên `C4Context` có dòng trong Từ điển. **Nhãn hiển thị** của chúng
  (tham số thứ 2) trùng từng ký tự với cột *Tên hiển thị*.
- Mọi thực thể trên `erDiagram` có dòng trong Từ điển, tên trùng từng ký tự với cột *Thuật ngữ chuẩn*.

## 3. Trình tự chạy Bước 1

**a. Thu đầu vào.** Đọc mô tả của người dùng và các tài liệu yêu cầu họ chỉ ra. Không phân tích
mã nguồn ứng dụng ở bước này: hệ thống là hộp đen.

**b. Ngưỡng dựng nháp.** Đủ để dựng nháp khi đã biết (1) hệ thống làm gì, trong một câu, và
(2) ít nhất một tác nhân dùng nó.
- Chưa đủ ngưỡng: hỏi 2–3 câu nhắm thẳng vào hai điều đó, mỗi câu kèm phương án gợi ý.
- Đủ ngưỡng: tạo `docs/design/` từ 4 file mẫu, điền những gì đã biết, gắn `[Giả định]` cho chỗ
  phải đoán, đặt Bước 1 là `Đang làm` trong `README.md`, rồi báo người dùng mở các file để xem.
- Thư mục `docs/design/` đã có: đọc lại, không tạo mới (xem `foundations.md` mục 2).

**c. Vòng hỏi đáp.** Theo giao thức trong `foundations.md` mục 3. Thứ tự ưu tiên khi chọn câu
hỏi: ranh giới phạm vi → tác nhân & hệ thống ngoài → luồng vào/ra → thuật ngữ & thực thể hạt nhân
→ các `[Giả định]` còn lại.

**d. Khi nào xong.** Bốn câu hỏi ở mục 1 đã có câu trả lời được xác nhận, không còn
`[Giả định]` (hoặc người dùng chấp nhận để lại), và checklist mục 9 đạt. Khi đó chuyển sang cổng
duyệt (`foundations.md` mục 4).

## 4. Quy chuẩn: Sơ đồ bối cảnh (`C4Context`) + Phạm vi

Thường chỉ **một** sơ đồ `C4Context` cho cả hệ thống. Chỉ tách nhiều sơ đồ khi hệ sinh thái gồm
nhiều hệ thống độc lập quá lớn, và phải hỏi người dùng trước.

| Phần tử | Cú pháp | Quy tắc | Lỗi cần chặn |
| :--- | :--- | :--- | :--- |
| Tác nhân con người | `Person(alias, "Tên vai trò", "Mô tả ngắn")` | Chia theo **vai trò nghiệp vụ**. Một người ngoài đời có hai vai trò với mục tiêu khác hẳn nhau (vừa mua vừa bán) → hai `Person`. Mô tả tối đa 1 câu về mục đích dùng hệ thống. | Chia theo chức danh hành chính không khác nhau về nghiệp vụ (`Chuyên viên kho bậc 1` / `bậc 2` cùng luồng thao tác). |
| Ranh giới & hệ thống trung tâm | `System_Boundary(b0, "Ranh giới hệ thống (In-scope)") { System(sys, "Tên hệ thống", "Mô tả") }` | Đúng **một** `System` hộp đen, nằm trong `System_Boundary`. Mô tả 1 câu về trách nhiệm cốt lõi. | Mở hộp đen sớm: `Web App`, `Mobile App`, `Backend API`, `PostgreSQL`, `Redis`, mọi `Container*` / `Component*` (việc của Bước 3). |
| Hệ thống ngoài | `System_Ext(alias, "Tên hệ thống ngoài", "Mô tả ngắn")` | Dịch vụ bên thứ ba (cổng thanh toán, vận chuyển, SMS/Email) hoặc phần mềm có sẵn (ERP, core banking cũ) trao đổi dữ liệu trực tiếp với hộp đen. | Vẽ hạ tầng chung không mang ngữ nghĩa tích hợp: Internet, DNS, "Cloud AWS". |
| Quan hệ | `Rel(from, to, "Động từ + thông tin trao đổi")` | Mọi mũi tên có nhãn bắt đầu bằng **động từ cụ thể + đối tượng thông tin** ("Đặt đơn hàng và tra cứu trạng thái vận đơn"). Chiều mũi tên là bên chủ động khởi phát. | Nhãn vô nghĩa: "Sử dụng", "Kết nối", "Tương tác", "API", "Dữ liệu". Chi tiết giao thức sớm: "POST /api/v2/checkout JSON", hay tham số công nghệ thứ 4 của `Rel`. |

**Bảng Phạm vi** ngay dưới sơ đồ trả lời câu hỏi 1: liệt kê ngắn từng trách nhiệm *Trong phạm vi*
và *Ngoài phạm vi*. Mục *Ngoài phạm vi* ghi rõ ai/hệ thống nào làm thay. Sơ đồ chỉ cho thấy cái
gì nằm trong ranh giới. Bảng này giữ lại những gì đã chủ động loại ra, để khỏi bàn lại.

Cú pháp và bố cục đã kiểm render (Mermaid 11.17):
```mermaid
C4Context
    title Sơ đồ bối cảnh — Hệ thống X
    Person(alias1, "Tên vai trò", "Mục đích dùng hệ thống")
    System_Boundary(b0, "Ranh giới hệ thống (In-scope)") {
        System(sys, "Hệ thống X", "Trách nhiệm cốt lõi trong một câu")
    }
    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(ext1, "Tên hệ thống ngoài", "Vai trò của nó với hệ thống X")
    }
    Rel(alias1, sys, "Động từ + thông tin trao đổi")
    Rel(sys, ext1, "Động từ + thông tin trao đổi")
    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="2")
```

**Bố cục.** Mermaid tự xếp `C4Context` theo thứ tự khai báo, không cho kéo thả. Để sơ đồ dễ đọc:
- Khai báo theo thứ tự: mọi `Person` → `System_Boundary` chứa hệ thống trung tâm → một
  `Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi")` gom mọi `System_Ext` → các `Rel` →
  `UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="2")`. Kết quả: tác nhân ở hàng trên,
  hệ thống ở giữa, hệ thống ngoài bên phải. Khung "Hệ thống bên ngoài" chỉ để gom cho gọn, không
  phải một hệ thống. Không đặt `System_Ext` hay `Person` vào trong `System_Boundary`.
- Có trên 3 tác nhân thì tăng `$c4ShapeInRow` lên 3 hoặc 4.
- Nhãn mũi tên chồng lên nhau thì dời nhãn bằng
  `UpdateRelStyle(from, to, $offsetX="-150", $offsetY="-40")` (đặt trước `UpdateLayoutConfig`).
  Ví dụ ngân hàng ở mục 10 có dùng. Người dùng thấy sơ đồ rối thì hỏi họ chỗ nào chồng để dời.

**Bẫy cú pháp.** Trình phân tích `C4Context` của Mermaid rất dễ dãi: một dòng thiếu `)` hay thiếu
`"` không báo lỗi mà phần tử đó **biến mất im lặng** khỏi sơ đồ. Mỗi phần tử một dòng, đóng đủ
ngoặc và dấu nháy. Script kiểm ở mục 9 báo những dòng như vậy.

## 5. Quy chuẩn: Từ điển Cốt lõi

Bảng Markdown, không viết đoạn văn. Ở Bước 1 khoảng **5–15** khái niệm gốc toàn cục, gồm:
1. mọi `Person` và `System_Ext` trên `C4Context`;
2. mọi thực thể trên `erDiagram` Chặng 1, không sót cái nào;
3. khái niệm, quy tắc hay đại lượng nghiệp vụ toàn cục không thành thực thể nhưng đã xuất hiện khi
   bàn phạm vi (ví dụ *Kỳ đối soát*, *Hạn mức ngày*, *Đơn vị tiền tệ gốc*).

| Cột | Quy tắc |
| :--- | :--- |
| Thuật ngữ chuẩn | Không có dấu cách. Với thực thể: đúng kiểu đặt tên của `erDiagram` (mặc định `UPPER_SNAKE_CASE`). Các dòng khác dùng cùng kiểu cho đồng bộ. Viết trong backtick. |
| Tên hiển thị | Tên tiếng Việt. Với tác nhân và hệ thống ngoài: trùng từng ký tự nhãn trên `C4Context`. |
| Phân loại | Một hoặc nhiều giá trị, nối bằng ` / `: `Actor`, `External System`, `Entity (Seed)`, `Domain Concept`. Một khái niệm vừa là tác nhân vừa là thực thể (Khách hàng) → `Entity (Seed) / Actor`. |
| Định nghĩa nghiệp vụ | 1–2 câu, gắn với ngữ cảnh hệ thống này, không định nghĩa chung chung. |
| Phân biệt & từ cấm dùng lẫn | Bắt buộc có. Phân biệt với khái niệm gần nghĩa, nêu các tên **không** được dùng thay (`không gọi là User hay Member`). |

## 6. Quy chuẩn: `erDiagram` Chặng 1

Bản đồ khái niệm định hướng, trước khi phân rã vùng nghiệp vụ. Chỉ **Nhóm 1**: thực thể kinh
doanh cốt lõi, thường 5–10 thực thể.

1. **Tên thực thể:** `UPPER_SNAKE_CASE` (hoặc `PascalCase` thống nhất toàn dự án), trùng cột
   *Thuật ngữ chuẩn* của Từ điển.
2. **Quan hệ:** mọi đường nối có ký hiệu bội số Mermaid (`||--||`, `||--o|`, `||--|{`, `||--o{`,
   `}o--o{`…) và nhãn động từ trong `"..."` phản ánh quan hệ nghiệp vụ. Nhiều-nhiều mà bảng trung
   gian chưa có ý nghĩa nghiệp vụ nổi bật thì giữ `}o--o{`. Việc tách bảng để Chặng 2.
3. **Thuộc tính:** ưu tiên để khối rỗng hoặc bỏ khối. Nếu có thì **tối đa 3** thuộc tính định
   danh nghiệp vụ, dùng kiểu khái niệm `string`, `number`, `money`, `datetime`, `date`, `boolean`,
   `enum`, `text`, kèm chú thích ngắn trong `"..."`.
4. **Cấm ở Chặng 1:**
   - kiểu dữ liệu vật lý (`varchar(64)`, `bigint`, `uuid`, `timestamptz`…);
   - khóa `PK`/`FK`/`UK`, chỉ mục, cột `id`/`xxx_id` kỹ thuật, cột đóng dấu (`created_at`,
     `updated_at`, `deleted_at`, `version`);
   - thực thể Nhóm 3 (`IDEMPOTENCY_RECORD`, `OUTBOX_EVENT`, `AUDIT_LOG`…) và thực thể trạng thái
     trung gian sâu Nhóm 2 (`BALANCE_HOLD`, `STATUS_HISTORY`…).

   Người dùng nhắc tới chúng thì ghi vào Câu hỏi treo (Chặng 2 hoặc 3).

Cú pháp đã kiểm render:
```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : "đặt"
    ORDER ||--|{ ORDER_LINE : "gồm"
    PRODUCT ||--o{ ORDER_LINE : "được đặt qua"
    CUSTOMER {
        string customer_code "Mã khách hàng nghiệp vụ"
    }
```

## 7. Câu hỏi treo ở Bước 1

Ghi vào `open-questions.md` (cột: Mã, Vấn đề, Phát sinh từ đâu, Chặng giải quyết dự kiến) mọi chủ
đề sau khi nó xuất hiện:
- kiến trúc nội bộ: chia frontend/backend, microservice hay monolith, worker, hàng đợi;
- chọn công nghệ: ngôn ngữ, framework, CSDL, message queue, hạ tầng;
- hành vi chi tiết: xử lý đồng thời, retry/timeout với đối tác, chống trùng lệnh, hoàn tiền một phần, máy trạng thái;
- thực thể Nhóm 2 hoặc Nhóm 3, cột, khóa, chỉ mục.

Chặng giải quyết dự kiến ghi theo tên bước trong bảng bước của `SKILL.md` (ví dụ `Bước 2 — Phân
rã vùng nghiệp vụ`, `Bước 4 — Thiết kế chi tiết`). Đây chỉ là dự kiến, bước sau có thể đổi.

## 8. Rào chắn cứng

Trong Bước 1, **không được**:
- **mở hộp đen:** chia Frontend/Backend, microservice, worker; chọn ngôn ngữ, framework, CSDL,
  message queue, hạ tầng triển khai;
- **viết hoặc sửa mã nguồn ứng dụng:** chỉ ghi vào thư mục tài liệu thiết kế;
- **làm phình `erDiagram` Chặng 1:** thêm Nhóm 2, Nhóm 3, hay schema cột vật lý SQL/ORM;
- **tự vượt cổng duyệt:** kể cả khi Bước 2 chưa có đặc tả, hết Bước 1 vẫn dừng chờ người dùng
  duyệt rõ ràng.

Người dùng tự kéo sang các chủ đề trên thì ghi Câu hỏi treo, nói ngắn rằng sẽ bàn ở bước nào, rồi
quay lại Bước 1.

## 9. Checklist 8 tiêu chí & script kiểm

Trước khi xin duyệt, chạy script (đường dẫn `scripts/` tính từ thư mục của skill):

```
python scripts/check_step1.py docs/design
```

Script in `PASS` / `FAIL` / `WARN` cho phần đo được của từng tiêu chí, kèm file:dòng, và trả mã
thoát 1 nếu còn `FAIL`. Sửa hết `FAIL`. Với `WARN`, xét từng cái: sửa, hoặc giữ nếu có lý do đúng.
Phần ghi *Claude tự xét* thì tự đọc tài liệu mà đánh giá. Không chạy được Python thì kiểm cả 8
tiêu chí bằng cách đọc.

| # | Tiêu chí | Script kiểm | Claude tự xét |
| :--- | :--- | :--- | :--- |
| 1 | `C4Context` có đúng 1 hệ thống trung tâm trong `System_Boundary`, không có Container/Component | Đếm phần tử, vị trí trong ranh giới, từ khóa công nghệ (WARN) | Mô tả hệ thống có đang lộ kiến trúc bên trong không |
| 2 | Mọi `Person` là vai trò nghiệp vụ; mọi `Rel` có nhãn động từ + thông tin | Nhãn rỗng, nhãn chung chung, chi tiết giao thức | `Person` là vai trò nghiệp vụ; nhãn bắt đầu bằng động từ cụ thể |
| 3 | `erDiagram` đúng cú pháp, chỉ thực thể hạt nhân, có bội số và nhãn động từ | Cú pháp quan hệ, nhãn, kiểu đặt tên, số thực thể (WARN) | Thực thể có đúng là Nhóm 1 cơ bản |
| 4 | Không rò rỉ thực thể kỹ thuật, khóa vật lý, kiểu cột DBMS | Tên thực thể Nhóm 3 (FAIL) / Nhóm 2 (WARN), `PK/FK/UK`, kiểu ngoài danh sách khái niệm, cột kỹ thuật, quá 3 thuộc tính | — |
| 5 | `Entity ⊂ Từ điển`: 100% thực thể có trong Từ điển, tên khớp từng ký tự | Đối chiếu đủ | Dòng thực thể trong Từ điển có Phân loại `Entity` |
| 6 | Mọi `Person` và `System_Ext` khớp Từ điển | Nhãn hiển thị = cột *Tên hiển thị* | — |
| 7 | Mỗi dòng Từ điển có định nghĩa 1–2 câu và phần phân biệt | Cột rỗng (FAIL), quá 2 câu, số dòng ngoài 5–15, Phân loại lạ (WARN) | Định nghĩa gắn ngữ cảnh hệ thống, phân biệt có nghĩa |
| 8 | Câu hỏi vượt phạm vi đã ghi đủ vào Câu hỏi treo | Bảng đúng cột, mã `OQ-xx` không trùng, không ô rỗng | Rà lại cuộc trao đổi: còn vấn đề nào chưa ghi |

Script còn báo các `[Giả định]` còn sót và chỗ trống `{{...}}` của file mẫu chưa điền.

## 10. Ví dụ đầy đủ

`assets/examples/banking/` là một bộ tài liệu Bước 1 hoàn chỉnh (hệ thống Thanh toán & Sổ cái),
qua hết script kiểm. Dùng nó để xem mức chi tiết mong muốn. Không chép nội dung nghiệp vụ của ví
dụ sang dự án khác.
