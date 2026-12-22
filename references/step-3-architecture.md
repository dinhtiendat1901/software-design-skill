# Bước 3 — Kiến trúc tổng thể (HLD)

## Mục lục
1. Mục tiêu và phạm vi
2. Đầu ra và nơi đặt
3. Trình tự chạy Bước 3
4. Bước 3.1 — Phong cách kiến trúc và khối thực thi (Mục 2)
5. Bước 3.2 — Lưu trữ và cô lập dữ liệu (Mục 3)
6. Bước 3.3 — Giao tiếp, chịu lỗi và mầm Nhóm 3 (Mục 4)
7. Quy chuẩn sơ đồ `C4Container`
8. Quy chuẩn bảng Cư trú theo vùng
9. Quy chuẩn ma trận Giao tiếp
10. Quy chuẩn bảng ADR (Mục 7)
11. Câu hỏi treo ở Bước 3
12. Rào chắn cứng
13. Checklist 8 tiêu chí, script kiểm & script render
14. Ví dụ đầy đủ

---

## 1. Mục tiêu và phạm vi

Bước 1 và Bước 2 ở **không gian bài toán**, độc lập công nghệ. Bước 3 sang **không gian giải pháp**
ở tầm vĩ mô: các vùng nghiệp vụ và bất biến của Bước 2 chạy trong khối thực thi (container) nào,
lưu dữ liệu bằng gì, cô lập ra sao, nói chuyện với nhau qua giao thức nào, chịu lỗi và giữ nhất quán
theo mẫu hình nào.

Bước 3 chỉ làm 4 hạng mục (đánh số theo HLD truyền thống): **Mục 2** phong cách kiến trúc và khối
thực thi, **Mục 3** lưu trữ và cô lập dữ liệu, **Mục 4** giao tiếp và chịu lỗi, **Mục 7** hồ sơ
quyết định kiến trúc (ADR). **Không làm** tài liệu NFR văn xuôi (lý do chất lượng nằm trong ADR),
tài liệu quy ước kỹ thuật xuyên suốt (logging, định dạng lỗi, auth chi tiết), sơ đồ hạ tầng mạng
`C4Deployment`. Số Mục chỉ để đối chiếu với HLD truyền thống; khi nói với người dùng, gọi bằng lời
thường (khối chạy, lưu trữ, giao tiếp, nhật ký quyết định).

`erDiagram` **giữ nguyên Chặng 2** suốt Bước 3: không thêm kiểu cột vật lý, khóa, hay thực thể
Nhóm 3. Bước 3 chỉ chốt ba điều bao ngoài để Bước 4 vật lý hóa: mỗi cụm thực thể của vùng ở kho
nào, schema nào; khối `_REF` không có khóa ngoại xuyên vùng; mẫu hình nào sẽ sinh thực thể Nhóm 3
("mầm Nhóm 3").

## 2. Đầu ra và nơi đặt

| # | Thành phần | Nơi đặt | Bắt buộc |
| :--- | :--- | :--- | :--- |
| 1 | Sơ đồ khối thực thi `C4Container` | `03-architecture.md` | 1 sơ đồ cho cả hệ thống (hạng Mở rộng từ 8 container ứng dụng: 1 sơ đồ mỗi hệ thống con, mục 7) |
| 2 | Bảng Cư trú & cô lập dữ liệu theo vùng | `03-architecture.md` | 1 bảng, mỗi vùng một dòng |
| 3 | Ma trận Giao tiếp, chịu lỗi & mầm Nhóm 3 | `03-architecture.md` | 1 bảng |
| 4 | Bảng ADR | `adr.md` | 1 bảng, ghi cuốn chiếu từ 3.1 tới 3.3 |
| 5 | Câu hỏi treo cập nhật | `open-questions.md` | Đóng câu kiến trúc đã giải; bàn giao việc vật lý hóa cho Bước 4 |

`adr.md` là file **dùng chung** như `glossary.md`: Bước 4 ghi tiếp vào cùng bảng.
Mẫu: `assets/templates/step-3/` — `03-architecture.md`, `adr.md`,
`README-progress.md` (mục tiến độ chèn vào `README.md`). Mẫu `adr.md` chỉ có dòng tiêu đề: mỗi
quyết định thêm một dòng khi chốt.

## 3. Trình tự chạy Bước 3

```mermaid
flowchart TD
    IN(["Bước 2 đã duyệt"])
    A1["3.1: hỏi trục neo, trình bảng đánh đổi phương án"]
    Q1{"Người dùng chọn phương án?"}
    A2["3.2: suy ra cấu hình lưu trữ, cô lập theo vùng"]
    Q2{"Xác nhận nhanh lưu trữ?"}
    A3["3.3: phân kênh, mẫu hình chịu lỗi, mầm Nhóm 3"]
    Q3{"Xác nhận ma trận giao tiếp?"}
    A4["3.4: hợp nhất sơ đồ, rà ADR"]
    GATE(["Cổng duyệt cuối Bước 3"])
    IN --> A1 --> Q1
    Q1 -- "Chọn" --> A2 --> Q2
    Q2 -- "Đồng ý hoặc đổi tên hệ quản trị" --> A3 --> Q3
    Q3 -- "Đồng ý" --> A4 --> GATE
    Q3 -- "Thêm tiến trình dùng chung CSDL" --> A3
    Q3 -- "Tách dịch vụ có CSDL riêng" --> A1
```

**a. Vào bước.** Chỉ bắt đầu khi Bước 2 `Đã duyệt`. Mở đầu theo `foundations.md` mục 3.0 (nói rõ có
một điểm chọn bắt buộc ở 3.1 và cổng duyệt cuối bước). Đọc `01-context.md`, `02-domains.md`, các file
vùng (`erDiagram`, Bảng Bất biến), `adr.md` nếu đã có, `open-questions.md`. Rồi:
- đặt Bước 3 `Đang làm`, điền cột Tài liệu `[Kiến trúc](03-architecture.md) · [ADR](adr.md)`, chèn
  mục "Tiến độ Bước 3" từ `README-progress.md` (từ dòng tiêu đề trở xuống, không chép khối chú thích);
- tạo `03-architecture.md` và `adr.md` từ mẫu. Chỗ trống `{{…}}` ở mục của bước con chưa làm cứ để
  nguyên, script không báo. Bắt đầu bước con nào thì điền hay xóa chỗ trống của mục đó (Phương án
  đang cân nhắc và sơ đồ: 3.1; Cư trú: 3.2; Ma trận: 3.3).

**Ngưỡng dựng nháp.** Dựng nháp bảng đánh đổi ngay khi vào bước, sau khi đã suy ra những trục neo có
sẵn trong tài liệu; ô nào phụ thuộc một trục chưa biết thì gắn `[Giả định]`. Trong khối `C4Container`
chỉ chép `Person` và `System_Ext` của `01-context.md`; container, `Rel` và `UpdateRelStyle` mẫu giữ
nguyên (script bỏ qua dòng còn chỗ trống). Container và `Rel` điền ở 3.1 Phần 3 sau khi người dùng
chọn; `ContainerDb` điền ở 3.2. Vẽ sẵn container của phương án khuyến nghị trước lúc chọn là chọn ngầm.

