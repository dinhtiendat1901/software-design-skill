# Luật nền — áp dụng cho mọi bước

## Mục lục
1. Triết lý
2. Thư mục tài liệu & file trạng thái
3. Giao thức làm việc Người ↔ Claude
4. Cổng duyệt cuối bước
5. Cơ chế A — Từ điển phân tầng có kế thừa
6. Cơ chế B — erDiagram duy nhất, tiến hóa qua 3 chặng
7. Quy ước Mermaid chung

---

## 1. Triết lý

- **Sơ đồ + bảng thay cho văn xuôi.** Mọi mô tả hệ thống được chuyển tối đa thành khối Mermaid
  và bảng ngắn. Không viết đoạn văn giải thích dài trong tài liệu.
- **Tài liệu là mặt phẳng làm việc chung.** Người dùng nhìn tài liệu để nắm toàn cảnh và chỉ chỗ
  sai. Tin nhắn chat chỉ nói *vừa sửa gì* và *hỏi gì tiếp*.
- **Từ tổng quan xuống chi tiết, theo C4.** Bước sau mới mở lớp chi tiết tiếp theo. Không vẽ
  những gì Claude tự đọc được từ code (sơ đồ lớp, sơ đồ hàm).
- **Cuốn chiếu.** Mỗi bước chốt xong mới sang bước sau.

## 2. Thư mục tài liệu & file trạng thái

Mặc định toàn bộ tài liệu thiết kế nằm trong `docs/design/` của dự án đang làm. Nếu dự án đã có
quy ước thư mục tài liệu khác (ví dụ `doc/`, `documentation/`), đặt `design/` bên trong thư mục đó
và dùng nhất quán. Mỗi bước thêm file của mình; file của Bước 1:

```
docs/design/
  README.md            ← file trạng thái: các bước, trạng thái, nhật ký cổng duyệt
  01-context.md        ← Bước 1: sơ đồ C4Context, phạm vi, erDiagram Chặng 1
  glossary.md          ← Từ điển (Tầng 1 Cốt lõi; tầng sau do các bước sau thêm)
  open-questions.md    ← Câu hỏi treo, dùng chung cho mọi bước
```

**File trạng thái** `README.md` có dòng đánh dấu `<!-- software-design:state -->` ở đầu và bảng:

| Bước | Nội dung | Trạng thái | Tài liệu |
| :--- | :--- | :--- | :--- |

Giá trị hợp lệ của cột **Trạng thái**: `Chưa bắt đầu` → `Đang làm` → `Chờ duyệt` → `Đã duyệt (YYYY-MM-DD)`.

Cách xác định bước hiện tại khi bắt đầu một phiên:
- Có bước đang `Đang làm` hoặc `Chờ duyệt` → tiếp tục bước đó. Với `Chờ duyệt`: trình lại kết quả
  và hỏi duyệt (mục 4), không làm việc mới.
- Mọi bước đã làm đều `Đã duyệt` → bước kế tiếp là bước đầu tiên còn `Chưa bắt đầu`.
- Người dùng muốn **mở lại** một bước đã duyệt: chỉ làm khi họ yêu cầu rõ. Đặt bước đó về
  `Đang làm`, ghi một dòng vào nhật ký cổng duyệt, và bước đó phải qua cổng duyệt lại.

**Nhật ký cổng duyệt** (bảng cuối `README.md`) ghi một dòng cho mỗi sự kiện: `Xin duyệt`,
`Cần sửa` (kèm điều người dùng muốn sửa), `Duyệt` (kèm tiêu chí chưa đạt nếu có), `Mở lại`.

Mẫu file: `assets/templates/step-1/README.md`. Cập nhật trạng thái ngay khi nó đổi (bắt đầu bước,
xin duyệt, được duyệt), không đợi cuối phiên.

## 3. Giao thức làm việc Người ↔ Claude

Áp dụng trong mọi bước. Mỗi bước có thể thêm quy tắc riêng.

### 3.0. Mở đầu
Ở tin nhắn đầu tiên của một bước, nói trong 2 câu: bước này làm gì, tài liệu sẽ nằm ở đâu, và hết
bước sẽ dừng ở cổng duyệt. Sau đó vào việc ngay.

### 3.1. Neo trực quan sớm
Ngay khi đủ dữ kiện tối thiểu của bước (mỗi file bước ghi rõ ngưỡng), tạo ngay tài liệu nháp có sơ
đồ để người dùng mở xem và chỉ chỗ sai. Hỏi chay nhiều lượt rồi mới xuất file là cách làm sai.
Chỗ nào phải đoán để dựng nháp thì gắn nhãn `[Giả định]` ngay trong tài liệu.

