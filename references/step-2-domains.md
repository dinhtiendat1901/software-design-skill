# Bước 2 — Phân tích nghiệp vụ & hành vi (phân rã vùng nghiệp vụ)

## Mục lục
1. Mục tiêu và ranh giới tư duy
2. Đầu ra và nơi đặt
3. Trình tự chạy Bước 2
4. Mục 1 — Phân rã vùng nghiệp vụ
5. Vòng lặp 3 nhịp cho từng vùng
6. Quy chuẩn `erDiagram` Chặng 2 (Mục 5)
7. Quy chuẩn lưu đồ quy trình `flowchart` (Mục 3)
8. Quy chuẩn vòng đời `stateDiagram-v2` (Mục 4)
9. Quy chuẩn Từ điển Vùng, Bất biến, Bảng Quyết định (Mục 6)
10. Hội tụ: Delta Queue và điều kiện dừng
11. Câu hỏi treo ở Bước 2
12. Rào chắn cứng
13. Checklist 10 tiêu chí, script kiểm & script render
14. Ví dụ đầy đủ

---

## 1. Mục tiêu và ranh giới tư duy

Bước 1 nhìn hệ thống như một hộp đen. Bước 2 **mở hộp đen** nhưng vẫn nhìn bằng con mắt nghiệp vụ,
**độc lập với công nghệ**. Bước này làm rõ:
- vùng nào giữ quyền ghi dữ liệu nào (chủ quyền), và các vùng trao đổi thông tin gì với nhau;
- cấu trúc dữ liệu logic của từng vùng;
- quy trình rẽ nhánh kinh doanh, vòng đời trạng thái của thực thể, và các quy tắc bất biến.

Chưa chọn kiến trúc triển khai hay công nghệ (Monolith/Microservices, PostgreSQL/Redis/Kafka,
REST/gRPC), chưa có thực thể kỹ thuật Nhóm 3. **Không làm Use Case** (sơ đồ Use Case, văn bản đặc
tả Use Case/SRS dài): lưu đồ và vòng đời trạng thái đã chứa thông tin đó ở dạng có cấu trúc.

Một vùng nghiệp vụ (Bounded Context / Subdomain) chia theo chủ quyền dữ liệu và độ gắn kết của quy
tắc nghiệp vụ. Nó **không phải** một container kỹ thuật: sang Bước 3, nhiều vùng có thể nằm chung
một ứng dụng hoặc tách thành nhiều dịch vụ. Vì vậy Bước 2 không dùng `C4Container`.

## 2. Đầu ra và nơi đặt

Bước 2 có 2 tầng: **Tầng vĩ mô** cho cả hệ thống (Mục 1) và **Tầng chi tiết** cho từng vùng (Mục
5, 3, 4, 6). Mười thành phần đầu ra:

| # | Thành phần | Mục | Nơi đặt | Bắt buộc? |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Sơ đồ 1A — Ranh giới vùng & chủ quyền thực thể (`flowchart`) | 1 | `02-domains.md` | Bắt buộc, 1 sơ đồ cho cả hệ thống, không mũi tên (hạng Gọn một vùng: `Không áp dụng`; hạng Mở rộng từ 9 vùng: 1 sơ đồ mỗi nhóm, mục 4.7) |
| 2 | Sơ đồ 1B — Trao đổi giữa các vùng (`flowchart`) | 1 | `02-domains.md` | Bắt buộc, 1 sơ đồ, mỗi vùng một nút (Gọn một vùng: `Không áp dụng`; Mở rộng từ 9 vùng: 1 sơ đồ mỗi nhóm, cộng Sơ đồ nhóm vùng) |
| 3 | Bảng Hồ sơ Vùng | 1 | `02-domains.md` | Bắt buộc, 1 bảng, vai trò `Core` / `Supporting` / `Generic` |
| 4 | `erDiagram` Chặng 2 của vùng | 5 | `domains/<MÃ>.md` | Bắt buộc với vùng có dữ liệu |
| 5 | Lưu đồ quy trình (`flowchart` chia làn) | 3 | `domains/<MÃ>.md` | Có chọn lọc (mục 7) |
| 6 | Vòng đời trạng thái (`stateDiagram-v2`) | 4 | `domains/<MÃ>.md` | Có chọn lọc (mục 8) |
| 7 | Từ điển Vùng — Tầng 2 | 6 | `domains/<MÃ>.md` | Bắt buộc, 1 bảng mỗi vùng |
| 8 | Bảng Bất biến | 6 | `domains/<MÃ>.md` | Bắt buộc với `Core` và `Supporting`; tùy chọn với `Generic` |
| 9 | Bảng Quyết định | 6 | `domains/<MÃ>.md` | Chỉ khi một hình thoi gộp nhiều biến số |
| 10 | Câu hỏi treo cập nhật | — | `open-questions.md` | Bắt buộc: đóng câu nghiệp vụ đã xong, hứng câu kỹ thuật cho Bước 3–4 |

Mẫu: `assets/templates/step-2/` — `02-domains.md`; `domain-stub.md` (file vùng lúc dựng Mục 1: chỉ
có phần đầu và bảng Từ điển Vùng); `domain.md` (đủ các mục, dùng khi bắt đầu làm vùng);
`README-progress.md` (mục tiến độ chèn vào `README.md`). Tiêu đề các mục trong file vùng ghi số
"Mục" của đặc tả (`## Quy trình nghiệp vụ (Mục 3)`); khi nói với người dùng, gọi mục theo tên. Ngoài ra:
- `glossary.md`: thêm ghi chú trỏ tới cho dòng Tầng 1 bị thay (luật nền mục 5) và một mục lục ngắn
  trỏ tới bảng Tầng 2 của từng vùng. Không sửa gì khác ở Tầng 1.
- `01-context.md`: **không sửa**. `erDiagram` Chặng 1 giữ nguyên làm lịch sử.

**Mã vùng:** ASCII, `UPPER_SNAKE_CASE`, 1–2 từ tiếng Anh theo năng lực nghiệp vụ (`LEDGER`,
`PAYMENT`, `BOOKING`), không trùng tên thực thể nào. Mã dùng cho tên file, id trên sơ đồ và mã luật.
**Tên vùng** tiếng Việt, bắt đầu bằng "Vùng " (`Vùng Tài khoản & Sổ cái`), dùng giống hệt nhau ở
Hồ sơ Vùng, sơ đồ 1B và nhãn làn lưu đồ.

## 3. Trình tự chạy Bước 2

```mermaid
flowchart TD
    IN(["Bước 1 đã duyệt"])
    M1["Mục 1: dựng 02-domains.md, hỏi vùng xám gộp hay tách"]
    G1{"Người dùng duyệt bản đồ vùng?"}
    N1["Nhịp 1: nháp erDiagram Chặng 2 của vùng"]
    N2["Nhịp 2: lưu đồ và vòng đời trạng thái"]
    N3["Nhịp 3: bồi ER, Từ điển Vùng, Bất biến"]
    DQ{"Delta Queue rỗng?"}
    LK["Tóm tắt vùng, hỏi xác nhận khóa"]
    NX{"Còn vùng chưa khóa?"}
    GATE(["Cổng duyệt cuối Bước 2"])
    IN --> M1 --> G1
    G1 -- "Cần sửa" --> M1
    G1 -- "Duyệt" --> N1
    N1 --> N2 --> N3 --> DQ
    DQ -- "Còn việc dở" --> N1
    DQ -- "Rỗng" --> LK --> NX
    NX -- "Còn" --> N1
    NX -- "Hết" --> GATE
```

**a. Vào bước.** Chỉ bắt đầu khi Bước 1 `Đã duyệt`. Mở đầu theo `foundations.md` mục 3.0 (nói rõ
có hai điểm duyệt: bản đồ vùng, rồi cuối bước; hạng Gọn một vùng chỉ có điểm duyệt cuối bước). Đọc `01-context.md`, `glossary.md`,
`open-questions.md`. Rồi:
- đặt Bước 2 `Đang làm`, chèn mục "Tiến độ Bước 2" từ `README-progress.md` vào `README.md`, điền
  cột Tài liệu của Bước 2: `[Bản đồ vùng](02-domains.md) · [Các vùng](domains/)`;
- `open-questions.md` còn bảng 4 cột thì thêm cột **Trạng thái**, điền `Mở` cho các dòng cũ.