**b. Ba điểm dừng giữa bước.** Mỗi điểm là **một câu hỏi lựa
chọn**, quyết định ghi ngay vào `adr.md`; không ghi nhật ký cổng duyệt, không bỏ nhãn
`(Claude đề xuất)`:
- **3.1 — điểm chọn bắt buộc.** Sau bảng đánh đổi phải dừng để người dùng chọn phương án. **Không
  bao giờ** tự chọn ngầm một phương án rồi chạy tiếp sang 3.2, kể cả khi người dùng từng giao quyền ở
  bước khác. Người dùng nói "bạn chọn đi" thì nêu lại phương án khuyến nghị và hỏi xác nhận một lần.
  Người dùng xác nhận thì coi là người dùng chọn: không gắn `(Claude đề xuất)`; ghi "người dùng giao
  quyền rồi xác nhận" vào ô Lý do của ADR. Luật này chỉ áp cho phương án kiến trúc; giao quyền ở câu
  ngăn xếp công nghệ thì theo luật giao quyền chung (`foundations.md` mục 3.5).
- **3.2 — xác nhận nhanh** cấu hình lưu trữ đã tự suy ra.
- **3.3 — xác nhận** ma trận giao tiếp và mầm Nhóm 3.

**Nhãn ở Bước 3.** Bước 3 không lập Từ điển, nên chỗ chính của `[Giả định]` và `(Claude đề xuất)`
(`foundations.md` mục 3.6) chọn theo thứ tự: ô Quyết định của ADR → nếu chưa có ADR thì ô ma trận →
cuối cùng nhãn `Rel`. Trước khi có ADR đầu tiên, chỗ chính tạm là ô của bảng đánh đổi; khi ghi ADR thì
chuyển nhãn sang ô Quyết định.

Cập nhật mục tiến độ ngay khi trạng thái một bước con đổi. Mỗi bước con chỉ bắt đầu khi bước trước
đã `Đã chốt`.

**Theo hạng** (`foundations.md` mục 8). **Gọn**:
- 3.1 không bày bảng đánh đổi: đề xuất thẳng cấu hình gọn (một tiến trình, một CSDL — SQLite hay hệ quản
  trị người dùng đã có, cách xác thực nếu có) trong một câu xác nhận `Đồng ý` / `Cần tiến trình nền riêng` /
  khác. ADR 3.1 vẫn ghi, ô Phương án đã loại một vế (ví dụ "tách API và Worker: chưa có việc nền").
- 3.2 được chọn mức cô lập 1; một vùng thì không có luật biên `_REF`. Kho dữ liệu đã nằm trong cấu hình
  người dùng đồng ý ở 3.1 thì 3.2 **không hỏi lại**: ghi ADR 3.2 và đặt `Đã chốt`.
- 3.3 không có kênh nào thì ma trận ghi `Không áp dụng` (mục 9), ô ADR của 3.3 ghi `Không có ngã rẽ`, và
  **không hỏi câu xác nhận** của 3.3.
- **Không có cổng duyệt riêng cho Bước 3**: xong 3.4 thì đặt Bước 3 `Chờ duyệt`, ghi nhật ký `Xin duyệt`
  với cột Bước `3 (chung cổng với 4)`, rồi vào Bước 4 ngay; Bước 3 và 4 được duyệt cùng lúc ở cổng cuối
  Bước 4.
**Mở rộng** (từ 8 container ứng dụng): sơ đồ khối chia theo hệ thống con, mục 7, đoạn "Nhiều hệ thống
con". Hạng Mở rộng vì nhiều vùng mà ít container thì Bước 3 làm như hạng Chuẩn.

**c. Bước 3.4 và cổng duyệt cuối Bước 3.** 3.4 là bước hợp nhất, không hỏi người dùng:
1. `C4Container` có đủ container cuối cùng, đúng bố cục mục 7, script render sạch;
2. bảng Cư trú và ma trận khớp sơ đồ (tên container, kênh, hệ thống ngoài);
3. rà `adr.md`: mỗi điểm rẽ đã chốt có một dòng, đủ cột, ADR bị thay có `(Thay bởi ADR-xx)`;
4. script kiểm không còn FAIL.

Xong thì đặt 3.4 `Đã chốt`, rồi mới đặt Bước 3 `Chờ duyệt`: thủ tục `foundations.md` mục 4, chạy
script kiểm với `--gate`. Phần trình bày thêm: danh sách ADR (mỗi ADR một dòng), câu hỏi treo đã đóng,
việc bàn giao cho Bước 4. Duyệt xong thì gợi ý mở phiên mới cho Bước 4 (`foundations.md` mục 4.6).

**d. Phát hiện phải tách một vùng của Bước 2** (ví dụ hai nhóm thực thể trong một vùng có đặc tính
tải hay nhất quán đối lập): dừng và hỏi người dùng. Đồng ý thì **mở lại Bước 2** theo
`foundations.md` mục 2: ghi nhật ký `Mở lại` cho Bước 2, chỉ làm lại
vùng bị tách theo `step-2-domains.md`, qua lại cổng duyệt Bước 2, rồi quay về Bước 3 ở bước con đang
dở. Bước 3 không tự sửa tài liệu Bước 2.

**e. Tài liệu Bước 1 cần đổi** (tác nhân, hệ thống ngoài mới, hay tác nhân có sẵn nhận thêm việc): như `step-2-domains.md` mục 3, hỏi có
mở lại Bước 1 không.

**f. Quy tắc Bước 2 cần đổi** (ví dụ cách vận hành mới mâu thuẫn một tham số hay quy tắc đã duyệt):
không tự sửa tài liệu Bước 2. Ghi một Câu hỏi treo chặng `Bước 2 — …`, viết tài liệu Bước 3 trung lập
với điểm chưa chốt (không mô tả theo quy tắc mới), và ở cổng duyệt hỏi người dùng có mở lại Bước 2
không (thủ tục mục 3d). Họ để treo thì ghi vào cột Ghi chú của dòng nhật ký `Duyệt`. Script kiểm
`--gate` liệt kê câu treo còn `Mở` của bước đã duyệt.

**g. Yêu cầu mới lộ ra giữa Bước 3** (ví dụ "điều hành viên muốn màn hình ghế trống tự làm mới"):
1. tác nhân đã có nhận thêm việc → Câu hỏi treo chặng `Bước 1 — …`, hỏi ở cổng (như mục 3e);
2. vùng nhận trách nhiệm mới hay quy tắc mới → mục 3f; cần vùng mới hay tách vùng → mục 3d;
3. phần kiến trúc → Câu hỏi treo chặng `Bước 3`, có dòng ma trận `` `OQ-xx` ``, hỏi bằng câu lựa chọn:
   khối có sẵn phục vụ / bản đọc dựng sẵn / khối mới. Khối mới hay thêm module vào container có sẵn đi
   theo thủ tục "tách thêm khối giữa chừng" (mục 6). Đóng câu bằng ADR khi người dùng chọn.

