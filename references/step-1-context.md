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
9. Checklist 8 tiêu chí, script kiểm & script render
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

**a. Thu đầu vào.** Mở đầu theo `foundations.md` mục 3.0. Đọc mô tả của người dùng và các tài
liệu yêu cầu họ chỉ ra. Không phân tích mã nguồn ứng dụng ở bước này: hệ thống là hộp đen.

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

**e. Chốt hạng quy mô ở cổng** (`foundations.md` mục 8.3). Chạy `scripts/check_step1.py` hay
`scripts/check_all.py`: dòng "Hồ sơ quy mô" in số đo (tác nhân, hệ thống ngoài, thực thể hạt nhân) và hạng
đề xuất. Theo thứ tự:
1. **Ghi trước mục "Hồ sơ quy mô"** vào `README.md` theo đề xuất: hạng theo số đo; công tắc theo những gì
   người dùng đã kể (chưa rõ thì `Có`, phía an toàn). Ô Ghi chú của hai dòng ghi `Đề xuất — chờ chốt ở cổng
   Bước 1`. Script kiểm Bước 1 đòi mục này khi `--gate`.
2. Đặt `Chờ duyệt`, chạy `--gate`, trình duyệt như mọi cổng. Cùng lượt hỏi thêm hai câu lựa chọn: hạng
   (Gọn / Chuẩn / Mở rộng, hạng đã ghi đặt đầu là khuyến nghị, kèm một vế giải thích khung của hạng đó) và
   công tắc "Giao dịch nhạy cảm" (câu thu thập sự thật: hệ thống có ghi đồng thời lên tiền, số dư, chỗ, tồn
   kho không). Nói rõ trong tin là hai giá trị đã ghi tạm theo đề xuất.
3. Sau câu trả lời: ghi giá trị người dùng chọn, đổi Ghi chú thành lý do (số đo quyết định hạng; bộ luật
   bật hay tắt). Chọn khác đề xuất thì chạy lại script trước khi ghi `Đã duyệt`. Script báo WARN nếu Bước
   1 đã duyệt mà còn chữ "chờ chốt".

## 4. Quy chuẩn: Sơ đồ bối cảnh (`C4Context`) + Phạm vi

Thường chỉ **một** sơ đồ `C4Context` cho cả hệ thống. Chỉ tách nhiều sơ đồ khi hệ sinh thái gồm
nhiều hệ thống độc lập quá lớn, và phải hỏi người dùng trước. Theo bố cục chuẩn dưới đây, một sơ đồ
xếp sạch được **tối đa 4 tác nhân và 3 hệ thống ngoài**. Hàng có 4 hệ thống ngoài thì luôn có mũi tên
tới hệ thống xa nhất đi xuyên qua hộp hệ thống ngoài đầu hàng, dời nhãn hay đổi thứ tự cũng không hết.
Vì vậy **quá 4 tác nhân hay quá 3 hệ thống ngoài** thì hỏi ngay câu tách, không thử bố cục trước:
khuyến nghị tách theo nhóm luồng, ví dụ 1A mua bán, 1B tiền và thông báo; mỗi nhóm tối đa 4 tác nhân
và 3 hệ thống ngoài. Vế kia là một sơ đồ chấp nhận vài chỗ chồng. Mỗi tác nhân, hệ thống ngoài có trên
ít nhất một sơ đồ; hệ thống trung tâm vẽ y hệt ở mọi sơ đồ. Bước 3 chia sơ đồ khối theo đúng các nhóm
này.