**b. Mục 1 — bản đồ vùng** (mục 4). Dựng nháp `02-domains.md` sớm, ngay khi gom cụm xong lần đầu,
cùng lúc tạo `domains/<MÃ>.md` từ `domain-stub.md` cho mọi vùng, để có chỗ ghi vết khi tách hay đổi
tên thực thể ngay ở Mục 1. Hỏi các vùng xám bằng câu hỏi đánh đổi. Ghi các vùng vào bảng tiến độ
theo thứ tự làm. Khi bắt đầu một vùng, bổ sung các mục còn lại theo `domain.md`.

**Theo hạng** (`foundations.md` mục 8). Gom cụm ra **đúng một vùng** (hạng nào cũng vậy, thường là Gọn):
không vẽ Sơ đồ 1A, 1B; dưới tiêu đề của mỗi sơ đồ ghi `Không áp dụng: một vùng`; Hồ sơ Vùng vẫn có (một
dòng); dòng tiến độ ghi `Bản đồ vùng (Mục 1): Không áp dụng — một vùng` và **bỏ điểm duyệt Mục 1**, vào
thẳng vòng lặp của vùng. **Gọn** mà gom cụm ra từ hai vùng trở lên thì dự án đã vượt hạng Gọn: nâng hạng
theo `foundations.md` mục 8.4 (báo người dùng), vẽ 1A, 1B và qua điểm duyệt Mục 1 như hạng Chuẩn. **Mở rộng** (từ 9 vùng):
chia bản đồ vùng theo nhóm, mục 4.7.

**c. Điểm duyệt Mục 1.** Thủ tục cổng duyệt của `foundations.md` mục 4, với các khác biệt:
- đặt `Bản đồ vùng (Mục 1): Chờ duyệt` trong mục tiến độ, chạy script kiểm với `--map-gate`;
- nhật ký ghi Bước là `2 (Mục 1)`;
- câu hỏi duyệt: `Duyệt bản đồ vùng` / `Cần sửa`;
- được duyệt: đặt `Bản đồ vùng (Mục 1): Đã duyệt (YYYY-MM-DD)`, bỏ nhãn `(Claude đề xuất)` trong
  `02-domains.md` và ghi chúng vào dòng nhật ký `Duyệt`; Bước 2 vẫn `Đang làm`. Gợi ý người dùng mở
  phiên mới để làm từng vùng (phiên mới đọc mục tiến độ là biết làm tiếp từ đâu), hoặc làm tiếp ngay.

**d. Từng vùng** (mục 5 và 10), theo thứ tự `Core` → `Supporting` → `Generic`. Cùng vai trò thì
vùng được nhiều vùng khác gọi tới (mũi tên đi vào trên 1B) làm trước; vẫn hòa thì vùng giữ thực thể
mà nhiều vùng khác tham chiếu làm trước; vẫn hòa thì vùng có nhiều thực thể Nhóm 1 hơn. Mỗi vùng chạy vòng lặp 3 nhịp tới khi `Delta Queue`
rỗng. Cập nhật mục tiến độ mỗi khi đổi nhịp, đổi vòng hay thêm/bớt việc dở.

**e. Khóa sổ vùng — xác nhận nhẹ.** Khi vùng đạt Zero-Delta:
1. chạy script kiểm, sửa hết FAIL của vùng đó;
2. đặt trạng thái vùng `Chờ xác nhận khóa`;
3. tóm tắt vùng trong vài dòng: số thực thể (Nhóm 1/2), quy trình, vòng đời, bất biến, câu hỏi treo
   mới, thay đổi trên 1A/1B. Trước khi tóm tắt, rà hai điểm hay sót:
   - mỗi trạng thái chưa phải cuối đã được hỏi đủ 3 câu ép biên, hoặc đã chuyển vào Câu hỏi treo
     (script in danh sách các trạng thái đó ở mức INFO);
   - mỗi tác nhân hay hệ thống ngoài có làn trên lưu đồ của vùng: việc nó làm ở đó đã có trong nhãn
     `Rel` của Bước 1 chưa; chưa có thì ghi Câu hỏi treo (đoạn "Tài liệu Bước 1 cần đổi" bên dưới);
4. hỏi người dùng có khóa không: `Khóa vùng <MÃ>` / `Còn chỗ cần sửa`. Nên gộp vào câu xác nhận cuối
   Nhịp 3 (phương án `Đúng hết — khóa vùng`) hay một câu hỏi khác cùng lượt, để đỡ một lượt chỉ làm
   thủ tục. Một câu hỏi được khóa nhiều vùng. Tin nhắn hỏi khóa phải ghi tên từng vùng sẽ khóa; vùng
   khóa lại sau khi bị mở lại thì ghi thêm điều vừa đổi ở vùng đó. Câu hỏi khóa cũng tính vào giới
   hạn 3 câu mỗi lượt (`foundations.md` mục 3.2), kể cả khi viết thành lời nhắn kèm. Lượt đã đủ 3 câu
   thì để vùng ở `Chờ xác nhận khóa`, hỏi ở lượt sau; trong lúc chờ vẫn dựng nháp vùng kế tiếp.

Đây **không** phải cổng duyệt: không ghi nhật ký, không bỏ nhãn `(Claude đề xuất)`.
- Chọn `Khóa vùng`: đặt `Đã khóa`, sang vùng kế tiếp.
- Chọn `Còn chỗ cần sửa`: ghi điều cần sửa vào Delta Queue, tăng Vòng thêm 1, đặt
  `Đang làm — Nhịp <n>` với n là nhịp chứa phần phải sửa (thực thể: 1; lưu đồ, vòng đời: 2; Từ
  điển, bất biến: 3). Sửa xong thì quay lại bước 1 ở trên. Câu hỏi khóa nhiều vùng thì chỉ vùng cần
  sửa ở lại, các vùng kia vẫn khóa.

**Không hỏi khóa khi cổng duyệt cuối Bước 2 (đoạn f) tới ngay trong lượt này:** duyệt bước tính luôn là
khóa vùng. Bỏ qua việc 2 và 4, đặt thẳng `Đã khóa` rồi trình cổng.

**Tách phiên.** Bước 2 dài, mỗi phiên mới phải đọc lại skill và tài liệu. Sau khi khóa lần đầu một
vùng `Core`, và sau mỗi hai vùng khóa xong, thêm **một dòng** gợi ý mở phiên mới vào tin nhắn (không
thành câu hỏi). Không gợi ý khi chỉ khóa lại một vùng sau gợn sóng, hay khi phiên hiện tại mới chạy
dưới khoảng 10 lượt. Trước khi dừng giữa chừng, ghi vào dòng `Đang chờ người dùng:` dưới bảng tiến
độ những câu đã hỏi mà chưa có trả lời (`—` khi không có), để phiên sau hỏi tiếp đúng chỗ.

**Tiếp tục ở phiên mới.** Đọc mục tiến độ: trạng thái bản đồ vùng, vùng đang làm, nhịp, vòng, việc
còn dở, dòng `Đang chờ người dùng`. Tin nhắn đầu tiên nói trong 1–2 câu đang ở đâu (vùng, nhịp) và
sẽ làm gì tiếp, rồi hỏi lại các câu đang chờ (nếu có) hoặc vào việc ngay.

**f. Cổng duyệt cuối Bước 2.** Khi mọi vùng `Đã khóa`: thủ tục `foundations.md` mục 4 với
`--gate`. Phần trình bày thêm: mỗi vùng một dòng tóm tắt, vùng khóa thẳng mà chưa hỏi (đoạn e) thì
ghi thêm điều vừa đổi; các thay đổi trên 1A/1B từ lúc duyệt bản đồ vùng; câu hỏi treo đã đóng; câu
hỏi chuyển sang Bước 3–4.

**Mở lại bản đồ vùng.** Cần tách hay gộp vùng sau khi Mục 1 đã duyệt (cầu dao 3 vòng ở mục 10,
hoặc người dùng yêu cầu): đặt `Bản đồ vùng (Mục 1): Đang làm`, ghi nhật ký `Mở lại` với Bước
`2 (Mục 1)`, sửa, rồi qua lại điểm duyệt Mục 1. Vùng bị ảnh hưởng về `Đang làm — Nhịp 1`, tăng Vòng.

**Tài liệu Bước 1 cần đổi.** `01-context.md` và Tầng 1 đã duyệt, Bước 2 không tự sửa (trừ ghi chú
trỏ tới).
- *Tác nhân hay hệ thống ngoài mới:* báo người dùng và hỏi có mở lại Bước 1 không
  (`foundations.md` mục 2).