**h. Tách phiên.** Sau khi chốt 3.1 hoặc 3.2, nếu phiên đã dài thì thêm một dòng gợi ý mở phiên mới.
Trước khi dừng giữa chừng, ghi câu đang chờ vào dòng `Đang chờ người dùng:` của mục tiến độ. Dữ kiện
người dùng nói sớm cho bước con sau (ví dụ đối tác hay gọi lại trễ, hạ tầng có sẵn, kênh nhận tệp) và
chỗ render còn chồng thì ghi vào dòng `Ghi chú cho bước con sau:` ngay dưới; xóa từng ý khi đã dùng.
Phiên mới đọc mục tiến độ và `adr.md` là biết đã chốt gì, rồi mở đầu như `foundations.md` mục 2. Tài
liệu viết theo bản skill cũ (thiếu dòng ghi chú, sơ đồ thiếu dòng thu lề) thì bổ sung khi chạm tới,
không cần hỏi.

**Thứ tự ưu tiên khi hỏi:** 3.1: trục neo (chỉ hỏi trục chưa suy ra được từ tài liệu) → chọn phương
án. 3.2: kho phụ trợ đang lưỡng lự (nếu có) → tên hệ quản trị theo hạ tầng sẵn có. 3.3: ngã rẽ thật
(hàng đợi trên CSDL hay broker riêng; Saga điều phối hay tự phát) → xác nhận ma trận.

## 4. Bước 3.1 — Phong cách kiến trúc và khối thực thi (Mục 2)

**Phần 1 — Bốn trục neo đánh đổi.** Suy ra từ tài liệu nếu được, chỉ hỏi phần còn thiếu:
1. **Khối lượng và nhịp chạy:** bao nhiêu giao dịch (lịch hẹn, đơn…) mỗi ngày; có việc nền theo lô
   nào (đối soát cuối kỳ, xử lý tệp, báo cáo, gửi nhắc theo đợt), chạy lúc nào. Đây là phần sự thật;
   có nên tách tiến trình nền khỏi luồng trực tuyến hay không là quyết định nằm trong bảng đánh đổi.
2. **Ngân sách vận hành:** ưu tiên ít tiến trình, dễ kiểm soát và kiểm thử, hay chấp nhận chi phí
   phân tán để mở rộng độc lập từng phần?
3. **Cô lập sự cố:** đối tác nào hay chậm, hay lỗi (phần sự thật), và có cần tách để không kéo sập
   vùng lõi (phần lựa chọn)? Hỏi gộp thành một câu lựa chọn, kèm ô khác để người dùng kể tên đối tác.
4. **Ngăn xếp công nghệ:** người dùng đã chọn ngôn ngữ, framework cho giao diện, API, worker chưa?

Trục 1 và phần đầu trục 3 là câu hỏi thu thập sự thật; trục 4 cũng vậy nếu doanh nghiệp đã có chuẩn
công nghệ. Trục 2 và phần sau trục 3 là câu hỏi lựa chọn thiết kế (có khuyến nghị). Mỗi lượt tối đa 3 câu (`foundations.md` mục 3.2): thiếu
cả 4 trục thì hỏi 3 trục ảnh hưởng nhất, mỗi trục **một câu** về điều ảnh hưởng nhất tới việc chọn
phương án; trục còn lại và các chi tiết chưa hỏi gắn `[Giả định]` vào bảng đánh đổi và hỏi xác nhận
cùng câu chọn phương án.

**Phần 2 — Bảng đánh đổi và điểm chọn bắt buộc.**
- **Chống vống kiến trúc:** người dùng chưa nêu yêu cầu tải phân tán cực đoan thì luôn đặt một
  phương án tinh gọn (Modular Monolith, hoặc API + Worker nền) làm mốc, đối chiếu với phương án phân
  tán (Microservices, hay **lai**: vài vùng tách thành dịch vụ riêng có CSDL riêng, phần còn lại giữ
  một khối). Không mặc định xé nhỏ thành nhiều dịch vụ.
- Ghi **bảng đánh đổi** 2–3 phương án vào mục "Phương án đang cân nhắc" của `03-architecture.md` để
  người dùng mở xem: cột Phương án, Các container, Lợi thế nhận được, Cái giá phải chấp nhận, Bối cảnh
  phù hợp.
- Hỏi bằng câu hỏi lựa chọn: mỗi phương án một lựa chọn (khuyến nghị đặt đầu), người dùng có thể ghi
  phương án lai vào ô khác. Kèm câu chọn ngăn xếp công nghệ nếu trục 4 chưa rõ.