| Phần tử | Cú pháp | Quy tắc | Lỗi cần chặn |
| :--- | :--- | :--- | :--- |
| Tác nhân con người | `Person(alias, "Tên vai trò", "Mô tả ngắn")` | Chia theo **vai trò nghiệp vụ**. Một người ngoài đời có hai vai trò với mục tiêu khác hẳn nhau (vừa mua vừa bán) → hai `Person`. Mô tả tối đa 1 câu về mục đích dùng hệ thống. | Chia theo chức danh hành chính không khác nhau về nghiệp vụ (`Chuyên viên kho bậc 1` / `bậc 2` cùng luồng thao tác). |
| Ranh giới & hệ thống trung tâm | `System_Boundary(b0, "Ranh giới hệ thống (In-scope)") { System(sys, "Tên hệ thống", "Mô tả") }` | Đúng **một** `System` hộp đen, nằm trong `System_Boundary`. Mô tả 1 câu về trách nhiệm cốt lõi. | Mở hộp đen sớm: `Web App`, `Mobile App`, `Backend API`, `PostgreSQL`, `Redis`, mọi `Container*` / `Component*` (việc của Bước 3). |
| Hệ thống ngoài | `System_Ext(alias, "Tên hệ thống ngoài", "Mô tả ngắn")` | Dịch vụ bên thứ ba (cổng thanh toán, vận chuyển, SMS/Email) hoặc phần mềm có sẵn (ERP, core banking cũ) trao đổi dữ liệu trực tiếp với hộp đen. | Vẽ hạ tầng chung không mang ngữ nghĩa tích hợp: Internet, DNS, "Cloud AWS". |
| Quan hệ | `Rel(from, to, "Động từ + thông tin trao đổi")` | Mọi mũi tên có nhãn bắt đầu bằng **động từ cụ thể + đối tượng thông tin** ("Đặt đơn hàng và tra cứu trạng thái vận đơn"). Chiều mũi tên là bên chủ động khởi phát. | Nhãn vô nghĩa: "Sử dụng", "Kết nối", "Tương tác", "API", "Dữ liệu". Chi tiết giao thức sớm: "POST /api/v2/checkout JSON", hay tham số công nghệ thứ 4 của `Rel`. |

**Bảng Phạm vi** ngay dưới sơ đồ trả lời câu hỏi 1: liệt kê ngắn từng trách nhiệm *Trong phạm vi*
và *Ngoài phạm vi*. Sơ đồ chỉ cho thấy cái gì nằm trong ranh giới. Bảng này giữ lại những gì đã
chủ động loại ra, để khỏi bàn lại.
- Mỗi cột có ít nhất một dòng trước cổng duyệt. Lúc dựng nháp, chưa biết việc gì nằm ngoài phạm vi
  thì để trống cột đó và hỏi; không bịa ra cho đủ (script kiểm sẽ FAIL tới khi hỏi xong). Người
  dùng xác nhận không có việc gì ngoài phạm vi thì ghi `(Không có mục nào — người dùng xác nhận)`.
- Mỗi mục *Ngoài phạm vi* viết dạng `<trách nhiệm> — <ai / hệ thống nào làm thay>`. Bên làm thay
  không ảnh hưởng thiết kế và người dùng không biết thì ghi `— chưa xác định`; việc đó đơn giản là không ai
  làm thì ghi `— không ai làm (<lý do ngắn>)`.
- Hai cột không cần cùng số dòng. Ô trống để trống.
- Lời mở đầu của người dùng thường chỉ kể những việc nổi bật. Câu hỏi phạm vi đầu tiên nên nêu 3–5
  việc mà hệ thống cùng loại thường có nhưng người dùng chưa nhắc, để họ xếp vào trong hay ngoài phạm
  vi. Ví dụ với sàn thương mại điện tử: đánh giá sản phẩm, chat người mua – người bán, chuyển dữ liệu
  cũ, hóa đơn điện tử. Việc bị quên mà lộ ra ở Bước 1 thì chỉ thêm một dòng; lộ ra sau khi thiết kế
  đã khép thì phải mở lại nhiều bước.