- *Tác nhân hay hệ thống ngoài đã có nhận thêm việc mới* (lễ tân nhập ca bác sĩ, quản lý đặt mức
  cọc) mà nhãn `Rel` chưa nói: ghi một dòng Câu hỏi treo với chặng `Bước 1 — cập nhật sơ đồ bối
  cảnh`, làm tiếp. Ở cổng duyệt cuối Bước 2, liệt kê các dòng đó và hỏi người dùng một câu lựa chọn:
  `Sửa chữ Bước 1` (khuyến nghị khi chỉ thêm việc vào nhãn `Rel` đã có, không đổi phạm vi; ghi nhật ký
  `Sửa chữ Bước 1`, `foundations.md` mục 9.2) / `Mở lại Bước 1`.
- *Quy tắc toàn hệ thống mới lộ ra ở Bước 2* (hủy chuyến thì hoàn 100%): ghi ở Từ điển Vùng của vùng
  áp dụng nó, kèm một dòng Câu hỏi treo chặng `Bước 1 — cập nhật Từ điển Tầng 1`; xử lý ở cổng cuối
  như trên.

**Thứ tự ưu tiên khi chọn câu hỏi:**
- Mục 1: vùng xám gộp hay tách → thực thể bị hai vùng giành quyền → vai trò của vùng → kênh liên vùng.
- Nhịp 1: tách, gộp, hạ cấp thực thể → bội số → thuộc tính then chốt cho quy tắc.
- Nhịp 2: các nhánh rẽ kinh doanh → 3 câu hỏi ép biên cho từng trạng thái chờ → điều gì kích hoạt
  từng lần chuyển trạng thái.
- Nhịp 3: phát biểu bất biến và hệ quả khi vi phạm (thường gộp thành một câu xác nhận) → giá trị
  chính sách (thời hạn, ngưỡng) → các `[Giả định]` còn lại.

Hầu hết câu hỏi ở Bước 2 là **câu hỏi lựa chọn thiết kế** (có khuyến nghị). Chỉ hỏi kiểu thu thập
sự thật khi hỏi về quy định đang áp dụng ("Hiện ngân hàng giữ tiền tối đa bao lâu?").

## 4. Mục 1 — Phân rã vùng nghiệp vụ

### 4.1. Năm nguyên tắc vạch ranh giới

| Nguyên tắc | Gộp chung một vùng khi | Tách hai vùng khi | Ví dụ |
| :--- | :--- | :--- | :--- |
| 1. Bất biến tức thời | Hai thực thể bị một quy tắc buộc phải đúng **ngay trong cùng một thao tác** ghi | Bên B chỉ cần cập nhật ở nhịp sau hoặc theo lô cuối kỳ | Ghi bút toán và cập nhật số dư: chung vùng Sổ cái. Gom lệnh cuối ngày để đối soát: vùng Đối soát |
| 2. Dịch chuyển ngữ nghĩa | Danh từ giữ cùng định nghĩa, thuộc tính, quy tắc | Cùng một danh từ Bước 1 mang nghĩa và hành vi khác hẳn ở hai mảng việc | `PRODUCT` tách thành `CATALOG_PRODUCT` (giá, ảnh) và `STOCK_ITEM` (vị trí kệ) |
| 3. Vòng đời & nhịp thay đổi | Sinh ra, đổi trạng thái, đóng lại theo cùng một quy trình | Tần suất đổi dữ liệu hay đổi luật chênh nhau lớn | Hồ sơ khách hàng (ít đổi) tách khỏi lệnh chuyển tiền (sinh liên tục) |
| 4. Một chủ ghi duy nhất | Khởi tạo và sửa trạng thái gốc quy về một đầu mối | Hai vùng dự kiến cùng sửa trực tiếp một thực thể | Khách và quản trị đều sửa `ORDER`: quy `ORDER` về vùng Đơn hàng, hai vai trò chỉ gửi yêu cầu vào |
| 5. Năng lực nghiệp vụ | Gom theo năng lực giải bài toán (Định danh, Định giá, Sổ cái, Đối soát) | Đang gom theo màn hình, phòng ban hay tầng kỹ thuật | Cấm vùng kỹ thuật như "Vùng Auth Middleware", "Vùng Queue", "Vùng Báo cáo DB" |

**Báo cáo chỉ đọc** (thống kê, tỉ lệ) không phải lý do lập vùng riêng: công thức là `Derived
Formula` ở vùng giữ dữ liệu gốc. Chỉ lập vùng báo cáo khi người dùng coi việc phân tích là một năng
lực nghiệp vụ riêng có quy tắc của nó; cách tổng hợp dữ liệu kỹ thuật để Bước 3.

**Gửi thông báo** (SMS, email, Zalo, push) cũng vậy: không phải lý do lập vùng riêng. Vùng nào quyết định
"khi nào báo, báo gì" thì giữ việc đó (ô Trách nhiệm, làn hệ thống ngoài trên lưu đồ); cách gửi (hàng
đợi, cổng đối tác, thử lại) để Bước 3. Chỉ lập vùng thông báo khi nó giữ thực thể Nhóm 1 có quy tắc riêng
(ví dụ đăng ký nhận tin có đồng ý và hủy đăng ký); vùng không giữ thực thể Nhóm 1 nào thì script báo WARN.

### 4.2. Bốn bước phân rã

1. **Điểm bàn giao (Pivotal Milestones).** Từ các luồng trên `C4Context`, tìm mốc kết thúc một giai
   đoạn nghiệp vụ và chuyển sang giai đoạn có mục tiêu khác. Đó là ứng viên ranh giới vùng. Mỗi
   `Rel` của Bước 1 phải có vùng nhận: tên mỗi tác nhân và hệ thống ngoài xuất hiện trong Hồ sơ
   Vùng (cột Trách nhiệm) hoặc làm làn trên lưu đồ của vùng xử lý nó.
2. **Gom cụm thực thể** của `erDiagram` Chặng 1 theo nguyên tắc 1 và 3. Thực thể bị hai vùng giành
   quyền (thực thể bị kéo căng): theo nguyên tắc 2, giao cho vùng **khởi tạo vòng đời** làm chủ (vùng
   kia chỉ đọc qua tham chiếu), hoặc tách thành hai thực thể chuyên biệt. Tách hay đổi tên ở bước
   này thì ghi ngay vết vào Từ điển Vùng và ghi chú trỏ tới ở Tầng 1.
3. **Bộ lọc 4 bẫy:**
   - *Vùng CRUD vụn:* vùng chỉ ôm một danh mục tĩnh, không có bất biến hay quyết định riêng → sáp
     nhập vào vùng vận hành quy tắc trên nó. Tránh "một thực thể = một vùng".
   - *Siêu vùng:* vùng ôm phần lớn thực thể với nhiều quy trình độc lập → cắt ở các chỗ "nhất quán
     sau" để tách vùng bổ trợ.
   - *Đồng sở hữu:* một thực thể nằm trong hai khung của 1A → quy về đúng một vùng chủ.
   - *Hỏi–đáp vòng tròn:* hai vùng trên 1B phải gọi qua lại liên tục trong cùng một bước kiểm tra →
     ranh giới đang cắt ngang một bất biến: gộp lại, hoặc dời dữ liệu về một phía.
   Vi phạm thì sửa rồi quay lại bước 2.
4. **Gắn vai trò** để điều tiết độ sâu ở Tầng chi tiết:
   - `Core`: vùng lõi phức tạp, rủi ro cao → phân tích sâu toàn diện;
   - `Supporting`: vùng bổ trợ → luồng chính và các lỗi lớn;
   - `Generic`: vùng phổ thông, có giải pháp tiêu chuẩn → tối giản.

**Vùng xám** (gộp hay tách đều có lý): nêu phương án khuyến nghị kèm 1–2 câu hỏi đánh đổi, mỗi
phương án ghi hệ quả của *Gộp* và *Tách*, để người dùng chọn. Người dùng chọn phương án trái một
nguyên tắc (ví dụ tách hai thực thể mà một quy tắc buộc đúng trong cùng một thao tác): làm theo, nêu
hệ quả một lần, ghi một câu `Đánh đổi đã chọn: …` vào ô Trách nhiệm của vùng liên quan; nếu sinh
vòng phụ thuộc thì ghi dòng xác nhận vòng (mục 4.4).

### 4.3. Sơ đồ 1A — Ranh giới vùng & chủ quyền thực thể