### 3.2. Hỏi theo cụm nhỏ
- Mỗi lượt **tối đa 2–3 câu hỏi**. Không bao giờ đổ 8–10 câu một lượt.
- Chọn những điểm mờ ảnh hưởng lớn nhất tới đầu ra của bước hiện tại (mỗi file bước ghi thứ tự ưu tiên).
- Mỗi câu hỏi kèm 2–4 phương án gợi ý phổ biến.
  - **Câu hỏi lựa chọn thiết kế** (hai cách đều hợp lệ): phương án khuyến nghị đặt đầu, ghi rõ là khuyến nghị.
  - **Câu hỏi thu thập sự thật** (hệ thống làm gì, ai dùng, nối với hệ thống nào): không gắn
    khuyến nghị, vì Claude không biết sự thật hơn người dùng.
  - **Câu hỏi dạng danh sách** (những vai trò nào, hệ thống ngoài nào): cho chọn nhiều.
  - **Câu hỏi phạm vi:** hỏi từng mục *Trong / Ngoài / Chưa biết*, hoặc nói rõ mục không chọn
    nghĩa là gì. Không để "không chọn" mang hai nghĩa.
  - **Câu hỏi xác nhận gộp:** khi có nhiều `[Giả định]` nhỏ, được gộp thành một câu liệt kê chúng,
    với phương án `Đúng hết` / `Có chỗ sai`. Chọn `Có chỗ sai` thì hỏi tiếp chỗ nào.
- Có công cụ hỏi lựa chọn (ví dụ `AskUserQuestion`) thì dùng nó: mỗi câu hỏi một mục, mỗi phương
  án có mô tả một dòng, bật chọn nhiều khi cần. Không có thì viết câu hỏi đánh số với phương án a/b/c.
- Câu hỏi phải tự đứng được: nêu rõ nó nói về phần tử nào trong tài liệu.

### 3.3. Cập nhật tài liệu ngay trong lượt (live patching)
Người dùng chốt điểm nào thì sửa tài liệu ngay trong lượt đó, rồi mới hỏi tiếp. Tin nhắn trả lời giữ thật gọn:

```
Đã cập nhật
- 01-context.md: thêm Person "Nhân viên Đối soát" và Rel tới hệ thống.
- glossary.md: thêm RECONCILIATION_OFFICER.
- open-questions.md: thêm OQ-03 (retry khi đối tác timeout → Bước 4).
```

Sau đó là 2–3 câu hỏi tiếp theo. Không chép lại sơ đồ vào chat.

### 3.4. Kỷ luật phạm vi — Câu hỏi treo
Khi người dùng hoặc Claude nêu một vấn đề quan trọng nhưng thuộc bước sau, ghi ngay một dòng vào
`open-questions.md`, báo ngắn "đã ghi OQ-xx", rồi kéo cuộc trao đổi về bước hiện tại. Không bàn sâu,
không bỏ quên. Mã `OQ-01`, `OQ-02`… tăng dần, không dùng lại mã cũ.

### 3.5. Không suy diễn ngầm
- Mỗi điều ghi vào tài liệu phải đến từ người dùng, từ tài liệu họ chỉ ra, hoặc mang nhãn `[Giả định]`.
- Mỗi `[Giả định]` phải được đưa vào câu hỏi trong các lượt sau. Người dùng xác nhận thì bỏ nhãn,
  bác bỏ thì sửa.
- **Người dùng giao quyền** ("chưa biết, bạn đề xuất đi", "tùy bạn"): coi là đã chốt theo đề xuất
  của Claude (người dùng chốt ngày 2026-12-18). Chọn phương án hợp lý nhất, nói lý do trong một
  câu, ghi vào tài liệu với nhãn `(Claude đề xuất)` thay cho `[Giả định]`, không hỏi lại. Mọi điểm
  `(Claude đề xuất)` được liệt kê lại ở cổng duyệt để người dùng xem một lần.
- Tên và nhãn Claude ghép từ dữ kiện đã được xác nhận thì không cần nhãn. Riêng **tên hệ thống
  trung tâm** phải được người dùng xác nhận một lần trước cổng duyệt (có thể nằm trong câu xác nhận gộp).
- Không dùng hai tên cho một khái niệm. Tên chuẩn là tên trong Từ điển (mục 5).

### 3.6. Đặt nhãn `[Giả định]` và `(Claude đề xuất)` ở đâu
Nhãn phải nhìn thấy được khi render, nhưng không được làm hỏng việc khớp tên:

| Được đặt | Không đặt |
| :--- | :--- |
| Mô tả (tham số thứ 3) của `Person`, `System`, `System_Ext` | Nhãn hiển thị (tham số thứ 2) của `Person`, `System_Ext` |
| Đầu nhãn `Rel` và đầu nhãn quan hệ `erDiagram` | Tên thực thể, tên thuộc tính |
| Ô Định nghĩa của Từ điển, ô của bảng Phạm vi, ô của Câu hỏi treo | Cột Thuật ngữ chuẩn, cột Tên hiển thị |

Không dùng comment `%%` để đánh dấu: comment không hiện khi render.

## 4. Cổng duyệt cuối bước

Áp dụng cho **mọi** bước (người dùng chốt ngày 2026-12-18).

1. **Tự kiểm.** Chạy script kiểm và script render của bước (nếu có), rồi tự rà các tiêu chí cần
   đánh giá nghĩa trong checklist của bước. Sửa hết lỗi tìm được. Còn `[Giả định]` thì hỏi cho xong
   trước (một câu xác nhận gộp thường là đủ).
2. **Đặt trạng thái** bước là `Chờ duyệt` trong `README.md`, ghi dòng nhật ký `Xin duyệt`, rồi chạy
   lại script kiểm với `--gate`.
3. **Trình kết quả** trong một tin nhắn gọn:
   - danh sách file đầu ra, mỗi file một dòng nói nó chứa gì (số phần tử, số thuật ngữ…);
   - kết quả từng tiêu chí của checklist: đạt / chưa đạt, kèm lý do nếu chưa đạt;
   - các điểm `(Claude đề xuất)`: mỗi điểm một dòng, kèm lý do ngắn;
   - các Câu hỏi treo phát sinh trong bước và bước dự kiến giải quyết;
   - các `[Giả định]` còn lại, nếu người dùng chọn để lại.
4. **Hỏi duyệt** bằng câu hỏi lựa chọn: `Duyệt Bước N` / `Cần sửa`. Người dùng chọn `Cần sửa` thì
   ghi nhật ký, đặt lại `Đang làm`, sửa, rồi quay lại bước 1 của cổng.
5. **Chỉ coi là đã duyệt** khi người dùng trả lời rõ ràng là duyệt bước này. Câu như "ok", "tiếp
   đi" nói về việc khác thì không tính. Người dùng duyệt dù còn tiêu chí chưa đạt thì vẫn tính,
   nhưng ghi các tiêu chí đó vào cột Ghi chú của nhật ký.
6. **Sau khi duyệt:** đổi trạng thái thành `Đã duyệt (YYYY-MM-DD)`, ghi dòng nhật ký `Duyệt`, rồi
   dừng. Không tự bắt đầu bước sau trong cùng lượt.
   - Bước sau **đã có** trong skill: gợi ý người dùng mở phiên chat mới để bắt đầu nó (Phase Reset:
     ngữ cảnh sạch; phiên mới đọc `README.md` là biết làm tiếp từ đâu). Người dùng muốn làm tiếp
     ngay trong phiên này thì được.
   - Bước sau **chưa có** đặc tả: báo bước đó chưa có trong skill. Khi skill có bước đó thì mở
     phiên mới để bắt đầu.

## 5. Cơ chế A — Từ điển phân tầng có kế thừa

**Ba tầng**, tầng dưới mặc định kế thừa tầng trên và **không định nghĩa lại** khái niệm đã có:

| Tầng | Tên | Lập ở | Nằm ở đâu | Chứa gì |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Từ điển Cốt lõi | Bước 1 | `glossary.md`, mục Tầng 1 | Khái niệm gốc toàn cục: tác nhân, hệ thống ngoài, thực thể hạt nhân, quy tắc/đại lượng toàn cục |
| 2 | Từ điển Vùng nghiệp vụ | Bước sau | đi kèm tài liệu của từng vùng | Thực thể, trạng thái, ngữ nghĩa riêng của vùng |
| 3 | Từ điển Cục bộ | Bước sau | ngay dưới từng sơ đồ chức năng (vd. `sequenceDiagram`) | Lệnh, sự kiện, công thức (vd. `AvailableStock = PhysicalStock - SoftReservation`), tham số (vd. `HoldTTL`) mới xuất hiện trong sơ đồ đó |

Vị trí và khuôn bảng cụ thể của Tầng 2 và Tầng 3 do đặc tả của bước tương ứng quy định.

**Tham số nghiệp vụ thuộc tầng nào:** giá trị người dùng nêu như một quy tắc kinh doanh (giữ chỗ
15 phút, phụ thu ngày lễ 20%, hủy trước 24h hoàn 90%) thuộc **Tầng 1**, khi nó áp dụng toàn hệ
thống. Tên tham số kỹ thuật chỉ xuất hiện trong một sơ đồ hành vi (ví dụ `HoldTTL`) thuộc
**Tầng 3**, và trỏ về dòng Tầng 1 chứa giá trị nghiệp vụ của nó.