Cú pháp và bố cục đã kiểm render (Mermaid 11.17):
```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Context
    title Sơ đồ bối cảnh — Hệ thống X
    Person(actor1, "Vai trò A", "Mục đích dùng hệ thống")
    Person(actor2, "Vai trò B", "Mục đích dùng hệ thống")
    System_Boundary(b0, "Ranh giới hệ thống (In-scope)") {
        System(sys, "Hệ thống X", "Trách nhiệm cốt lõi trong một câu")
    }
    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(ext1, "Hệ thống ngoài 1", "Vai trò của nó với hệ thống X")
        System_Ext(ext2, "Hệ thống ngoài 2", "Vai trò của nó với hệ thống X")
    }
    Rel(actor1, sys, "Động từ + thông tin trao đổi")
    Rel(actor2, sys, "Động từ + thông tin trao đổi")
    Rel(sys, ext1, "Động từ + thông tin trao đổi")
    Rel(sys, ext2, "Động từ + thông tin trao đổi")
    UpdateRelStyle(actor1, sys, $offsetY="-15")
    UpdateRelStyle(actor2, sys, $offsetY="-45")
    UpdateRelStyle(sys, ext1, $offsetY="-40")
    UpdateRelStyle(sys, ext2, $offsetY="0")
    UpdateLayoutConfig($c4ShapeInRow="4", $c4BoundaryInRow="1")
```

**Bố cục chuẩn.** Mermaid tự xếp `C4Context` theo thứ tự khai báo, không cho kéo thả. Bố cục dưới
đây đã thử trên mọi tổ hợp 1–4 tác nhân với 1–3 hệ thống ngoài, và trên ba sơ đồ thật (2 tác nhân +
2 hệ thống ngoài; 4 + 3; 4 + 3 có nhãn dài): tất cả ra 0 chỗ chồng ở bề ngang màn 1280 và 3840 px.
Nhãn dài hơn vẫn có thể cần chỉnh thêm, nên luôn kiểm bằng script render:
0. **Dòng đầu khối** là `%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%`, rồi mới tới
   `C4Context`. Thiếu dòng này thì màn rộng 1280 px chỉ chứa 3 khối một hàng và hình đổi theo màn
   (`foundations.md` mục 7).
1. **Thứ tự khai báo:** mọi `Person` → `System_Boundary` chứa hệ thống trung tâm → một
   `Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi")` gom mọi `System_Ext` → các `Rel` →
   các `UpdateRelStyle` → `UpdateLayoutConfig`. Khung "Hệ thống bên ngoài" chỉ để gom cho gọn,
   không phải một hệ thống. Không đặt `System_Ext` hay `Person` vào trong `System_Boundary`.
   Không có hệ thống ngoài nào thì bỏ cả khối `Boundary(bx…)`.
2. **Ba tầng dọc:** luôn `UpdateLayoutConfig($c4ShapeInRow="4", $c4BoundaryInRow="1")`, kể cả khi
   sơ đồ ít hộp. Kết quả: tác nhân hàng trên, hệ thống ở giữa, hệ thống ngoài hàng dưới. Hàng 3 ô thì
   đã hỏng từ 3 hệ thống ngoài (mũi tên xuyên hộp, nhãn đè tiêu đề khung) hay 4 tác nhân.
3. **Nhãn so le:** mọi mũi tên đổ vào cùng một hệ thống nên nhãn dồn vào giữa, chồng lên nhau và
   đè lên tiêu đề khung "Ranh giới hệ thống". Dời theo thứ tự khai báo:
   - `Rel` từ `Person` thứ 1, 2, 3, 4 dùng `$offsetY` lần lượt `"-15"`, `"-45"`, `"-60"`, `"0"`;
     từ người thứ 5 lặp lại từ đầu;
   - `Rel` tới `System_Ext` thứ 1, 3, … dùng `$offsetY="-40"`; thứ 2, 4, … dùng `$offsetY="0"`.
4. **Kiểm bằng script render** (mục 9). Còn báo chồng thì chỉnh thêm `$offsetX` / `$offsetY` của
   đúng nhãn đó rồi tải lại trang. `$offset` tính theo đơn vị SVG; sơ đồ bị co theo bề rộng trang
   nên dời 10 có thể chỉ thấy vài điểm ảnh, vì vậy hãy chỉnh từng bước 20–30. Nhãn dài dễ chạm
   hơn: rút gọn nhãn cũng là một cách sửa. Không render được thì hỏi người dùng có thấy nhãn chồng không.