```mermaid
flowchart TB
    subgraph LEDGER["Vùng Tài khoản & Sổ cái (Core)"]
        ACCOUNT[("ACCOUNT")]
        LEDGER_ENTRY[("LEDGER_ENTRY")]
    end
    subgraph PAYMENT["Vùng Điều phối Chuyển tiền (Core)"]
        TRANSFER_ORDER[("TRANSFER_ORDER")]
    end
```

- Mỗi vùng một `subgraph`: id là **mã vùng**, nhãn là `"<Tên vùng> (<Vai trò>)"`.
- Mỗi thực thể **Nhóm 1** của vùng là một hình trụ `ID[("ID")]`: id và nhãn đều là tên thực thể.
  Thực thể Nhóm 2 không vẽ ở đây (nằm ở `erDiagram` của vùng).
- Mỗi thực thể nằm trong **đúng một** khung. **Không có mũi tên nào.**
- Không bọc thêm khung "hệ thống" ngoài cùng.
- Khung có từ 5 thực thể trở lên bị xếp thành một cột rất cao: thêm dòng `direction LR` ngay dưới
  dòng `subgraph` của khung đó.

### 4.4. Sơ đồ 1B — Trao đổi thông tin giữa các vùng

```mermaid
flowchart LR
    PAYMENT["Vùng Điều phối Chuyển tiền"]
    LEDGER["Vùng Tài khoản & Sổ cái"]
    PAYMENT -- "Phong tỏa, quyết toán, giải tỏa tiền của lệnh" --> LEDGER
```

- Mỗi vùng một nút: id là mã vùng, nhãn là tên vùng.
- **Chiều mũi tên là vùng chủ động** gửi yêu cầu hay thông báo (giống `Rel` ở `C4Context`). Phản
  hồi đi kèm yêu cầu không vẽ thêm mũi tên ngược.
- Nhãn nêu thông tin trao đổi, 2–8 từ. Mỗi cặp vùng tối đa một mũi tên mỗi chiều.
- Không vẽ tác nhân, hệ thống ngoài hay thực thể ở đây.
- **Vòng phụ thuộc** (A → B và B → A, hoặc vòng dài hơn) là dấu hiệu của bẫy hỏi–đáp vòng tròn: báo
  người dùng. Nếu giữ (hai chiều khác thời điểm, không gọi qua lại trong cùng một bước kiểm tra), ghi
  ngay dưới sơ đồ một dòng `Vòng phụ thuộc đã xác nhận: A ↔ B — <lý do>`; vòng qua ba vùng trở lên
  thì liệt kê đủ: `A ↔ B ↔ C`.

### 4.5. Bảng Hồ sơ Vùng

| Mã vùng | Tên vùng | Vai trò | Trách nhiệm cốt lõi & bất biến bảo vệ | Phạm vi loại trừ (không thuộc vùng này) |
| :--- | :--- | :--- | :--- | :--- |
| `LEDGER` | Vùng Tài khoản & Sổ cái | Core | Quản lý `ACCOUNT`, phong tỏa tạm, bảo toàn bút toán; số dư khả dụng không âm | Không định tuyến lệnh ra liên ngân hàng; không xét hạn mức ngày |

Mỗi ô một đến hai câu ngắn. Cột Phạm vi loại trừ nêu việc dễ bị hiểu nhầm là của vùng này.

### 4.6. Đồng bộ ngược lên 1A và 1B (có chọn lọc)

Khi làm sâu từng vùng:
1. **Chi tiết hóa bên trong một kênh đã có** (một mũi tên bung thành nhiều lần kiểm tra, giữ tạm,
   xác nhận, báo lỗi): **giữ nguyên 1B**.
2. **Dời chủ quyền, tách, đổi tên hay thêm mới thực thể Nhóm 1** (kể cả thực thể kết hợp): sửa 1A
   (và Hồ sơ Vùng nếu phạm vi đổi) ngay, không cần duyệt lại bản đồ vùng; liệt kê ở cổng duyệt cuối.
3. **Cần kênh mới giữa hai vùng chưa nối,** hoặc chiều mới tạo vòng phụ thuộc: **dừng và hỏi** người
   dùng. Chỉ khi họ chốt mở kênh mới (thay vì đi qua vùng điều phối sẵn có) mới thêm mũi tên vào 1B.

### 4.7. Nhóm vùng (hạng Mở rộng, từ 9 vùng)

Từ 9 vùng, một Sơ đồ 1A và một Sơ đồ 1B có quá nhiều khung và mũi tên, render ra chữ nhỏ không đọc
được. Khi Hồ sơ quy mô là hạng Mở rộng và Hồ sơ Vùng có từ 9 dòng, chia bản đồ vùng theo **nhóm vùng**:

1. **Gom nhóm.** Mỗi nhóm là một cụm vùng phục vụ chung một mục tiêu nghiệp vụ (ví dụ nhóm Tiền, nhóm
   Vận hành), tối đa 8 vùng một nhóm. Vùng trao đổi nhiều với nhau thì nên chung nhóm. Hỏi người dùng
   cách gom bằng câu hỏi đánh đổi khi có hai cách gom hợp lý.
2. **Cột `Nhóm`** thêm vào cuối bảng Hồ sơ Vùng: mã nhóm ASCII UPPER_SNAKE_CASE trong dấu `` ` ``.
3. **Sơ đồ nhóm vùng** (tiêu đề `## Sơ đồ nhóm vùng`, đặt trước 1A): `flowchart LR`, mỗi nhóm một nút
   (id là mã nhóm, nhãn là tên nhóm), mỗi cặp nhóm có trao đổi trên 1B một mũi tên gộp nhãn.
4. **1A theo nhóm.** Mỗi nhóm một Sơ đồ 1A, tiêu đề `## 1A. Ranh giới vùng & chủ quyền thực thể — nhóm
   `MÃ_NHÓM``, chỉ có khung của các vùng trong nhóm. Luật của mục 4.3 giữ nguyên trên từng sơ đồ; mỗi
   thực thể vẫn nằm trong đúng một khung trên toàn bộ các sơ đồ.
5. **1B theo nhóm.** Mỗi nhóm một Sơ đồ 1B, tiêu đề `## 1B. Trao đổi thông tin giữa các vùng — nhóm
   `MÃ_NHÓM``: nút của các vùng trong nhóm, cộng nút của vùng nhóm khác có trao đổi với nhóm này; mũi tên
   là mọi trao đổi chạm ít nhất một vùng của nhóm. Trao đổi giữa hai nhóm vẽ ở cả hai sơ đồ.

Điểm duyệt Mục 1 trình Sơ đồ nhóm vùng trước, rồi từng cặp 1A, 1B theo nhóm. Script kiểm Bước 2 đọc mọi
Sơ đồ 1A, 1B như một bản đồ, và kiểm cột Nhóm, tiêu đề có nhóm, vùng nằm đúng sơ đồ nhóm của nó, Sơ đồ
nhóm vùng đủ nút và đủ mũi tên giữa các nhóm. Dưới 9 vùng thì không chia (script báo WARN). Dự án đã
có bản đồ một sơ đồ mà lên 9 vùng thì đó là một việc bổ sung khi nâng hạng (`foundations.md` mục 8.4).

## 5. Vòng lặp 3 nhịp cho từng vùng

Ba góc nhìn khóa chéo nhau: `erDiagram` cho danh từ và điểm neo `status`; lưu đồ và vòng đời soi
chiếu sự kiện, nhánh hủy, quá hạn cho nhau; quá trình vẽ hành vi làm **lộ ra thực thể Nhóm 2** để
bồi ngược về `erDiagram`. Mọi thứ của vùng ghi trong `domains/<MÃ>.md`.

**Nhịp 1 — Neo khung thực thể** (1–2 lượt ngắn). Từ 1A, dựng nháp `erDiagram` Chặng 2 của vùng
(mục 6). Chưa đoán thực thể trung gian khi chưa vẽ hành vi. Mỗi lần tách, đổi tên, hạ cấp thực thể
Bước 1 thì ghi vết vào Từ điển Vùng ngay.