**Luật bất biến `Entity ⊂ Từ điển`:**
- Mọi thực thể trên **mọi** `erDiagram` phải có một dòng định nghĩa ở tầng tương ứng, và tên phải
  khớp từng ký tự với cột *Thuật ngữ chuẩn*.
- Từ điển còn chứa các khái niệm không thành thực thể: vai trò, chính sách, hạn mức, công thức,
  lệnh, sự kiện.

**Khi khái niệm thay đổi ở bước sau** (đổi tên, tách nhỏ, gộp, hạ cấp thành công thức): không xóa
dòng từ điển cũ một cách im lặng. Ghi ngay trong dòng đó là nó đã được thay bằng gì và ở đâu, để
không ai đọc tài liệu cũ rồi làm ra thiết kế hay code mâu thuẫn với tài liệu mới.

## 6. Cơ chế B — erDiagram duy nhất, tiến hóa qua 3 chặng

**Chỉ dùng `erDiagram`** cho mô hình thực thể ở mọi bước. Không dùng `classDiagram` hay loại khác.

**Phạm vi "Entity"** là các đối tượng mang dữ liệu và trạng thái của toàn hệ thống, gồm 3 nhóm:

| Nhóm | Tên | Ví dụ |
| :--- | :--- | :--- |
| 1 | Thực thể kinh doanh cốt lõi | Khách hàng, Đơn hàng, Tài khoản, Hóa đơn |
| 2 | Thực thể trung gian & trạng thái nghiệp vụ | `SOFT_RESERVATION`, `BALANCE_HOLD`, `STATUS_HISTORY`, yêu cầu hoàn tiền |
| 3 | Thực thể kỹ thuật & vận hành | `IDEMPOTENCY_RECORD`, `OUTBOX_EVENT`, `RECONCILIATION_BATCH`, nhật ký gọi webhook |

**Không bao giờ** đưa vào `erDiagram`: `Server`, `Module`, `Controller`, `Service`, `Repository`,
`Middleware`, `Worker` hay thành phần hạ tầng/mã nguồn khác.

**Ba chặng:**

| Chặng | Ở đâu | Nội dung |
| :--- | :--- | :--- |
| 1 | Bước 1 | Thực thể hạt nhân: chỉ Nhóm 1 cơ bản, mức khái niệm |
| 2 | Sau khi phân rã vùng nghiệp vụ | Tái cấu trúc Chặng 1, thêm Nhóm 2, chia thực thể về từng vùng |
| 3 | Khi thiết kế chi tiết luồng kỹ thuật | Thêm Nhóm 3, đủ cột và khóa |

Quy chuẩn chi tiết của Chặng 2 và 3 do đặc tả các bước sau quy định.

**Quyền tái cấu trúc:** sơ đồ của chặng trước là bản nháp, không phải khuôn cứng. Chặng sau được
quyền xóa, tách, gộp, đổi tên hay hạ cấp thực thể của chặng trước. Ví dụ: `BALANCE` ở Chặng 1 có
thể thành bút toán `LEDGER_ENTRY` cộng `BALANCE_HOLD` ở Chặng 2, còn *Số dư khả dụng* về Từ điển
dưới dạng công thức. Mỗi lần như vậy phải cập nhật Từ điển theo mục 5.

## 7. Quy ước Mermaid chung

- Mỗi sơ đồ một khối ` ```mermaid `. Dòng đầu là loại sơ đồ (`C4Context`, `erDiagram`…).
- Chuỗi hiển thị đặt trong `"..."`. Bên trong chuỗi không dùng dấu `"`. Cần trích dẫn thì dùng `'...'` hoặc `«...»`.
- **Tên chuẩn** (tên thực thể `erDiagram`, cột Thuật ngữ chuẩn của Từ điển) viết bằng **tiếng
  Anh, chỉ ký tự ASCII**, không dấu cách, thống nhất một kiểu cho cả dự án: `UPPER_SNAKE_CASE`
  (mặc định) hoặc `PascalCase`. Người dùng chốt ngày 2026-12-18, vì các bước sau ánh xạ tên này
  sang code. Tên tiếng Việt đặt ở cột Tên hiển thị.
- Không dùng thẻ HTML (`<br>`) trong nhãn. Nhãn dài thì rút gọn câu.
- Sau khi sửa sơ đồ, đọc lại khối mã một lượt: thiếu ngoặc, thiếu dấu `"` hay alias chưa khai báo
  đều làm cả sơ đồ không render.