5. **Nhãn bị cắt ở mép:** Mermaid không tính nhãn mũi tên vào bề ngang sơ đồ. Sơ đồ hẹp (một tác nhân,
   không hệ thống ngoài) chỉ rộng khoảng 450 px, nhãn bắt đầu từ mũi tên rồi chạy sang phải, nên quá
   khoảng 40 ký tự là phần đuôi bị cắt mất. Script render báo `tràn ra ngoài sơ đồ, bị cắt mất`. Sửa
   bằng cách rút nhãn: gom các việc thành vài động từ ngắn, ví dụ "Ghi sách mới, ghi mượn, ghi trả, tra
   sách"; liệt kê đủ việc là phần của bảng Phạm vi. Không dời nhãn sang trái bằng `$offsetX`: chữ khi
   đó vắt ngang mũi tên mà script không báo.

**Bẫy cú pháp.** Trình phân tích `C4Context` của Mermaid rất dễ dãi: một dòng thiếu `)` hay thiếu
`"` không báo lỗi mà phần tử đó **biến mất im lặng** khỏi sơ đồ. Mỗi phần tử một dòng, đóng đủ
ngoặc và dấu nháy. Script kiểm báo dòng sai cú pháp; script render báo nhãn có trong mã nhưng
không có trên hình.

## 5. Quy chuẩn: Từ điển Cốt lõi

Bảng Markdown, không viết đoạn văn. Gồm các khái niệm gốc toàn cục:
1. mọi `Person` và `System_Ext` trên `C4Context` (bắt buộc);
2. mọi thực thể trên `erDiagram` Chặng 1, không sót cái nào (bắt buộc);
3. khái niệm, quy tắc hay đại lượng nghiệp vụ toàn cục không thành thực thể nhưng đã xuất hiện khi
   bàn phạm vi (ví dụ *Kỳ đối soát*, *Hạn mức ngày*, *Đơn vị tiền tệ gốc*). Phân loại là
   `Domain Concept`, **tối đa 8 dòng** (người dùng chốt ngày 2026-12-18). Chi tiết chỉ thuộc một
   vùng hay một luồng thì để các tầng sau.

Dòng bắt buộc (mục 1–2) không bị giới hạn số lượng: nhiều tác nhân và thực thể thì Từ điển dài
theo. Mức "5–15 dòng" của đặc tả gốc được thay bằng giới hạn trên cho `Domain Concept`.

**Một tên, một nghĩa.** Một tên hiển thị mà mang hai nghĩa (ví dụ "Hành khách" vừa là người đặt vé
online, vừa là người ngồi trên xe) thì tách thành hai thuật ngữ với hai tên hiển thị khác nhau,
ghi phân biệt ở cả hai dòng, rồi hỏi người dùng tên nào dùng cho nghĩa nào.

| Cột | Quy tắc |
| :--- | :--- |
| Thuật ngữ chuẩn | **Tiếng Anh, chỉ ASCII**, không dấu cách, `UPPER_SNAKE_CASE` (hoặc `PascalCase` thống nhất toàn dự án), cho mọi dòng. Với thực thể: trùng tên trên `erDiagram`. Viết trong backtick. |
| Tên hiển thị | Tên tiếng Việt. Với tác nhân và hệ thống ngoài: trùng từng ký tự nhãn trên `C4Context`. |
| Phân loại | Một hoặc nhiều giá trị, nối bằng ` / `: `Actor`, `External System`, `Entity (Seed)`, `Domain Concept`. Một khái niệm vừa là tác nhân vừa là thực thể (Khách hàng) → `Entity (Seed) / Actor`. |
| Định nghĩa nghiệp vụ | 1–2 câu, gắn với ngữ cảnh hệ thống này, không định nghĩa chung chung. |
| Phân biệt & từ cấm dùng lẫn | Bắt buộc có. Phân biệt với khái niệm gần nghĩa, nêu các tên **không** được dùng thay (`không gọi là User hay Member`). |

## 6. Quy chuẩn: `erDiagram` Chặng 1

Bản đồ khái niệm định hướng, trước khi phân rã vùng nghiệp vụ. Chỉ **Nhóm 1**: thực thể kinh
doanh cốt lõi, thường 5–10 thực thể.

1. **Tên thực thể:** tiếng Anh, chỉ ASCII, `UPPER_SNAKE_CASE` (hoặc `PascalCase` thống nhất toàn
   dự án), trùng cột *Thuật ngữ chuẩn* của Từ điển.