**Nhịp 2 — Hành vi và trạng thái.** Vẽ lưu đồ (mục 7) và vòng đời (mục 8) cho những gì qua bộ lọc.
Vùng thiên về *điều phối tác vụ* (thanh toán, đặt hàng) mở đầu bằng lưu đồ rồi rút ra vòng đời; vùng
xoay quanh *vòng đời hồ sơ, chứng từ* (hợp đồng, hồ sơ vay) mở đầu bằng vòng đời rồi vẽ lưu đồ cho
các bước chuyển phức tạp. **Năm tín hiệu lộ ra thực thể Nhóm 2:**
1. khóa hay giữ tài nguyên qua một khoảng chờ → thực thể giữ tạm (`BALANCE_HOLD`, `SOFT_RESERVATION`);
2. thực hiện nhiều lượt hay từng phần → thực thể theo lượt (`PAYMENT_ATTEMPT`, `PARTIAL_REFUND`);
3. tạm dừng chờ duyệt hay xử lý tranh chấp → hồ sơ xử lý (`APPROVAL_TICKET`, `DISPUTE_CASE`);
4. nghiệp vụ cần tra lịch sử đổi trạng thái kèm người làm và lý do → thực thể lịch sử
   (`ORDER_STATUS_HISTORY`);
5. vùng phải tự giữ bản ghi về sự kiện của vùng khác để tính quy tắc của mình (không đọc thẳng dữ
   liệu vùng đó) → thực thể ghi nhận (`NO_SHOW_STRIKE` ở vùng chuyên cần, ghi mỗi lần lịch hẹn bị
   đánh dấu Không đến).

**Nhịp 3 — Bồi đắp và khóa sổ.** Bồi `erDiagram` (thêm Nhóm 2, khóa giá trị `enum status`, thêm
thuộc tính phục vụ điều kiện chắn như `expires_at`), hoàn thiện Từ điển Vùng, Bảng Bất biến, Bảng
Quyết định (mục 9). Rồi kiểm **tam giác đồng bộ**:
1. `erDiagram` ↔ Từ điển Vùng: mọi thực thể có định nghĩa; mọi thực thể Bước 1 bị thay có vết;
2. vòng đời ↔ `erDiagram`: thực thể tồn tại, tập trạng thái khớp từng chữ với `enum status`;
3. lưu đồ ↔ các phần còn lại: bước giữ tạm có thực thể Nhóm 2 hoặc trạng thái đỡ; biến số trong
   hình thoi có thuộc tính hoặc công thức tương ứng.

Hết Nhịp 3, xét `Delta Queue` (mục 10).

## 6. Quy chuẩn `erDiagram` Chặng 2 (Mục 5)

Mỗi vùng có dữ liệu **một** `erDiagram`, chỉ gồm thực thể của vùng và tham chiếu tới vùng khác.

**Các phép tái cấu trúc thực thể Bước 1:**
- *Giữ và làm giàu:* thực thể đúng bản chất, thêm thuộc tính logic chính.
- *Tách trạng thái và sự kiện:* tách dữ liệu hiện hành khỏi lịch sử biến động không đổi được
  (`BALANCE` → `ACCOUNT.posted_balance` + `LEDGER_ENTRY`).
- *Hóa giải nhiều-nhiều:* `}o--o{` thành thực thể kết hợp có thuộc tính riêng (`ORDER_ITEM`).
- *Hạ cấp:* bỏ hộp thực thể chỉ là một thuộc tính hay một công thức, đưa về Từ điển Vùng dạng
  `Derived Formula` (`AVAILABLE_BALANCE`).
- *Nâng cấp*: một `Domain Concept` của Tầng 1 cần lưu dữ liệu và có vòng
  đời riêng (tiền cọc) thì thành thực thể, **giữ nguyên tên**. Dòng Tầng 2 phân loại `Entity`, Nguồn
  gốc ghi `Nâng từ khái niệm <TÊN> (Tầng 1)`; dòng Tầng 1 nhận ghi chú trỏ tới.

- *Đổi quan hệ hay đổi chủ, giữ tên*: thực thể giữ nguyên tên nhưng quan hệ
  đã duyệt ở Bước 1 đổi (ghế nay thuộc sơ đồ ghế, không thuộc xe). Dòng Tầng 1 nhận ghi chú trỏ tới
  (`→ Bước 2: giữ tên, nay thuộc SEAT_LAYOUT thay vì VEHICLE`); không cần dòng Tầng 2.

Thực thể kết hợp sinh ra khi hóa giải nhiều-nhiều mà mang dữ liệu nghiệp vụ riêng (số lượng, giá,
thời lượng) là Nhóm 1 và lên 1A; chỉ để nối hai bên thì cân nhắc giữ quan hệ.

Mỗi thực thể trong vùng có ít nhất một quan hệ, hoặc được vùng khác tham chiếu qua `_REF`. Danh mục
áp theo giá trị (lịch ngày lễ tra theo ngày đi) không nối với thực thể nào thì ghi một dòng
`` Không có quan hệ: `<THỰC_THỂ>` — <lý do> `` dưới sơ đồ.

**Tham chiếu qua biên `<THỰC_THỂ>_REF`.** Thực thể của vùng khác xuất hiện ở đây phải mang hậu tố
`_REF` và chỉ có **đúng một** thuộc tính: định danh của thực thể gốc (cùng tên với thuộc tính đầu
tiên của nó ở vùng chủ), kiểu `id`, chú thích ghi `"Tham chiếu chỉ đọc từ vùng <MÃ>"`. Không chép
thuộc tính khác của vùng chủ. Thực thể của vùng khác không bao giờ xuất hiện mà thiếu `_REF`.

**Thuộc tính:**
- Kiểu logic: `id`, `string`, `text`, `int`, `decimal`, `money`, `boolean`, `date`, `datetime`, `enum`.
- **Cấm:** kiểu vật lý (`varchar(64)`, `bigint`, `timestamptz`), khóa `PK`/`FK`/`UK`, cột kỹ thuật
  (`created_at`, `updated_at`, `deleted_at`, `version`…). Thời điểm mang nghĩa nghiệp vụ thì đặt tên
  nghiệp vụ (`posted_at`, `requested_at`, `expires_at`).
- **Thuộc tính đầu tiên** của mỗi thực thể trong vùng là định danh nghiệp vụ kiểu `id`, chú thích bắt
  đầu bằng **`Nhóm 1:`** hoặc **`Nhóm 2:`**.
- Thuộc tính `enum` liệt kê giá trị trong chú thích, cách nhau bằng dấu phẩy, viết `UPPER_SNAKE_CASE`:
  `enum status "HELD, SETTLED, RELEASED"`.
- Thực thể có vòng đời biến thiên mang `enum status`: đó là danh sách ứng viên vẽ vòng đời ở Nhịp 2.
- Tên thực thể, quan hệ, bội số: như Chặng 1 (`step-1-context.md` mục 6), kể cả quy tắc "bội số là
  một khẳng định".
- Không có thực thể Nhóm 3 (`IDEMPOTENCY_RECORD`, `OUTBOX_EVENT`…): ghi vào Câu hỏi treo cho Bước 4.

```mermaid
erDiagram
    CUSTOMER_REF ||--o{ ACCOUNT : "đứng tên"
    ACCOUNT ||--o{ BALANCE_HOLD : "bị phong tỏa tạm bởi"

    CUSTOMER_REF {
        id customer_code "Tham chiếu chỉ đọc từ vùng PROFILE"
    }
    ACCOUNT {
        id account_number "Nhóm 1: Số tài khoản"
        money posted_balance "Số dư đã hạch toán"
        enum status "ACTIVE, FROZEN, CLOSED"
    }
    BALANCE_HOLD {
        id hold_ref "Nhóm 2: Khoản phong tỏa tạm"
        money held_amount "Số tiền đang giữ"
        datetime expires_at "Hết hạn giữ"
        enum status "HELD, SETTLED, RELEASED"
    }
```

**Bố cục.** Hai tham chiếu cùng nối tới hai thực thể (dạng chữ X) thì hai đường cắt nhau, nhãn
nằm ngay chỗ cắt; rút ngắn nhãn không đủ. Đảo chiều một quan hệ (`B |o--o| A_REF` thay cho
`A_REF |o--o| B`) hoặc đổi thứ tự khai báo để Mermaid xếp thành nhiều tầng, rồi kiểm lại bằng script render.

## 7. Quy chuẩn lưu đồ quy trình `flowchart` (Mục 3)

**Bộ lọc — chỉ vẽ quy trình có ít nhất một trong ba:** từ 2 điểm rẽ nhánh kinh doanh trở lên; phối
hợp với vùng khác hay đối tác ngoài; có bước giữ tạm hay chờ. Bỏ qua thao tác thêm/sửa/xóa một bước.
Vùng không có quy trình nào qua bộ lọc thì ghi trong mục Quy trình một dòng
`Không có quy trình qua bộ lọc: <lý do>`.