- **Người dùng đề nghị lai hay tách thêm ngay ở điểm chọn** (ví dụ "tách riêng phần bán online cho mùa
  cao điểm"): (1) xác định tách theo vùng hay theo kênh, theo tải; (2) kiểm có xé ngang bất biến tức
  thời không (Phần 3 ý 2): tách theo kênh mà các kênh cùng ghi một dữ liệu (cùng một ghế, cùng một tài
  khoản) thì dịch vụ có CSDL riêng sẽ xé bất biến, nói rõ điều đó; (3) đưa vào bảng ba lựa chọn giữ
  nguyên / thêm tiến trình dùng chung CSDL / tách dịch vụ có CSDL riêng, bỏ phương án ít liên quan để
  bảng vẫn 2–3 dòng; (4) hỏi lại điểm chọn.

**Phần 3 — Sau khi người dùng chọn.**
1. **Gộp nhiều vùng vào một tiến trình** thì mỗi vùng vẫn là một **module có biên riêng**: chỉ gọi
   nhau qua cổng công khai của module, cấm chạm lớp nội bộ hay bảng của module khác.
2. **Không xé ngang bất biến tức thời:** phương án mà đặt hai thực thể cùng chịu một bất biến tức
   thời (`INV-*` của Bước 2) vào hai dịch vụ mạng khác nhau thì phải cảnh báo rõ hệ quả mất giao dịch
   ACID cục bộ trước khi chốt. Một vùng chạy trên cả API và Worker thì không sao.
3. Thay mục "Phương án đang cân nhắc" bằng danh sách container đã chốt (bảng đánh đổi đi vào ADR),
   và điền container vào khối `C4Container`. Tên container đặt theo ngôn ngữ người dùng (ví dụ "Tiến
   trình nền"). Người dùng đổi tên container thì sửa mọi chỗ theo `foundations.md` mục 3.7, kể cả chữ
   trong các dòng ADR (đổi tên không phải đổi quyết định); tên phong cách kiến trúc giữ nguyên.
4. **Ghi ADR (Bước 3.1):** phong cách, danh sách container, ngăn xếp công nghệ, các phương án bị loại,
   và lý do (gồm câu trả lời 4 trục neo). Hệ thống có đăng nhập thì ADR này ghi thêm **cách xác thực của
   từng kênh vào** ở mức một vế (ví dụ "mật khẩu một người dùng, phiên cookie"; "SSO của công ty"). Xác
   thực, phân quyền không phải vùng nghiệp vụ (Bước 2 không lập vùng cho nó); chi tiết token, định dạng
   header để Bước 4 (hợp đồng và mã lỗi `TECH_UNAUTHENTICATED`, `TECH_FORBIDDEN`).
5. Đặt 3.1 `Đã chốt` trong mục tiến độ.

## 5. Bước 3.2 — Lưu trữ và cô lập dữ liệu (Mục 3)

Phần lớn biến số đã bị khóa bởi Bước 2 và 3.1, nên **tự suy ra một cấu hình** thay vì bày nhiều
phương án:
1. **Kho gốc:** thực thể có quan hệ chặt và bất biến tức thời (tiền, đơn hàng, lịch hẹn) → CSDL quan
   hệ (PostgreSQL, MySQL…). Kho gốc giữ thực thể Chặng 2.
2. **Kho phụ trợ chỉ khi có lý do:** chỉ thêm Redis (cache, khóa), Object Storage (tệp), Search Engine
   khi chỉ ra được bài toán cụ thể từ Bước 2 hay Câu hỏi treo mà kho gốc xử lý kém. Kho phụ trợ chỉ
   giữ **dữ liệu dựng lại được**: bản dẫn xuất, cache, khóa có hạn. Thực thể Chặng 2, kể cả thực thể
   tạm như giữ chỗ, luôn có bản gốc ở kho gốc. Lý do "đã có sẵn" hay "dùng chung với ứng dụng khác"
   không phải bài toán: nêu đánh đổi một lần rồi để người dùng chọn; dùng chung hạ tầng với hệ thống
   khác thì ghi cách tách (instance riêng, tiền tố khóa) ở cột Ràng buộc của ADR. Mỗi kho phụ trợ có
   ADR riêng.
3. **Mức cô lập theo phong cách 3.1:**
   - Modular Monolith hay API + Worker nền → **mức 2**: một cụm CSDL, mỗi vùng một schema riêng (hạ
     xuống mức 1 — chung schema, tiền tố bảng — chỉ khi MVP rất nhỏ hay hệ quản trị không tách được
     schema hay database, như SQLite). Chọn mức 1 thì ô Quyết định của ADR 3.2 ghi rõ "mức cô lập 1, chung
     schema", và cột Lưu trữ của mọi vùng ghi cùng một tên schema (SQLite: `Schema \`main\``); script kiểm
     dựa vào hai chỗ này. Với MySQL hay MariaDB, "schema"
     chính là "database": mỗi vùng một database trên cùng máy chủ vẫn là mức 2; mô tả `ContainerDb`
     ghi `Schema: …` hay `Database: …` đều được;
   - Microservices hay lai → **mức 3** cho các dịch vụ tách riêng: mỗi dịch vụ một cụm CSDL riêng,
     tránh "monolith phân tán". Thêm một tiến trình dùng chung CSDL (ví dụ Worker thứ hai) không phải
     lai, vẫn mức 2.
4. **Luật biên dữ liệu (cứng, khi có từ 2 vùng tham chiếu nhau):** khối `_REF` chỉ giữ cột định danh
   tham chiếu; **cấm khóa ngoại xuyên schema hay vùng**, **cấm `JOIN` hay ghi thẳng vào bảng của vùng khác**, kể cả khi chung một cụm.
5. **Xác nhận nhanh:** ghi cấu hình vào bảng Cư trú (mục 8), rồi hỏi một câu: `Đồng ý` / `Đổi hệ
   quản trị` (ghi tên vào ô khác). Có vùng xám về kho phụ trợ thì thêm một câu đánh đổi hẹp, 2 lựa chọn.
   Người dùng đổi hệ quản trị thì kiểm hệ mới còn giữ được mức cô lập và bất biến tức thời không. Lý
   do dựa trên hiểu nhầm (ví dụ "dùng cùng loại với phần mềm có sẵn", trong khi hệ thống mới không
   được chạm CSDL của hệ thống ngoài) thì nêu đánh đổi một lần, rồi để người dùng chọn.
6. **Ghi ADR (Bước 3.2):** kho gốc, mức cô lập, kho phụ trợ (nếu có), luật biên dữ liệu ở cột Ràng buộc
   xuống Bước 4. Đặt 3.2 `Đã chốt`.

## 6. Bước 3.3 — Giao tiếp, chịu lỗi và mầm Nhóm 3 (Mục 4)

**Phân kênh theo 3 cấp ranh giới.** Đi qua mọi kênh của sơ đồ 1B, mọi tương tác với hệ thống ngoài
(nhãn `Rel` của Bước 1) và mọi Câu hỏi treo chặng Bước 3:
- **`In-Process`** — hai vùng chung một container: gọi qua cổng công khai của module bằng gói dữ liệu
  giá trị (DTO); cấm chạm lớp CSDL hay trạng thái nội bộ của module kia. Một vùng chạy trên nhiều
  container thì xét **từng container chạy vùng nguồn**: container nào không có vùng đích thì lời gọi
  từ đó là `Inter-Container`, hoặc thêm module (đọc) của vùng đích vào container đó (bổ sung ngược 3.1).
  Ô Cấp ranh giới khi đó ghi rõ lời gọi xảy ra ở đâu: `In-Process — trong Core API`.
- **`Inter-Container`** — khác container: **đồng bộ** (REST/HTTPS, gRPC) khi luồng Bước 2 cần kết quả
  ngay để rẽ nhánh; **bất đồng bộ** (Outbox, hàng đợi, hẹn giờ) cho bàn giao "nhất quán sau", xử lý
  lô, quét hết hạn.
- **`External`** — tới hệ thống ngoài: coi là kênh **không tin cậy**; ghi rõ timeout, thử lại có trần,
  trạng thái treo chờ tra soát khi mất kết nối, cách nhận kết quả (đồng bộ, hỏi vòng, webhook). Ghi
  loại cơ chế ("timeout ngắn, thử lại có trần"), **không ghi con số** trừ khi người dùng nêu: con số là
  tham số kỹ thuật, chốt ở Bước 4. Hệ thống mới phải gọi vào mạng nội bộ của đối tác hay chi nhánh
  (tích hợp ngược chiều) thì ghi điều đó ở cột Ràng buộc của ADR và bàn giao Bước 4; Bước 3 không vẽ
  sơ đồ mạng.

**Chống vống hạ tầng trung gian.** Với Monolith hay API + Worker nền và tải vừa phải, ưu tiên bảng
Outbox hay hàng đợi trên chính CSDL do Worker quét. Chỉ đề xuất broker riêng (Kafka, RabbitMQ, Redis
Streams) khi lưu lượng sự kiện lớn, cần phát tán cho nhiều bên, hoặc đang ở Microservices. Ngã rẽ thật
(hàng đợi trên CSDL hay broker; Saga điều phối hay tự phát) thì trình bảng đánh đổi gọn trong chat
(2 lựa chọn), các kênh còn lại tự hội tụ. Bảng không lưu vào tài liệu: quyết định và phương án bị loại
đi vào ADR ngay khi chốt.

**Người dùng muốn tách thêm khối giữa chừng** (ví dụ "tách phần gửi tin thành dịch vụ riêng cho an
toàn"):
1. Nói trước khối nào đã tách sẵn và nó đã giải quyết gì (ví dụ tiến trình nền riêng đã cô lập sự
   cố của đối tác khỏi luồng trực tuyến).
2. Hỏi bằng câu lựa chọn: giữ nguyên; thêm một tiến trình dùng chung CSDL; tách dịch vụ có CSDL riêng.
3. **Thêm tiến trình dùng chung CSDL** (thêm broker, API Gateway, Worker hay Scheduler, hay thêm một
   module, một cổng đọc vào container có sẵn cũng vậy) là **bổ sung ngược 3.1**: thêm container vào sơ đồ và bảng Cư trú, ở lại bước con đang làm. Ghi ADR
   mới: cột Bước là bước con đang làm, ô Điểm rẽ mở đầu bằng `Bổ sung ADR-xx:`; ADR cũ giữ nguyên,
   không ghi `(Thay bởi …)`. Mức cô lập vẫn là mức 2, không phải xác nhận lại 3.2.
4. **Tách dịch vụ có CSDL riêng** là đổi phong cách (sang lai): quay về 3.1 và hỏi lại điểm chọn; ADR
   mới thay ADR phong cách cũ (`(Thay bởi ADR-xx)`), rồi xác nhận lại 3.2 (dịch vụ tách ra lên mức 3).

**Giải Câu hỏi treo bằng mẫu hình** (Idempotent Receiver, khóa dòng hay khóa lạc quan, Scheduled
Sweeper, Transactional Outbox, Saga…). Mỗi mẫu hình cần bảng kỹ thuật thì ghi **mầm Nhóm 3** (ví dụ
`IDEMPOTENCY_RECORD`, `OUTBOX_EVENT`, `EXTERNAL_CALL_LOG`) kèm schema của vùng sẽ chứa nó, như một đơn
đặt hàng cho Bước 4. **Không vẽ** mầm vào `erDiagram` Chặng 2.

**Xác nhận:** ghi ma trận (mục 9), hỏi một câu xác nhận (có thể gộp với câu đánh đổi nếu có ngã rẽ).
**Ghi ADR (Bước 3.3)** cho mỗi ngã rẽ đã chọn. Không có kênh nào (một vùng, không hệ thống ngoài, không
câu treo giao tiếp) thì dưới tiêu đề ma trận ghi `Không áp dụng: <lý do>` (`foundations.md` mục 8) và ô ADR
của 3.3 ghi `Không có ngã rẽ: <lý do>`. Đặt 3.3 `Đã chốt`.

## 7. Quy chuẩn sơ đồ `C4Container`

- **Giữ biên ngoài của Bước 1:** mọi `Person` và `System_Ext` của `01-context.md`, cùng nhãn hiển thị
  (trùng cột Tên hiển thị của Từ điển). Mọi luồng từng nối vào hộp đen nay trỏ đúng vào container
  tiếp nhận; mỗi tác nhân và hệ thống ngoài có ít nhất một `Rel`.
- **Hệ thống trung tâm là `System_Boundary`**, bên trong là các container; không còn phần tử `System`.
- **Macro:** `Container(alias, "Tên", "Công nghệ", "Mô tả")` cho ứng dụng và worker;
  `ContainerDb(...)` cho CSDL và kho lưu trữ; `ContainerQueue(...)` cho broker riêng.
- **Mô tả liệt kê vùng và schema:** container chạy code của vùng ghi `Module: LEDGER, PAYMENT` trong
  mô tả (mã vùng của Bước 2); `ContainerDb` ghi `Schema: ledger, payment`. Nhờ vậy đối chiếu được với
  sơ đồ 1A. Kho phụ trợ không ghi `Schema:` mà nêu dữ liệu nó giữ và vùng dùng nó (`Khóa tạm giữ chỗ
  cho SALES; không giữ dữ liệu gốc`).
- **Chỉ vẽ kết nối qua biên tiến trình hay mạng.** Lời gọi `In-Process` không vẽ. Mọi `Rel` có tham số
  thứ 4 là giao thức (`JSON/HTTPS`, `SQL/TCP`, `HTTPS/mTLS`, `SFTP`…); không có mũi tên tự vòng.
- Nhãn `Rel` ngắn (2–6 từ), chi tiết để ở ma trận Giao tiếp.

**Bố cục chuẩn.** Mermaid tự xếp `C4Container` theo thứ tự khai báo, không cho kéo thả. Bố cục dưới
đây cùng khung với sơ đồ bối cảnh (`C4Context`) của Bước 1 (tác nhân hàng trên, hệ thống ở giữa, hệ thống ngoài hàng
dưới). Sơ đồ mẫu, mẫu tệp và ví dụ banking sạch ngay ở bề ngang màn 1280 và 3840 px; sơ đồ lớn (4 tác
nhân, 7 container, 3 hệ thống ngoài) thường cần thêm 2–4 lần dời nhãn theo ý 6:
1. **Dòng đầu khối** là `%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%`, rồi mới tới
   `C4Container`. Thiếu dòng này thì màn rộng 1280 px chỉ chứa 3 khối một hàng và hình đổi theo màn.
2. **Thứ tự khai báo:** mọi `Person` → `System_Boundary` → một `Boundary(bx, "Hệ thống bên ngoài",
   "Ngoài phạm vi")` gom mọi `System_Ext` → các `Rel` → các `UpdateRelStyle` → `UpdateLayoutConfig`.
   `Person` khai báo theo thứ tự cột của giao diện họ dùng: người dùng giao diện ở cột trái khai báo
   trước.
3. **Hai hàng trong khung hệ thống:** hàng trên là kho dữ liệu và giao diện; hàng dưới là các tiến
   trình (API, tiến trình nền). Trong mỗi hàng, đặt khối gần khối nó nối nhiều nhất. Hai ý muốn cùng
   một chỗ thì kho phụ trợ được đứng ngay trên tiến trình dùng nó, giao diện đứng cạnh. Tiến trình gọi
   nhiều hệ thống ngoài nhất đứng cuối hàng dưới. Trong khung hệ thống ngoài, hệ thống nhận nhiều mũi tên nhất khai báo trước.
4. `UpdateLayoutConfig($c4ShapeInRow="N", $c4BoundaryInRow="1")`. N là số khối hàng trên, nhưng không
   nhỏ hơn số `Person` và số `System_Ext`, và nằm trong khoảng 2–4. Hàng trên ít hơn N khối thì đưa
   lên một tiến trình **không** gọi ra hệ thống ngoài; hàng trên nhiều hơn 4 khối thì phần dư xuống
   hàng sau.
5. **Nhãn:** mọi `Rel` đi ra từ `Person`, và mọi `Rel` đi tới hay đi ra từ `System_Ext`, dùng
   `$offsetY="-40"` để nhãn không đè tiêu đề khung. Hai chiều giữa cùng một cặp (gọi đi rồi được gọi
   lại, như webhook báo kết quả) thì gộp thành **một** `Rel`, nhãn nêu cả hai việc ("Tạo thanh toán,
   nhận IPN"), chiều gọi lại ghi ở ma trận: hai `Rel` ngược chiều vẽ chồng lên một đường. Nhiều
   `Person` vào cùng một giao diện thì rút gọn nhãn và dời nhãn hai bên `$offsetX` khoảng ±50. Nhãn
   `Rel` trong một sơ đồ không trùng chữ nhau, để thông báo của script render chỉ đúng một mũi tên.
6. **Kiểm bằng script render** (mục 13), rồi sửa từng chỗ còn bị báo, mỗi lần một hai chỗ:
   - nhãn chồng nhau hay đè chữ: dời đúng nhãn đó theo hướng còn trống, `$offsetX` khi hai nhãn
     đứng cạnh nhau, `$offsetY` khi chúng chồng theo chiều dọc; bước 30–60, có khi tới 100 (nhỏ hơn 30
     thường không đủ);
     nhãn dài thì rút gọn;
   - mũi tên xuyên hộp: đổi chỗ hai khối cùng hàng, hay đổi thứ tự hệ thống ngoài.

   Mermaid đếm tiếp số khối từ khung hệ thống sang khung hệ thống ngoài: hàng cuối của khung hệ thống
   có k khối (k < N) thì hàng đầu khung ngoài chỉ chứa N − k hệ thống, phần còn lại xuống hàng dưới, và
   mũi tên tới chúng dễ xuyên qua hệ thống ở trên. Khi đó đặt tiến trình gọi chúng ở cuối hàng dưới,
   hay đổi thứ tự hệ thống ngoài. Sau khoảng 3 lần thử vẫn còn chồng thì chụp ảnh xem có đọc được
   không (chạy không giao diện thì `--headless --only 03-architecture.md --shots`, `step-1-context.md`
   mục 9), ghi chỗ còn lại vào dòng `Ghi chú cho bước con sau:` của mục tiến độ, và nêu ở cổng duyệt.
   Không viết script dò hàng loạt bố cục: thử thêm vài chục cách hiếm khi sạch hơn, mà tốn cả chục
   phút của người dùng. Chỗ chồng do quá đông thì giải bằng cách chia sơ đồ (đoạn dưới), không bằng
   dời nhãn.

**Biên ngoài đông (quá 4 tác nhân hay quá 3 hệ thống ngoài).** Một hàng chỉ chứa tối đa 4 khối, và
hàng có 4 hệ thống ngoài luôn có mũi tên cắt qua hộp hệ thống ngoài đầu hàng (`step-1-context.md`
mục 4). Vì vậy một sơ đồ không xếp sạch được 5 tác nhân hay 4 hệ thống ngoài. Gặp trường hợp này thì
chia sơ đồ khối **theo nhóm của biên ngoài** ngay từ đầu, không thử bố cục trước:
- Bước 1 đã tách sơ đồ bối cảnh (Bối cảnh 1, 2…): chia đúng theo các nhóm đó, người dùng đã đồng ý cách
  nhóm nên không hỏi lại; chỉ nói một câu rằng sơ đồ khối chia theo cùng cách.
- Bước 1 chưa tách: hỏi người dùng bằng câu lựa chọn như ở Bước 1 (khuyến nghị chia; vế kia là một
  sơ đồ chấp nhận vài chỗ chồng).

Mỗi sơ đồ, tiêu đề `## Sơ đồ khối thực thi — <nhóm>`, theo đủ bố cục chuẩn ở trên, nhưng chỉ vẽ tác
nhân và hệ thống ngoài của nhóm đó, các container chúng nối tới, và kho dữ liệu các container ấy dùng.
Container hay kho vẽ lại ở sơ đồ khác giữ **đúng alias, loại, nhãn, công nghệ**. Mỗi container ứng
dụng có trên ít nhất một sơ đồ; mỗi `Person`, `System_Ext` của Bước 1 cũng vậy. Script kiểm Bước 3
đọc các sơ đồ như một, giống cách chia theo hệ thống con.

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Container
    title Sơ đồ khối thực thi — Hệ thống X
    Person(actor1, "Vai trò A", "Mục đích dùng hệ thống")
    System_Boundary(b0, "Hệ thống X") {
        ContainerDb(db, "CSDL chính", "PostgreSQL", "Schema: domain_a, domain_b, domain_c")
        Container(web, "Ứng dụng web", "TypeScript, Web", "Giao diện cho Vai trò A")
        Container(worker, "Tiến trình nền", "Kotlin, Spring Boot", "Module: DOMAIN_C; quét hết hạn")
        Container(api, "Core API", "Kotlin, Spring Boot", "Module: DOMAIN_A, DOMAIN_B")
    }
    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(ext1, "Hệ thống ngoài 1", "Vai trò của nó")
    }
    Rel(actor1, web, "Thao tác nghiệp vụ", "HTTPS")
    Rel(web, api, "Gọi nghiệp vụ", "JSON/HTTPS")
    Rel(api, db, "Đọc ghi theo schema", "SQL/TCP")
    Rel(worker, db, "Quét Outbox, hết hạn", "SQL/TCP")
    Rel(worker, ext1, "Gửi yêu cầu", "HTTPS")
    UpdateRelStyle(actor1, web, $offsetY="-40")
    UpdateRelStyle(worker, ext1, $offsetY="-40")
    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="1")
```

**Nhiều hệ thống con (hạng Mở rộng, từ 8 container ứng dụng).** Một sơ đồ cho 8 container trở lên
render ra chữ nhỏ không đọc được. Chia container thành **hệ thống con**: mỗi hệ thống con là các container
cùng phục vụ một nhóm việc (thường ứng với một hay vài nhóm vùng của Bước 2), 3–7 container mỗi hệ thống
con. Mỗi hệ thống con một sơ đồ, tiêu đề `## Sơ đồ khối thực thi — hệ thống con <tên>`, theo đủ bố cục
chuẩn ở trên:
- `System_Boundary` đầu tiên mang tên hệ thống con, chứa container của nó và kho dữ liệu nó dùng.
- Container của hệ thống con khác mà sơ đồ này gọi tới: vẽ lại trong một `System_Boundary` thứ hai tên
  `Hệ thống con <tên kia>`, **giữ đúng alias, loại, nhãn, công nghệ** như ở sơ đồ gốc của nó. Khung này
  khai báo **sau cùng**, sau khung Hệ thống bên ngoài, để nằm dưới cùng: mũi tên ra hệ thống ngoài không
  cắt qua nó. Kho dữ liệu dùng chung vẽ lại y hệt, trong khung của hệ thống con đang vẽ.
- Chỉ vẽ `Person`, `System_Ext` và `Rel` chạm hệ thống con này. Mỗi `Person`, `System_Ext` của Bước 1
  phải có trên ít nhất một sơ đồ.

Bảng Cư trú và ma trận Giao tiếp có thể chia theo hệ thống con thành nhiều bảng **cùng dòng tiêu đề**,
mỗi bảng dưới một tiêu đề `###` tên hệ thống con. Script kiểm Bước 3 đọc các sơ đồ như một (phần tử vẽ
lại mà khai báo khác thì FAIL) và gộp các bảng cùng tiêu đề. Dưới 8 container ứng dụng thì vẽ một sơ đồ
(script báo WARN khi chia).

## 8. Quy chuẩn bảng Cư trú theo vùng

| Mã vùng | Vai trò | Container thực thi | Lưu trữ gốc & vách ngăn | Kho phụ trợ & ràng buộc biên |
| :--- | :--- | :--- | :--- | :--- |
| `LEDGER` | Core | Online Core API (module `LEDGER`) + Background Worker (quét `HOLD_TTL`) | CSDL chính → schema `ledger` | Không. `CUSTOMER_REF`, `TRANSFER_ORDER_REF` chỉ giữ định danh |

- **Mỗi vùng của Bước 2 một dòng**, mã vùng trùng Hồ sơ Vùng.
- Cột Container ghi đúng tên container trên sơ đồ; cột Lưu trữ ghi đúng tên `ContainerDb` và schema
  (hay cụm DB riêng ở mức 3).
- Ngay dưới bảng là một dòng cố định: `Luật biên dữ liệu: khối _REF chỉ giữ định danh tham chiếu; cấm
  khóa ngoại xuyên schema, cấm JOIN hay ghi thẳng vào bảng của vùng khác.`
- Không vùng nào có khối `_REF` (thường là dự án một vùng): bỏ dòng này và ADR về luật biên; script
  không đòi.
- Single-Writer của Bước 2 giữ nguyên: mỗi schema chỉ do module của vùng chủ ghi.

## 9. Quy chuẩn ma trận Giao tiếp

| Kênh / Bài toán | Cấp ranh giới & cơ chế | Mẫu hình chịu lỗi & nhất quán | Mầm Nhóm 3 & bàn giao Bước 4 |
| :--- | :--- | :--- | :--- |
| `PAYMENT → LEDGER` — phong tỏa, quyết toán | In-Process — cổng module `LEDGER` | Giao dịch ACID trong schema `ledger`, khóa dòng `ACCOUNT` khi xét số dư | Không; chữ ký hàm module ở Bước 4 |

- **Cột Kênh** mở đầu bằng một trong ba dạng, trong backtick:
  - kênh của sơ đồ 1B: `` `NGUỒN → ĐÍCH` `` (mã vùng, đúng chiều trên 1B);
  - tương tác với hệ thống ngoài: `` `MÃ_VÙNG → <Tên hệ thống ngoài>` `` (hay chiều ngược nếu hệ
    thống ngoài gọi vào);
  - Câu hỏi treo: `` `OQ-xx` ``.
  Sau đó là ` — ` và tóm tắt ngắn.
- **Cột Cấp ranh giới** bắt đầu bằng `In-Process`, `Inter-Container` hoặc `External`, rồi cơ chế.
  `In-Process` chỉ dùng được khi hai vùng chung một container trong bảng Cư trú.
- **Cột Mầm Nhóm 3** liệt kê tên `UPPER_SNAKE_CASE` kèm schema, hoặc `Không`.
- **Kênh `In-Process` ghi chung một giao dịch** xuyên hai schema (chỉ được khi hai schema nằm cùng một
  kho, và một bất biến tức thời cần cả hai): ghi rõ ở dòng ma trận và ghi ADR `3.3` nêu bất biến nào
  cần nó và hai schema. Bước 4 vẽ giao dịch đó theo ADR này; mặc định mỗi lời gọi cổng module là một giao dịch riêng.
- Mọi kênh 1B, mọi hệ thống ngoài, mọi Câu hỏi treo chặng Bước 3 về giao tiếp đều phải có dòng. Câu
  treo được trả lời bởi một dòng có sẵn thì ghi mã câu vào cột Kênh của dòng đó, sau phần tóm tắt
  (`` `PAYMENT → Mạng Liên ngân hàng` — gửi lệnh chuyển (`OQ-02`) ``), khỏi lặp dòng.
- **Cột Mầm Nhóm 3**: mỗi tên mầm phải có trong một Câu hỏi treo chặng Bước 4 còn `Mở` (mục 11).

## 10. Quy chuẩn bảng ADR (Mục 7)

`adr.md`, một bảng duy nhất, ghi **ngay tại điểm chốt**, không đợi cuối bước:

| Mã ADR | Bước | Điểm rẽ | Quyết định đã chốt | Phương án đã loại | Lý do & đánh đổi chấp nhận | Ràng buộc xuống Bước 4 & code |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |

- Mã `ADR-01`, `ADR-02`… tăng dần, không dùng lại. Cột Bước ghi bước con (`3.1`, `3.2`, `3.3`; Bước 4
  ghi tiếp `4.x`).
- ADR ghi cho ngã rẽ có phương án bị loại thật (người dùng chọn, hay Claude đề xuất khi được giao
  quyền). Mẫu hình hiển nhiên, không có lựa chọn thay thế đáng kể (bỏ qua thông báo trùng của cùng một
  giao dịch) chỉ ghi ở ma trận.
- Có ít nhất một ADR cho mỗi bước con 3.1, 3.2, 3.3; bước con không có ngã rẽ thật nào (thường là 3.3 của
  dự án một vùng, không hệ thống ngoài) thì ô ADR của nó trong mục tiến độ ghi `Không có ngã rẽ: <lý do>`
  thay cho mã ADR. Mỗi kho phụ trợ, broker, gateway có ADR chốt nó:
  tên công nghệ nằm ở ô Quyết định đã chốt. Tên chỉ nằm ở ô Phương án đã loại là trái ADR.
- **"Phương án đã loại" và "Ràng buộc xuống Bước 4" bắt buộc**: chúng là mỏ neo để phiên sau không gợi
  ý lại công nghệ đã bác bỏ, hay viết SQL xuyên schema. Không ghi `—` hay `Không`; thật sự không có
  thì nói rõ vì sao.
- Quyết định bị thay về sau: không xóa dòng cũ; ghi `(Thay bởi ADR-xx)` cuối ô Quyết định của dòng cũ,
  thêm dòng mới. Chỉ bổ sung một phần (thêm một tiến trình…): thêm dòng mới với ô Điểm rẽ mở đầu bằng
  `Bổ sung ADR-xx:`, dòng cũ giữ nguyên.

## 11. Câu hỏi treo ở Bước 3

- Câu chặng `Bước 3` về **giao tiếp, chịu lỗi** có dòng trong ma trận Giao tiếp (cột Kênh
  `` `OQ-xx` ``). Câu về **phong cách hay lưu trữ** (ví dụ "có tách dịch vụ theo chi nhánh không?")
  không cần dòng ma trận: nó được trả lời bằng ADR của 3.1 hay 3.2.
- Đóng câu **ngay ở bước con giải nó**, không đợi cổng duyệt: `Đã giải quyết — adr.md: ADR-xx` (ADR có
  trong bảng) hay `Đã giải quyết — 03-architecture.md: <kênh>` (`<kênh>` chép đúng đầu cột Kênh của
  một dòng ma trận, hay chính mã câu nếu câu có dòng riêng). Script kiểm chỗ trỏ tới có thật, nhưng
  không phân biệt câu giao tiếp với câu phong cách: câu giao tiếp phải có dòng ma trận là việc Claude tự
  xét. Câu chưa giải được ở Bước 3 thì dời bước kèm lý do; người dùng chọn để phiên bản sau thì
  `Hoãn — <lý do>` (`foundations.md` mục 2).
- Câu treo chặng Bước 1, Bước 2 đã được người dùng để treo ở cổng trước thì ở cổng Bước 3 chỉ nhắc một
  dòng; chỉ hỏi câu mới phát sinh trong Bước 3.
- Câu chặng `Bước 4` liên quan được ghi mẫu hình ở ma trận, nhưng vẫn để `Mở` cho Bước 4 làm chi tiết.
- **Bàn giao Bước 4:** thêm dòng chặng `Bước 4 — Thiết kế chi tiết (Chặng 3 Entity)` cho việc vật lý
  hóa mầm Nhóm 3 theo ma trận, cơ chế khóa đồng thời, hợp đồng hàm hay API nội bộ, và các luồng cần
  `sequenceDiagram`. Mỗi tên mầm trong ma trận phải có trong một câu như vậy (script `--gate` đối chiếu
  từng tên); câu chặng Bước 4 có sẵn từ Bước 2 không thay được dòng bàn giao này.

## 12. Rào chắn cứng

Trong Bước 3, **không được**:
- làm tài liệu của ba hạng mục đã bỏ: NFR văn xuôi, quy ước code dài, `C4Deployment` hay sơ đồ mạng;
- sửa `erDiagram` lên Chặng 3, vẽ thực thể Nhóm 3 vào `erDiagram`, hay tự sửa tài liệu Bước 2 (cần
  tách vùng thì mục 3d);
- phá Single-Writer của Bước 2: hai container hay module khác vùng cùng ghi một schema; khóa ngoại
  xuyên vùng;
- tự chọn phương án kiến trúc thay người dùng ở 3.1;
- viết hoặc sửa mã nguồn ứng dụng.

## 13. Checklist 8 tiêu chí, script kiểm & script render

Chạy **ở gốc dự án**:

```
python "<skill>/scripts/check_step3.py" docs/design             # trong lúc làm
python "<skill>/scripts/check_step3.py" docs/design --gate      # sau khi đặt Bước 3 "Chờ duyệt"
python "<skill>/scripts/render_check.py" docs/design --only 03-architecture.md --serve 0
```

Script kiểm chặt dần theo mục tiến độ: phần của một bước con chưa làm thì không bị báo (kể cả chỗ
trống mẫu), đang làm thì WARN, đã chốt (hay `--gate`) thì FAIL. Script cũng chạy lại script kiểm Bước
2: tài liệu Bước 2 phải vẫn đạt; WARN còn lại của Bước 2 hiện thành INFO. Cách đọc kết quả và dùng
script render: như `step-1-context.md` mục 9 (chạy nền, mở đúng địa chỉ trên dòng `Mở http://…`;
không có công cụ trình duyệt thì thay `--serve 0` bằng `--headless`).

| # | Tiêu chí | Script kiểm | Claude tự xét |
| :--- | :--- | :--- | :--- |
| 1 | Đã dừng ở 3.1 để người dùng chọn phong cách kiến trúc | 3.2 chỉ bắt đầu khi 3.1 đã chốt; có ADR bước 3.1 với phương án đã loại | Người dùng chọn trực tiếp, không phải Claude chọn ngầm |
| 2 | Mọi `Person`, `System_Ext` của Bước 1 có mặt và nối đúng giao thức trên `C4Container` | Đủ tác nhân, hệ thống ngoài (theo Tên hiển thị); mỗi cái có `Rel`; `Rel` có giao thức; không `System`, `Component`, mũi tên tự vòng | Mỗi luồng của Bước 1 trỏ đúng container tiếp nhận |
| 3 | Mọi vùng của 1A có container và vách ngăn lưu trữ; giữ Single-Writer | Bảng Cư trú đủ vùng; mọi tên container trong ô và tên `ContainerDb` khớp sơ đồ; mỗi mã vùng nằm trong `Module:` của một container; hai vùng không chung một schema | Module của vùng chỉ ghi schema của chính vùng đó |
| 4 | Luật cấm khóa ngoại, `JOIN`, ghi xuyên vùng cho `_REF` đã khóa | Có dòng "Luật biên dữ liệu" nhắc `_REF`; có ADR nhắc luật này | — |
| 5 | Mọi kênh 1B và câu hỏi kiến trúc trong Câu hỏi treo có cơ chế, mẫu hình, mầm Nhóm 3 | Đủ kênh 1B, hệ thống ngoài (dòng có Kênh `` `MÃ_VÙNG → <tên>` ``), câu chặng Bước 3 còn mở; cấp ranh giới hợp lệ; dòng tới hệ thống ngoài là `External`; `In-Process` khớp bảng Cư trú; câu đã đóng trỏ tới ADR hay kênh có thật | Mẫu hình hợp với bài toán |
| 6 | Không có kho phụ trợ, broker thừa | Mỗi Redis, Kafka, Search… trên sơ đồ có ADR chốt nó (ô Quyết định); chỉ nằm ở ô Phương án đã loại là FAIL | Lý do là bài toán cụ thể của Bước 2 hay Câu hỏi treo |
| 7 | ADR đủ 3.1–3.3, có cột Phương án đã loại và Ràng buộc xuống Bước 4 | Cột, mã không trùng, ô không trống (hai cột mỏ neo không ghi `—`, `Không`), đủ bước con | Lý do nêu đánh đổi thật |
| 8 | `erDiagram` vẫn Chặng 2; việc vật lý hóa đã bàn giao cho Bước 4 | Tài liệu Bước 2 vẫn qua script kiểm; mầm Nhóm 3 không nằm trên `erDiagram`; câu chặng Bước 3 đã đóng và có dòng bàn giao chặng Bước 4 (`--gate`); câu treo còn mở của bước đã duyệt được liệt kê (INFO) | — |

Script còn báo `[Giả định]` (WARN), `(Claude đề xuất)` (INFO; WARN nếu còn sót sau khi duyệt), chỗ
trống mẫu (khi bước con đang làm thì gộp một dòng mỗi mục), trạng thái Bước 2 phải đã duyệt, 3.4 phải
`Đã chốt` khi xin duyệt, khối `C4Deployment`.

## 14. Ví dụ đầy đủ

`assets/examples/banking/` đã qua cả 4 bước. Phần của Bước 3 là `03-architecture.md` (API + Worker nền, một cụm PostgreSQL
bốn schema) và `ADR-01` đến `ADR-05` trong `adr.md`. Không chép nội dung nghiệp vụ hay lựa chọn công nghệ của ví dụ sang
dự án khác: ở dự án thật, công nghệ do người dùng chọn.

`assets/examples/book-club/` là ví dụ **hạng Gọn** (sổ mượn sách câu lạc bộ: một tác nhân, một vùng, 2 bảng, SQLite, không có giao dịch nhạy cảm): bản đồ vùng `Không áp dụng`, 3.1 xác nhận một cấu hình, Bước 3 và 4 chung một cổng, các mục Bước 4 không cần thì ghi `Không áp dụng`.