2. **Quan hệ:** mọi đường nối có ký hiệu bội số Mermaid (`||--||`, `||--o|`, `||--|{`, `||--o{`,
   `}o--o{`…) và nhãn động từ trong `"..."` phản ánh quan hệ nghiệp vụ. Nhiều-nhiều mà bảng trung
   gian chưa có ý nghĩa nghiệp vụ nổi bật thì giữ `}o--o{`. Việc tách bảng để Chặng 2.
   - **Bội số là một khẳng định.** `||` ("đúng một") hay `|{` ("ít nhất một") nói điều người dùng
     phải xác nhận. Ví dụ `DRIVER ||--o{ TRIP` khẳng định mỗi chuyến đúng một tài xế.
     - Suy thẳng từ điều người dùng đã nói ("một lịch hẹn chiếm một ghế") thì coi là đã xác nhận,
       không hỏi lại.
     - Chưa được xác nhận thì dùng dạng ít cam kết nhất (`}o--o{`, hoặc `o` ở đầu chưa chắc), đặt
       `[Giả định]` ở đầu nhãn quan hệ, rồi đưa vào câu xác nhận gộp.
     - Người dùng giao quyền thì chọn bội số hợp lý nhất và gắn `(Claude đề xuất)`. Như vậy là đã chốt.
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

Ghi vào `open-questions.md` (cột: Mã, Vấn đề, Phát sinh từ đâu, Chặng giải quyết dự kiến, Trạng
thái) mọi chủ đề sau khi nó xuất hiện. Dòng mới có Trạng thái `Mở`; bước sau giải quyết thì đổi
thành `Đã giải quyết — <ở đâu>`; người dùng chọn để phiên bản sau thì `Hoãn — <lý do>` (`foundations.md`
mục 2). Các chủ đề cần ghi:
- kiến trúc nội bộ: chia frontend/backend, microservice hay monolith, worker, hàng đợi;
- chọn công nghệ: ngôn ngữ, framework, CSDL, message queue, hạ tầng;
- hành vi chi tiết: xử lý đồng thời, retry/timeout với đối tác, chống trùng lệnh, hoàn tiền một phần, máy trạng thái;
- thực thể Nhóm 2 hoặc Nhóm 3, cột, khóa, chỉ mục.

Cột *Chặng giải quyết dự kiến* ghi **bước** theo bảng bước của `SKILL.md`, thêm chặng Entity nếu
vấn đề liên quan thực thể: `Bước 2 — Phân rã vùng nghiệp vụ (Chặng 2 Entity)`, `Bước 3 — Kiến trúc
tổng thể`, `Bước 4 — Thiết kế chi tiết (Chặng 3 Entity)`. Vấn đề có phần thuộc hai bước thì ghi cả
hai: `Bước 2 (quy tắc nghiệp vụ); Bước 4 (xử lý kỹ thuật)`. Đây chỉ là dự kiến, bước sau có thể đổi.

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

## 9. Checklist 8 tiêu chí, script kiểm & script render

Hai script nằm trong thư mục `scripts/` **của skill**. Chạy chúng **ở gốc dự án**, trỏ tới thư
mục tài liệu (thay `<skill>` bằng đường dẫn thư mục của skill):

```
python "<skill>/scripts/check_step1.py" docs/design            # trong lúc làm
python "<skill>/scripts/check_step1.py" docs/design --gate     # sau khi đặt "Chờ duyệt"
```

Script kiểm in `PASS` / `FAIL` / `WARN` / `INFO` cho phần đo được của từng tiêu chí, kèm file:dòng,
và trả mã thoát 1 nếu còn `FAIL`.
- Sửa hết `FAIL`.
- Với `WARN`, xét từng cái: sửa, hoặc giữ nếu có lý do đúng, rồi nói lý do ở cổng duyệt.
- `INFO` liệt kê các điểm `(Claude đề xuất)` để trình ở cổng duyệt.
- Phần *Claude tự xét* thì tự đọc tài liệu mà đánh giá.
- Không chạy được Python thì kiểm cả 8 tiêu chí bằng cách đọc.