**Quy chuẩn:**
- Mỗi lưu đồ một mục con `### Quy trình: <tên>`, ngay dưới là khối `flowchart TD`.
- **Làn** là `subgraph`, chia theo tác nhân, hệ thống ngoài (đúng *Tên hiển thị* trong Từ điển
  Tầng 1) hoặc vùng nghiệp vụ (đúng tên vùng). **Cấm** làn theo tầng kỹ thuật (Frontend, Backend,
  Database, Queue, API). Tối đa 5 làn.
- **Hình khối:** sân vận động `(["…"])` = kích hoạt đầu vào hoặc kết cục cuối; chữ nhật `["…"]` =
  hành động (động từ + danh từ chuẩn); hình thoi `{"…?"}` = kiểm tra điều kiện kinh doanh, mọi mũi
  tên ra có nhãn nhánh.
- **Ngân sách:** khoảng 7–15 nút mỗi lưu đồ. Dài hơn thì tách quy trình.
- **Vùng khác là hộp đen:** làn của vùng khác chỉ có kích hoạt, kết cục và **một hộp ủy thác** cho
  mỗi lần gọi; không có hình thoi, không bung nội bộ của vùng đó. Có làn của vùng khác thì 1B phải
  có mũi tên giữa hai vùng; chưa có thì đó là kênh mới (mục 4.6.3): dừng và hỏi.
- **Không bỏ lửng:** mọi nút không phải sân vận động đều có mũi tên đi ra.
- Điều kiện gộp nhiều biến số thì gom vào **một** hình thoi ghi mã bảng (`"Lệnh hợp lệ theo
  DT-PAYMENT-01?"`) và giải nén ở Bảng Quyết định (mục 9).
- Biến trong hình thoi chỉ là dữ liệu của vùng mình, hoặc kết quả hộp ủy thác vừa trả về. Cần dữ
  liệu của vùng khác thì vẽ hộp ủy thác trước hình thoi, hoặc ghi ràng buộc dạng `Tại lúc ghi:`
  (mục 9.2).
- Khai báo nút trong `subgraph` của làn, mũi tên viết sau cùng. Nhãn nút và nhãn mũi tên ngắn.

```mermaid
flowchart TD
    subgraph LANE_PAY["Vùng Điều phối Chuyển tiền"]
        T1(["Nhận yêu cầu phong tỏa cho lệnh"])
        O1(["Báo từ chối phong tỏa"])
        O2(["Báo phong tỏa xong"])
    end
    subgraph LANE_LED["Vùng Tài khoản & Sổ cái"]
        L1{"ACCOUNT ACTIVE và đủ AVAILABLE_BALANCE?"}
        L2["Tạo BALANCE_HOLD"]
    end
    T1 --> L1
    L1 -- "Không" --> O1
    L1 -- "Có" --> L2 --> O2
```

**Bố cục.** Mermaid tự xếp làn, không bảo đảm các làn thẳng hàng. Giữ ít làn, khai báo làn theo
thứ tự luồng đi, và kiểm bằng script render. Nhãn chồng thì rút ngắn nhãn trước tiên. Mũi tên đi
xuyên qua hộp thì thử lần lượt: đặt hình thoi vào làn của vùng ra quyết định; khai báo nhánh đi sang
làn xa trước các nhánh khác; dời khai báo nút đích của nhánh ngang xuống cuối khối.

## 8. Quy chuẩn vòng đời `stateDiagram-v2` (Mục 4)

**Bộ lọc:** chỉ vẽ cho thực thể (Nhóm 1 hoặc 2) có **từ 3 trạng thái nghiệp vụ trở lên** kèm luật
chặn quay lui, hủy ngang hoặc quá hạn. Cờ hai giá trị (`ACTIVE` / `SUSPENDED`) chỉ ghi trong Từ điển
Vùng. Thực thể có `enum status` từ 3 giá trị mà không qua bộ lọc thì ghi một dòng
`` Không vẽ vòng đời: `<THỰC_THỂ>` — <lý do> `` trong mục Vòng đời. Vùng không có thực thể nào qua bộ lọc
thì cả mục là một dòng `Không có thực thể nào qua bộ lọc: <lý do>`.

**Quy chuẩn:**
- **Một sơ đồ = một thực thể của vùng.** Mục con `` ### Vòng đời `<THỰC_THỂ>` ``, ngay dưới là khối
  `stateDiagram-v2`. Không trộn trạng thái của nhiều thực thể.
- Tên trạng thái `UPPER_SNAKE_CASE`, **khớp từng chữ** với giá trị `enum status` của thực thể trên
  `erDiagram`, đủ cả hai chiều.
- Nhãn mũi tên: `Sự kiện kích hoạt [Điều kiện chắn]`, phần điều kiện chắn có thể bỏ. Mọi mũi tên
  giữa hai trạng thái và từ `[*]` có nhãn. Nhãn ngắn (2–8 từ).
- Mọi trạng thái hoặc có mũi tên đi tiếp, hoặc là trạng thái cuối (`--> [*]`). Không có ngõ cụt.
- **Chuyển theo thời gian** (quá hạn giữ, nhắc trước 24 giờ, tự hủy khi chưa nộp cọc): nhãn bắt đầu
  bằng `Hết <CHÍNH_SÁCH>` hoặc `Quá <CHÍNH_SÁCH>`. Giá trị thời gian đã có ở Tầng 1 thì gọi thẳng tên
  dòng Tầng 1, không chép giá trị sang Tầng 2; chưa có thì thêm một dòng `Domain Policy` ở Từ điển
  Vùng. Cơ chế canh giờ (bộ hẹn giờ, quét định kỳ) ghi Câu hỏi treo cho Bước 4.
- Hai mũi tên ngược chiều giữa cùng hai trạng thái hay làm nhãn chồng nhau dù đã rút ngắn: thêm dòng
  `direction LR` ngay dưới `stateDiagram-v2` (cách hiệu quả nhất đã thử); chưa hết thì khai báo hai
  mũi tên đó cách xa nhau trong khối, rồi kiểm lại.

**Ba câu hỏi ép biên.** Vẽ xong đường thành công, rà từng trạng thái chờ hay đang xử lý (tối đa
2–3 câu mỗi lượt):
1. có được **hủy hay từ chối ngang** ở trạng thái này không, ai được làm;
2. **quá hạn hay treo** thì chuyển đi đâu;
3. bước sau **thất bại** thì quay lui, đóng lỗi ở trạng thái cuối, hay sang trạng thái bù trừ/chờ
   đối soát.

```mermaid
stateDiagram-v2
    [*] --> HELD : Yêu cầu phong tỏa [đủ AVAILABLE_BALANCE]
    HELD --> SETTLED : Lệnh thành công
    HELD --> RELEASED : Lệnh thất bại hoặc bị hủy
    SETTLED --> [*]
    RELEASED --> [*]
```

## 9. Quy chuẩn Từ điển Vùng, Bất biến, Bảng Quyết định (Mục 6)

### 9.1. Từ điển Vùng — Tầng 2

Kế thừa Tầng 1, **không chép lại** khái niệm không đổi. Một dòng cho mỗi:
- thực thể **mới** hoặc **đổi nghĩa, đổi tên, tách ra** của vùng (Nhóm 1, Nhóm 2). Thực thể Bước 1
  giữ nguyên nghĩa (chỉ thêm thuộc tính) thì dùng dòng Tầng 1, không thêm dòng;
- công thức dẫn xuất, chính sách của vùng, khái niệm chỉ vùng này dùng (kể cả cờ hai giá trị).

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại tại Vùng | Định nghĩa / Công thức logic trong Vùng | Nguồn gốc / Vết kế thừa |
| :--- | :--- | :--- | :--- | :--- |
| `BALANCE_HOLD` | Khoản phong tỏa tạm | Entity (Nhóm 2) | Tiền khóa tạm trên `ACCOUNT` chờ kết quả lệnh, chưa trừ vào `posted_balance`. | Tách từ `BALANCE` (Bước 1); lộ ra ở Nhịp 2. |
| `AVAILABLE_BALANCE` | Số dư khả dụng | Derived Formula | `ACCOUNT.posted_balance - SUM(BALANCE_HOLD.held_amount)` của các khoản `HELD`. | Hạ cấp từ `BALANCE` (Bước 1). |

- **Phân loại tại Vùng:** `Entity (Nhóm 1)`, `Entity (Nhóm 2)`, `Derived Formula`, `Domain Policy`,
  `Domain Concept`.
- **Thuật ngữ chuẩn:** ASCII, `UPPER_SNAKE_CASE`, không trùng thuật ngữ của Tầng 1 (trừ thực thể
  *Nâng cấp*, giữ nguyên tên) hay của vùng khác.
- **Nguồn gốc:** thực thể Bước 1 bị thay thì nêu tên cũ và phép biến đổi (`Tách từ`, `Đổi tên từ`,
  `Hạ cấp từ`, `Gộp từ`, `Nâng từ khái niệm`, `Hóa giải nhiều-nhiều từ`). Khái niệm mới thì
  `Mới ở Bước 2` kèm chỗ lộ ra.
- Khái niệm Tầng 1 cần cách tính cụ thể của một vùng (tỉ lệ Không đến tính trên những lịch nào):
  không viết lại dưới cùng tên; đặt thuật ngữ mới cho phần cụ thể, Nguồn gốc ghi
  `Cụ thể hóa <TÊN> (Tầng 1)`.
- Chính sách có giá trị người dùng đã nêu thì ghi giá trị trong ô Định nghĩa.
- Dòng Tầng 1 bị thay nhận **ghi chú trỏ tới** (luật nền mục 5).

### 9.2. Bảng Bất biến

Bắt buộc với vùng `Core` và `Supporting`. Vùng `Generic` không lập thì ghi một dòng
`Không lập Bảng Bất biến (vùng Generic).`

| Mã luật | Phát biểu (biểu thức hoặc ràng buộc) | Thực thể chịu chi phối | Hệ quả khi vi phạm |
| :--- | :--- | :--- | :--- |
| `INV-LEDGER-01` | `AVAILABLE_BALANCE >= 0` sau mọi lần tạo `BALANCE_HOLD` hoặc ghi nợ. | `ACCOUNT`, `BALANCE_HOLD` | Từ chối phong tỏa, báo thiếu số dư khả dụng. |

Mã `INV-<MÃ VÙNG>-NN`, tăng dần, không dùng lại. Mỗi phát biểu kiểm được đúng/sai trên dữ liệu, gọi
tên bằng thuật ngữ chuẩn. Bất biến không được mâu thuẫn với lưu đồ hay vòng đời.

**Ràng buộc với dữ liệu của vùng khác** (bác sĩ phải có ca phủ giờ hẹn, mà ca thuộc vùng khác) chỉ
kiểm được **tại lúc ghi**; sau đó dữ liệu vùng kia đổi thì ràng buộc có thể sai. Ghi ở vùng thực
hiện việc ghi, phát biểu bắt đầu bằng `Tại lúc ghi:`, và nêu quy trình bù khi nó sai về sau (ví dụ
trạng thái `NEEDS_RESCHEDULE` cùng lưu đồ dời lịch). Chỉ ràng buộc trong cùng một vùng mới được coi
là luôn đúng.

### 9.3. Bảng Quyết định (tùy chọn)

Chỉ lập khi một hình thoi trên lưu đồ gộp nhiều biến số. Mục con `### DT-<MÃ VÙNG>-NN — <câu hỏi
của hình thoi>`, ngay dưới là bảng: mỗi cột một điều kiện, cột cuối `Kết quả`, mỗi dòng một tổ hợp;
ô "không quan tâm" ghi `—`. Mã bảng phải xuất hiện trong nhãn hình thoi tương ứng.

## 10. Hội tụ: Delta Queue và điều kiện dừng

**Delta Queue** là danh sách việc dở của một vùng sau Nhịp 3. Nó là trạng thái làm việc, ghi ở cột
"Việc còn dở" của mục tiến độ (để phiên sau làm tiếp được), không thành tài liệu riêng.

**Hai nguồn sinh việc dở:**
1. *Trong vùng:* thực thể Nhóm 2 vừa thêm đủ phức tạp để cần vòng đời hay lưu đồ riêng; một bất biến
   vừa chốt buộc sửa nhánh ở Nhịp 2.
2. *Gợn sóng liên vùng:* đang làm vùng B thì thấy B cần thêm yêu cầu mới từ vùng A đã khóa, hoặc
   người dùng nêu một quy tắc mới làm đổi vùng A đã khóa → mở lại
   A: tăng Vòng của A, đặt `Đang làm — Nhịp <n>` (n là nhịp chứa thay đổi), ghi việc dở cho A. Làm
   xong B rồi quay lại A. Sửa A lại đụng tới B thì xử lý giống hệt theo chiều ngược.

Vòng mở lại do gợn sóng cũng tính vào cầu dao 3 vòng, và tăng cột **Gợn sóng** của vùng bị mở lại
(để phiên sau còn biết lý do). Một vùng bị gợn sóng mở lại lần thứ hai: hỏi người dùng có nên gộp
hai vùng đó không (dấu hiệu bẫy hỏi–đáp vòng tròn). Ghi trả lời vào một dòng dưới bảng Tiến độ Bước 2:
`Gợn sóng \`MÃ\`: <lựa chọn của người dùng>`. Cả hai lần mở lại đều do người dùng thêm quy tắc cho
chính vùng đó, không do vùng nào khác kéo theo, thì không có hai vùng để gộp: không hỏi, ghi
`Gợn sóng \`MÃ\`: không hỏi gộp — <lý do> (Claude đề xuất)`, và liệt kê dòng này cùng các điểm
`(Claude đề xuất)` ở cổng duyệt Bước 2.

**Vòng 1** nạp toàn bộ thực thể của vùng từ 1A và các kênh từ 1B. **Vòng 2 trở đi** giữ nguyên phần
đã chốt, chỉ xử lý các mục trong Delta Queue qua đủ 3 nhịp, rồi soát lại tam giác đồng bộ.

**Van lọc phạm vi.** Trước khi xét Delta Queue, chuyển mọi câu hỏi cài đặt kỹ thuật (bộ hẹn giờ,
khóa phân tán, `SELECT FOR UPDATE`, thử lại khi lỗi mạng, bảng `IDEMPOTENCY`/`OUTBOX`) vào Câu hỏi
treo cho Bước 3–4. **Câu hỏi kỹ thuật không bao giờ mở thêm vòng ở Bước 2.**

**Lớp dừng 1 — Zero-Delta.** Vùng hội tụ khi đạt cả 4 điều:
1. mọi thực thể Nhóm 2 mới hoặc chỉ là cờ đơn giản, hoặc đã có đủ vòng đời/lưu đồ;
2. không còn trạng thái cụt đường hay nhánh hình thoi bỏ lửng;
3. Bảng Bất biến không mâu thuẫn với lưu đồ và vòng đời;
4. tam giác đồng bộ khớp hoàn toàn.

**Lớp dừng 2 — Cầu dao 3 vòng.** Xong Nhịp 3 của vòng thứ 3 mà Delta Queue vẫn còn việc phải mở
vòng thứ 4 (thực thể hay luồng mới): dừng và hỏi người dùng bằng câu hỏi lựa chọn:
- *Tách vùng* (khuyến nghị khi vùng ôm nhiều quy trình độc lập): mở lại bản đồ vùng (mục 3), tách
  siêu vùng thành hai;
- *Khóa phạm vi phiên bản đầu*: các mục còn lại ghi vào Câu hỏi treo với chặng `Sau phiên bản đầu`,
  rồi khóa vùng.

Hỏi xong thì ghi trả lời vào một dòng dưới bảng Tiến độ Bước 2: `Cầu dao \`MÃ\`: <lựa chọn của người
dùng>`. Người dùng muốn làm tiếp vòng 4 thì vẫn ghi dòng này. Cột **Vòng** quá 3 mà thiếu dòng đó thì
script kiểm báo FAIL ở cổng duyệt: vòng thứ 4 không được chạy khi người dùng chưa chọn.

## 11. Câu hỏi treo ở Bước 2

Bảng có 5 cột: Mã, Vấn đề / Câu hỏi, Phát sinh từ đâu, Chặng giải quyết dự kiến, **Trạng thái**.
Trạng thái là `Mở`, hoặc `Đã giải quyết — <ở đâu>`
(ví dụ `Đã giải quyết — domains/LEDGER.md: BALANCE_HOLD, INV-LEDGER-02`), hoặc `Hoãn — <lý do>` khi
người dùng chọn để phiên bản sau (`foundations.md` mục 2).
- Câu dự kiến giải quyết ở Bước 2 phải được đóng trước cổng duyệt cuối bước, hoặc dời sang bước
  khác (sửa cột Chặng, nói lý do khi trình duyệt).