**Script render** vẽ mọi khối Mermaid bằng Mermaid 11 và báo bốn loại lỗi: nhãn có trong mã nhưng
không có trên hình, nhãn mũi tên chồng lên nhau hoặc đè lên hộp hay chữ, mũi tên đi xuyên qua hộp,
chữ tràn ra ngoài khung sơ đồ nên bị cắt mất (mục 4, điểm 5).
Trang cần mạng để tải Mermaid, mà trình duyệt tích hợp chặn mạng với trang `file://`, nên phục vụ
trang qua HTTP:

```
python "<skill>/scripts/render_check.py" docs/design --serve 0   # chạy nền; 0 = tự chọn cổng trống
```

Đợi script in dòng `Mở http://127.0.0.1:<cổng>/index.html`, rồi mở **đúng địa chỉ trên dòng đó** bằng
công cụ trình duyệt nếu có. Không gõ cứng cổng: phiên khác có thể đang dùng một cổng cố định, và nếu
cổng bận thì script báo lỗi rồi thoát. Đọc `window.__renderResults` sau khi
`document.body.dataset.done === "1"`. Mỗi mục có `ok` (render được, không lỗi cú pháp), `clean` (ok và
không thiếu nhãn, không chồng — **lọc theo trường này**), `missing`, `overlaps`, `hidden` (render lúc
tab ẩn), và `small` (sơ đồ rộng tới mức đọc ở khung 1000 px chữ còn dưới nửa cỡ; `scale` cho tỉ lệ).
`clean` không nói gì về đọc được: sơ đồ `small` thì tách nhỏ, rút chú thích hay bớt cột trước cổng
duyệt, hoặc nêu ở cổng nếu không tách được. Chụp ảnh nếu cần xem tận mắt. Mỗi lần tải lại trang, script dựng lại trang từ tài liệu hiện
tại: sửa xong chỉ cần tải lại.

Mermaid xếp sơ đồ C4 theo bề ngang màn hình. Trang render tự cố định bề ngang đó, và vẽ mỗi sơ đồ C4
ở hai bề ngang 1280 và 3840 px. Sơ đồ phải sạch ở cả hai: chỗ chỉ hỏng ở một bề ngang có ghi
`[màn rộng …px]` ở đầu. Nhờ vậy kết quả không phụ thuộc khung trình duyệt to hay nhỏ, hiện hay ẩn.
Trang chỉ render khi tab đang hiện; render lúc tab ẩn thì bản tóm tắt cảnh báo và kết quả không đáng
tin. `clean` chỉ xét nhãn và hộp: mũi tên cắt ngang chữ của một nhãn khác thì không bị báo, nên trước
cổng duyệt chụp ảnh xem một lần. Kết quả vẫn lạ (ví dụ sơ đồ bỗng thành một cột dọc, báo chồng hàng
loạt) thì mở trang ở một tab
mới rồi đọc lại, và chụp ảnh để xem tận mắt. Xong việc thì dừng tiến trình mình đã chạy.

**Không có công cụ trình duyệt** (ví dụ Claude Code chạy không giao diện): chạy cùng lệnh, thay
`--serve 0` bằng `--headless`:

```
python "<skill>/scripts/render_check.py" docs/design --headless
```

Script dựng trang, tự mở Chromium không giao diện (Playwright), rồi in mỗi sơ đồ có vấn đề một dòng:
lỗi cú pháp, thiếu nhãn, chồng hay xuyên hộp, quá rộng. Mã thoát 0 là mọi sơ đồ sạch và đọc được; sửa
từng dòng được in như với `--serve`. Lần xem ảnh trước cổng duyệt thì thêm `--shots`: script chụp mỗi
sơ đồ ra một file PNG và in đường dẫn, mở file đó bằng công cụ đọc file để xem. Thêm `--only` để chỉ
chụp file đang xét, ví dụ `--headless --only 03-architecture.md --shots`. Không tự viết script chụp
riêng: Python của script render mới có Playwright. Script báo chưa có Playwright thì hỏi người dùng có cài không
(`pip install playwright` rồi `python -m playwright install chromium`). Không cài được thì bỏ qua bước
này, và ở cổng duyệt nói rõ sơ đồ chưa được kiểm hình, nhờ người dùng xem có nhãn chồng không.