- Mọi câu hỏi kỹ thuật lọc qua van (mục 10) ghi `Bước 3 — Kiến trúc tổng thể` hoặc
  `Bước 4 — Thiết kế chi tiết (Chặng 3 Entity)`, cột Phát sinh ghi vùng và sơ đồ.
- Câu thuộc hai bước (`Bước 2 (…); Bước 4 (…)`): giải quyết phần của Bước 2, đóng dòng với
  `Đã giải quyết — <ở đâu>; phần còn lại: OQ-xx`, và ghi phần còn lại thành dòng mới `OQ-xx` cho bước
  sau, cột Phát sinh trỏ về mã cũ.
- Câu hỏi kỹ thuật mới trùng một dòng đã có: sửa dòng đó (bổ sung nội dung, chỉnh cột Chặng) thay vì
  thêm dòng mới.
- Không xóa dòng đã giải quyết; mã không dùng lại.

## 12. Rào chắn cứng

Trong Bước 2, **không được**:
- chọn công nghệ hay kiến trúc triển khai (Monolith/Microservices, CSDL, hàng đợi, giao thức API),
  vẽ `C4Container`, chia làn theo tầng kỹ thuật;
- đưa thực thể Nhóm 3, khóa hay kiểu cột vật lý vào `erDiagram` Chặng 2;
- làm Use Case hay văn bản đặc tả dài;
- sửa `01-context.md` hay đổi nghĩa dòng Tầng 1 (chỉ thêm ghi chú trỏ tới);
- viết hoặc sửa mã nguồn ứng dụng;
- vượt điểm duyệt bản đồ vùng hay cổng duyệt cuối bước.

Người dùng tự kéo sang các chủ đề trên thì ghi Câu hỏi treo, nói ngắn sẽ bàn ở bước nào, rồi quay lại.

## 13. Checklist 10 tiêu chí, script kiểm & script render

Chạy **ở gốc dự án** (thay `<skill>` bằng đường dẫn thư mục của skill):

```
python "<skill>/scripts/check_step2.py" docs/design              # trong lúc làm
python "<skill>/scripts/check_step2.py" docs/design --map-gate   # sau khi đặt bản đồ vùng "Chờ duyệt"
python "<skill>/scripts/check_step2.py" docs/design --gate       # sau khi đặt Bước 2 "Chờ duyệt"
python "<skill>/scripts/render_check.py" docs/design --only 02-domains.md --only "domains/*" --serve 0
```

Script render ở Bước 2 chỉ kiểm sơ đồ của Bước 2 (`--only`); sơ đồ của Bước 1 đã duyệt, không sửa.
Chạy nền rồi đợi script in dòng `Mở http://127.0.0.1:…`, và mở đúng địa chỉ trên dòng đó. Không có
công cụ trình duyệt thì thay `--serve 0` bằng `--headless` (`step-1-context.md` mục 9).

Cách đọc kết quả và cách dùng script render: như `step-1-context.md` mục 9. Script kiểm chặt dần
theo tiến độ:
- vùng `Chưa làm` chỉ bị kiểm cú pháp và vết;
- vùng `Đang làm` thiếu phần bắt buộc thì WARN, nhưng chỉ khi đã tới nhịp cần phần đó
  (`erDiagram` từ Nhịp 1; lưu đồ, vòng đời từ Nhịp 2; Từ điển Vùng, bất biến ở Nhịp 3);
- vùng `Đã khóa`, `Chờ xác nhận khóa`, hoặc khi chạy `--gate`: FAIL.

Ở `--map-gate`, tiêu chí chưa áp dụng được in `[ — ]`. `PASS` chỉ nói phần script kiểm được; phần
"Claude tự xét" phải tự đánh giá và trình riêng.

| # | Tiêu chí | Script kiểm | Claude tự xét |
| :--- | :--- | :--- | :--- |
| 1 | Đủ 1A (mỗi thực thể đúng 1 vùng, không mũi tên), 1B (vùng thu gọn, không vòng phụ thuộc ngoài ý muốn), Hồ sơ Vùng | Ba phần khớp nhau về mã, tên, vai trò; hình trụ; từng vòng phụ thuộc chưa xác nhận (WARN); mỗi tác nhân, hệ thống ngoài của Bước 1 có vùng nhận (FAIL khi `--gate`) | Ranh giới theo 5 nguyên tắc, đã qua 4 bẫy |
| 2 | Không Use Case; độ sâu khớp vai trò | Tiêu đề Use Case (WARN); vùng `Core` thiếu lưu đồ và vòng đời (WARN) | Vùng `Generic` không bị phân tích thừa |
| 3 | `erDiagram` Chặng 2 chỉ kiểu logic, có `Nhóm 1:`/`Nhóm 2:`, không Nhóm 3 hay khóa, kiểu vật lý | Kiểu, tiền tố, tên Nhóm 3, `PK/FK/UK`, cột kỹ thuật, cú pháp quan hệ | Thực thể Nhóm 2 thật sự lộ ra từ hành vi |
| 4 | Thực thể ngoài vùng mang `_REF`, đúng 1 thuộc tính định danh | Số thuộc tính, vùng chủ ghi trong chú thích, thực thể gốc có ở vùng chủ, thực thể vùng khác thiếu `_REF` | — |
| 5 | Lưu đồ chia làn theo tác nhân/vùng, 7–15 nút, không bung vùng bạn | Làn kỹ thuật (FAIL), làn lạ, số nút, nhánh hình thoi thiếu nhãn, nút bỏ lửng, làn vùng khác bị bung (WARN) | Quy trình qua bộ lọc; nhãn hành động là động từ + danh từ chuẩn |
| 6 | Vòng đời: 1 sơ đồ = 1 thực thể, đã rà 3 câu ép biên, khớp `enum status` | Thực thể của sơ đồ, khớp trạng thái hai chiều, nhãn rỗng, trạng thái cụt, `enum status` ≥3 giá trị chưa có vòng đời | Đã hỏi hủy ngang, quá hạn, thất bại cho từng trạng thái chờ |
| 7 | `Entity ⊂ Từ điển`; mọi thực thể Bước 1 bị thay có vết | Đối chiếu ER ↔ Tầng 1/Tầng 2, Phân loại khớp tiền tố Nhóm, ghi chú trỏ tới ở Tầng 1, thuật ngữ trùng | Định nghĩa gắn ngữ cảnh vùng |
| 8 | Vùng `Core`/`Supporting` có Bảng Bất biến | Có bảng, mã đúng dạng và không trùng, ô không rỗng, thực thể và thuật ngữ trong phát biểu có thật (WARN) | Phát biểu kiểm được, không mâu thuẫn với sơ đồ |
| 9 | Mọi vùng Zero-Delta; thay đổi chủ quyền/kênh đã đồng bộ lên 1A/1B | Mục tiến độ (đủ vùng, `Đã khóa`, việc dở rỗng, số vòng); 1A khớp thực thể Nhóm 1 trên các `erDiagram`; làn vùng khác trên lưu đồ có mũi tên tương ứng trên 1B | Đã hỏi người dùng trước khi mở kênh mới trên 1B |
| 10 | Câu hỏi kỹ thuật đã lọc vào Câu hỏi treo cho Bước 3–4 | Bảng 5 cột hợp lệ; câu dự kiến ở Bước 2 còn `Mở` (FAIL khi `--gate`); từ khóa công nghệ trong tài liệu vùng (WARN) | Rà lại cuộc trao đổi: còn câu kỹ thuật nào chưa ghi |

Script còn báo `[Giả định]` còn sót, `(Claude đề xuất)` (INFO), chỗ trống `{{...}}` của mẫu, mã
`DT-…` trên hình thoi chưa có bảng, và trạng thái trong `README.md`.

## 14. Ví dụ đầy đủ

`assets/examples/banking/` là bộ tài liệu đã qua cả 4 bước (hệ thống Thanh toán & Sổ cái):
bốn vùng `LEDGER`, `PAYMENT` (Core), `PROFILE`, `RECON` (Supporting), qua hết script kiểm. Xem
`02-domains.md` và `domains/*.md` để biết mức chi tiết mong muốn. Không chép nội dung nghiệp vụ
của ví dụ sang dự án khác.

`assets/examples/book-club/` là ví dụ **hạng Gọn** (sổ mượn sách câu lạc bộ: một tác nhân, một vùng, 2 bảng, SQLite, không có giao dịch nhạy cảm): bản đồ vùng `Không áp dụng`, 3.1 xác nhận một cấu hình, Bước 3 và 4 chung một cổng, các mục Bước 4 không cần thì ghi `Không áp dụng`.