| # | Tiêu chí | Script kiểm | Claude tự xét |
| :--- | :--- | :--- | :--- |
| 1 | `C4Context` có đúng 1 hệ thống trung tâm trong `System_Boundary`, không có Container/Component; có bảng Phạm vi | Đếm phần tử, vị trí trong ranh giới, dòng C4 sai cú pháp, từ khóa công nghệ (WARN); bảng Phạm vi có đủ hai cột, mục Ngoài phạm vi ghi bên làm thay (WARN) | Mô tả hệ thống không lộ kiến trúc bên trong; script render không báo chồng |
| 2 | Mọi `Person` là vai trò nghiệp vụ; mọi `Rel` có nhãn động từ + thông tin | Nhãn rỗng, nhãn chung chung, chi tiết giao thức, alias chưa khai báo | `Person` là vai trò nghiệp vụ; nhãn bắt đầu bằng động từ cụ thể |
| 3 | `erDiagram` đúng cú pháp, chỉ thực thể hạt nhân, có bội số và nhãn động từ | Cú pháp quan hệ, nhãn, tên ASCII thống nhất một kiểu, số thực thể (WARN) | Thực thể là Nhóm 1 cơ bản; mỗi đầu `||` / `|{` đã được xác nhận, suy thẳng từ lời người dùng, hoặc mang `(Claude đề xuất)` |
| 4 | Không rò rỉ thực thể kỹ thuật, khóa vật lý, kiểu cột DBMS | Tên thực thể Nhóm 3 (FAIL) / Nhóm 2 (WARN), `PK/FK/UK`, kiểu ngoài danh sách khái niệm, cột kỹ thuật, quá 3 thuộc tính | — |
| 5 | `Entity ⊂ Từ điển`: 100% thực thể có trong Từ điển, tên khớp từng ký tự | Đối chiếu đủ | Dòng thực thể trong Từ điển có Phân loại `Entity` |
| 6 | Mọi `Person` và `System_Ext` khớp Từ điển | Nhãn hiển thị = cột *Tên hiển thị* (bỏ qua nhãn `[Giả định]`) | — |
| 7 | Mỗi dòng Từ điển có định nghĩa 1–2 câu và phần phân biệt | Cột rỗng, Thuật ngữ chuẩn ngoài ASCII (FAIL); quá 2 câu, quá 8 dòng `Domain Concept`, Phân loại lạ (WARN) | Định nghĩa gắn ngữ cảnh hệ thống, phân biệt có nghĩa, Thuật ngữ chuẩn là tiếng Anh |
| 8 | Câu hỏi vượt phạm vi đã ghi đủ vào Câu hỏi treo | Bảng đúng cột, mã `OQ-xx` không trùng, không ô rỗng, Trạng thái hợp lệ | Rà lại cuộc trao đổi: còn vấn đề nào chưa ghi |

Script kiểm còn báo các `[Giả định]` còn sót, chỗ trống `{{...}}` của file mẫu chưa điền, và (với
`--gate`) trạng thái Bước 1 chưa là `Chờ duyệt`.

## 10. Ví dụ đầy đủ

`assets/examples/banking/` là một bộ tài liệu hoàn chỉnh (hệ thống Thanh toán & Sổ cái), qua hết
script kiểm. Phần của Bước 1 là `01-context.md`, `glossary.md`, `open-questions.md`; bộ này đã đi
tiếp qua Bước 2, nên `glossary.md` có ghi chú trỏ tới và `open-questions.md` có câu đã đóng. Dùng
nó để xem mức chi tiết mong muốn. Không chép nội dung nghiệp vụ của ví
dụ sang dự án khác.

`assets/examples/book-club/` là ví dụ **hạng Gọn** (sổ mượn sách câu lạc bộ: một tác nhân, một vùng, 2 bảng, SQLite, không có giao dịch nhạy cảm): bản đồ vùng `Không áp dụng`, 3.1 xác nhận một cấu hình, Bước 3 và 4 chung một cổng, các mục Bước 4 không cần thì ghi `Không áp dụng`.
