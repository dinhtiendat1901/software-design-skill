# Bước 3 — Những điểm Claude tự quyết theo khuyến nghị

Ngày 2026-12-19. Bạn giao: "Nếu có điều gì cần tôi quyết định, hãy lựa chọn theo khuyến nghị của
bạn." File này liệt kê mọi điểm mình đã tự chọn khi triển khai Bước 3 (đặc tả Gemini, tin #73) và
sửa sau hai lần chạy thử. Mỗi điểm ghi: **đã chọn**, *phương án khác*, và lý do.

Không liệt kê ở đây: 4 điểm bạn đã tự chốt trước khi triển khai (file `03-architecture.md` + `adr.md`
dùng chung; điểm dừng 3.1–3.3 là câu hỏi lựa chọn ghi ADR, chỉ cổng cuối là cổng duyệt; phải tách vùng
thì hỏi rồi mở lại Bước 2; triển khai đầy đủ với 2 lần chạy thử).

Commit: `3c591ab` (bản đầu), `b915738` (sau chạy thử 1), `ee9ba60` và `f39a890` (sau hai phần của
chạy thử 2).

**Nên xem lại trước tiên** (ảnh hưởng lớn nhất nếu bạn muốn khác): mục 6.1 (chạm vào Bước 1 đã duyệt),
6.2, 2.2, 5.1, 5.5, 9.2, 9.10.

---

## 1. Tổ chức tài liệu và tiến độ

1.1. **Bảng đánh đổi 3.1 ghi vào mục "Phương án đang cân nhắc" của `03-architecture.md`**, chọn xong
thì thay bằng danh sách container đã chốt; bảng đánh đổi đi vào ADR. *Khác:* chỉ trình trong chat.
Vì: người dùng mở file xem được bảng đầy đủ; phiên sau biết đang cân nhắc gì nếu dừng giữa chừng.

1.2. **Tiến độ Bước 3 ghi trong `README.md`**: bảng 4 dòng 3.1–3.4 (Bước con | Nội dung | Trạng thái |
ADR), trạng thái Chưa làm / Đang làm / Chờ người dùng chọn / Đã chốt, và dòng "Đang chờ người dùng".
*Khác:* không lưu tiến độ (Bước 3 ngắn hơn Bước 2). Vì: cùng cách với Bước 2; script dựa vào đây để
chặt dần, và phiên mới biết làm tiếp từ đâu.

1.3. **Bước 3 không lập Từ điển; Tầng 3 bắt đầu ở Bước 4.** Vì: đặc tả không giao từ điển cho Bước 3;
tên container, công nghệ đã nằm trên sơ đồ và ADR.

1.4. **Định nghĩa 3.4** (đặc tả chỉ ghi "hợp nhất C4Container, khóa sổ ADR") là bước không hỏi người
dùng, gồm 4 việc: sơ đồ đủ container và render sạch; bảng Cư trú, ma trận khớp sơ đồ; rà ADR đủ cột,
ADR bị thay có `(Thay bởi …)`; script kiểm hết FAIL. 3.4 phải `Đã chốt` trước khi đặt Bước 3
`Chờ duyệt` (script `--gate` FAIL nếu chưa). Vì: chạy thử 1 không biết "khóa sổ" là gì.

1.5. **Ngưỡng dựng nháp:** trước khi người dùng chọn ở 3.1 chỉ nháp bảng đánh đổi (ô phụ thuộc trục
chưa biết gắn `[Giả định]`); khối `C4Container` chỉ chép `Person`, `System_Ext` của Bước 1; container
điền sau khi chọn. *Khác:* vẽ sẵn container của phương án khuyến nghị. Vì: vẽ sẵn là chọn ngầm, trái
điểm dừng bắt buộc.

1.6. **Chỗ trống `{{…}}` của mẫu theo luật chặt dần**, tính theo mục chứa nó (Phương án, sơ đồ: 3.1;
Cư trú: 3.2; Ma trận: 3.3); mẫu `adr.md` chỉ có dòng tiêu đề. *Khác:* mọi bảng trong mẫu chỉ có tiêu
đề. Vì: chạy thử 1 vừa tạo file đã gặp 36 FAIL; giữ dòng mẫu vẫn có gợi ý định dạng.

1.7. **Số Mục (2, 3, 4, 7) chỉ để đối chiếu với HLD truyền thống**; khi nói với người dùng thì dùng lời
thường. Vì: chạy thử 1 thấy "Mục 2, 3, 4" vô nghĩa với chủ doanh nghiệp.

## 2. Bước 3.1 — phong cách kiến trúc

2.1. **Trục 1 đổi thành "Khối lượng và nhịp chạy"** — phần sự thật (bao nhiêu giao dịch mỗi ngày, có
việc lô nào); việc có tách tiến trình hay không chuyển vào bảng đánh đổi. Thiếu cả 4 trục thì hỏi 3
trục ảnh hưởng nhất, trục còn lại gắn `[Giả định]`. *Khác:* giữ nguyên chữ của đặc tả và hỏi đủ 4.
Vì: luật nền cho tối đa 3 câu mỗi lượt; câu về tải là câu sự thật, không gắn khuyến nghị được.

2.2. **Người dùng giao quyền ở 3.1** ("bạn chọn đi"): nêu lại khuyến nghị và hỏi xác nhận một lần;
xác nhận thì coi là người dùng chọn, không gắn `(Claude đề xuất)`, ghi việc giao quyền vào ô Lý do
của ADR. *Khác:* áp luật giao quyền chung (tự chốt, gắn nhãn). Vì: đặc tả cấm tự chọn ở 3.1.

2.3. **Định nghĩa "lai"**: vài vùng tách thành dịch vụ riêng có CSDL riêng, phần còn lại giữ một
khối. Thêm một tiến trình dùng chung CSDL không phải lai. Vì: chạy thử 1 dùng "lai" theo hai nghĩa,
và nghĩa sai sẽ đẩy lên mức cô lập 3 không cần thiết.

2.4. **Tên phong cách "API + Worker nền", tên container mẫu "Tiến trình nền"**; đổi tên container thì
sửa cả chữ trong ADR cũ, tên phong cách giữ nguyên. *Khác:* "Background Worker" cho cả hai. Vì: chạy
thử 1 đổi tên container thì thay máy móc làm hỏng tên phong cách.

## 3. Bước 3.2 — lưu trữ

3.1. **Bảng Cư trú 5 cột** (Mã vùng | Vai trò | Container thực thi | Lưu trữ gốc & vách ngăn | Kho phụ
trợ & ràng buộc biên), cột đầu là mã vùng thay cho tên vùng của đặc tả. Vì: script đối chiếu được với
Hồ sơ Vùng và `Module:` trên sơ đồ.

3.2. **Luật biên dữ liệu là một dòng cố định ngay dưới bảng Cư trú**, thay cho việc nhắc ở từng ô.
Vì: một câu chuẩn, script kiểm được; ô từng vùng chỉ ghi điều riêng.

3.3. **Tên schema là mã vùng viết thường** (`ledger`), không thêm `_schema` như ví dụ đặc tả.
Vì: ngắn, khớp mã vùng.

3.4. **MySQL/MariaDB: schema chính là database**; mỗi vùng một database trên cùng máy chủ vẫn là mức
2, mô tả `ContainerDb` ghi `Schema:` hay `Database:` đều được. Vì: chạy thử 1 dễ hiểu nhầm câu "hạ
mức 1 khi hệ quản trị không có schema" là áp cho MySQL.

3.5. **Người dùng đổi hệ quản trị:** kiểm hệ mới còn giữ mức cô lập và bất biến tức thời không; lý
do dựa trên hiểu nhầm thì nêu đánh đổi một lần rồi để người dùng chọn. *Khác:* chỉ ghi tên mới như
đặc tả. Vì: chạy thử 1 gặp "dùng MySQL cho giống phần mềm thu ngân" — lý do không đứng.

## 4. Bước 3.3 — giao tiếp

4.1. **Ma trận 4 cột; cột Kênh mở đầu bằng một trong ba dạng trong backtick**: kênh 1B `NGUỒN → ĐÍCH`,
hệ thống ngoài `MÃ_VÙNG → <Tên hệ thống ngoài>`, câu treo `OQ-xx`. Cột Cấp ranh giới mở đầu bằng
`In-Process` / `Inter-Container` / `External`. Vì: script đếm được độ phủ và kiểm `In-Process` khớp
bảng Cư trú, dòng tới hệ thống ngoài phải là `External`.

4.2. **Không ghi con số kỹ thuật** (timeout, số lần thử) ở Bước 3 trừ khi người dùng nêu; ghi loại cơ
chế. Ví dụ ngân hàng bỏ "10 giây", "2 lần". Vì: con số là tham số Tầng 3 của Bước 4; Claude bắt
chước ví dụ sẽ bịa số không nhãn.

4.3. **Tích hợp ngược chiều vào mạng nội bộ** (hệ thống mới gọi vào chi nhánh, đối tác) ghi ở cột Ràng
buộc của ADR và bàn giao Bước 4. Vì: Bước 3 không vẽ sơ đồ mạng nhưng vẫn phải giữ lại vấn đề.

4.4. **Người dùng muốn tách thêm khối giữa chừng**: nói trước khối nào đã tách sẵn; hỏi giữ nguyên /
thêm tiến trình dùng chung CSDL / tách dịch vụ có CSDL riêng. Thêm tiến trình = bổ sung ngược 3.1, ở
lại 3.3, ADR mới "Bổ sung ADR-xx:" (không thay ADR cũ), vẫn mức 2. Tách dịch vụ = đổi phong cách: về
3.1, ADR mới thay ADR cũ, xác nhận lại 3.2. Lưu đồ đổi cho khớp (đặc tả vẽ một mũi tên chung về 3.1).
Vì: chạy thử 1 thiếu thủ tục, phải tự chế.

## 5. ADR và câu hỏi treo

5.1. **Bảng ADR 7 cột**: tách "Mã ADR" và "Bước" thành hai cột (đặc tả gộp "Mã ADR & Bước"). Vì: script
kiểm được mỗi bước con có ADR; Bước 4 ghi tiếp `4.x`.

5.2. **Quyết định bị thay không xóa**: ghi `(Thay bởi ADR-xx)`; bổ sung một phần thì dòng mới "Bổ sung
ADR-xx:", dòng cũ giữ nguyên.

5.3. **Hai cột mỏ neo không được ghi "—" hay "Không"**; thật sự không có thì nói rõ vì sao. Công nghệ
phụ trợ trên sơ đồ phải nằm ở ô Quyết định của một ADR; chỉ nằm ở ô Phương án đã loại là FAIL.

5.4. **Nhãn `[Giả định]`/`(Claude đề xuất)` ở Bước 3** đặt ở ô Quyết định của ADR → ô ma trận → nhãn
`Rel` (thêm vào luật nền 3.6).

5.5. **Câu treo về phong cách, lưu trữ** đóng bằng ADR, không cần dòng ma trận; câu về giao tiếp có
dòng ma trận. Đóng ngay ở bước con giải nó, trỏ tới ADR hay kênh có thật. *Khác:* chữ đặc tả "mọi câu
kỹ thuật trong Parking Lot đều vào ma trận". Vì: câu "có tách dịch vụ không" không phải một kênh.

5.6. **Quy tắc Bước 2 cần đổi** (mục 3f mới): không tự sửa Bước 2; ghi câu treo chặng Bước 2, viết tài
liệu Bước 3 trung lập, hỏi ở cổng có mở lại Bước 2 không. Script `--gate` liệt kê câu treo còn mở của
bước đã duyệt ở mức INFO. *Khác:* WARN. Vì: người dùng được quyền để treo (ví dụ ngân hàng có `OQ-05`
như vậy), WARN sẽ báo mãi.

## 6. Sơ đồ C4 và script render

6.1. **Mọi sơ đồ C4 (Bước 1 và Bước 3) mở đầu bằng một dòng thu lề**:
`%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%`. *Khác:* (a) giới hạn 3 khối một
hàng — tác nhân thứ 4 xuống hàng hai, mũi tên xuyên hộp; (b) chỉ kiểm từ màn 1536 px — laptop 1280–1366
px (hay màn 1920 đặt tỉ lệ 150%) thấy hình khác; (c) bọc khung ngoài trong một khung vô hình để Mermaid
đếm lại từ đầu — Mermaid không có lệnh tô khung. Vì: với lề mặc định, màn 1280 px chỉ chứa 3 khối một
hàng, nên sơ đồ 4 tác nhân ra hai hình khác nhau trên laptop và màn lớn (chạy thử 2 phần 1 gặp đúng
lỗi này, sửa 3 vòng vẫn không sạch). Thu lề thì 4 khối một hàng vừa từ 1280 px. Đây là thay đổi chạm
vào Bước 1 đã duyệt: thêm dòng này vào mẫu, ví dụ, hướng dẫn; offset tác nhân thứ 3 đổi `-75` → `-60`
vì hàng sát nhau hơn.

6.2. **Bố cục `C4Container`, cùng khung với Bước 1**: dòng thu lề → `Person` → `System_Boundary`
(hàng trên: kho dữ liệu và giao diện; hàng dưới: các tiến trình, tiến trình gọi ra ngoài đứng cuối;
mỗi khối đặt gần khối nó nối nhiều nhất) → khung "Hệ thống bên ngoài" (hệ thống nhận nhiều mũi tên
nhất trước) → `Rel` → `UpdateRelStyle` → `UpdateLayoutConfig($c4ShapeInRow="N", $c4BoundaryInRow="1")`.
N = số khối hàng trên, không nhỏ hơn số `Person` và số `System_Ext`, trong 2–4; hàng trên thiếu thì
đưa lên tiến trình không gọi ra ngoài. Mọi `Rel` từ `Person`, tới hay từ `System_Ext` dời
`$offsetY="-40"`; hai chiều giữa cùng một cặp (gọi đi và webhook gọi lại) gộp thành một `Rel`.
*Khác:* bố cục của bản đầu (khung ngoài khai báo trước, hai khung nằm ngang) — đổi hình theo bề
ngang màn. Vì: bố cục mới cho sơ đồ mẫu, mẫu tệp, ví dụ ngân hàng sạch ngay ở 1280 và 3840; sơ đồ lớn
(4 tác nhân, 7 container, 3 hệ thống ngoài, có webhook) sạch sau 2–4 lần dời nhãn — hướng dẫn nói đúng
như vậy, không hứa "theo bố cục là sạch". Hướng dẫn ghi thêm hiện tượng Mermaid đếm tiếp số khối từ
khung hệ thống sang khung ngoài (tìm ra khi thử 240 thứ tự).

6.3. **Script render cố định bề ngang màn hình mà Mermaid đọc, vẽ mỗi sơ đồ C4 ở 1280 và 3840 px**,
phải sạch ở cả hai; chỗ chỉ hỏng ở một bề ngang ghi `[màn rộng …px]`. *Khác:* mở tab mới mỗi lần thử
(đề xuất của chạy thử 1). Vì: gốc lỗi "tải lại tab thì sơ đồ thành một cột" là Mermaid lấy
`screen.availWidth`, khung trình duyệt ẩn báo 0; mở tab mới không chữa gốc. 1280 là laptop nhỏ phổ biến.

6.4. **Cổng render:** `--serve 0` tự chọn cổng trống; cổng bận thì báo lỗi và thoát (trên Windows
trước đây hai phiên nghe chung một cổng mà không báo). Hướng dẫn dặn mở đúng địa chỉ trên dòng
"Mở http://…". *Khác:* giữ cổng 8765 cố định.

6.5. **Dò chồng C4:** nhãn `Rel` và chữ giao thức `[HTTPS]` ngay dưới nó là một khối; hộp C4 lấy từ
`g.c4-shape` (bắt được mũi tên xuyên hình trụ CSDL). `clean` không xét mũi tên cắt ngang chữ của nhãn
khác: hướng dẫn dặn chụp ảnh xem một lần trước cổng duyệt. *Khác:* thêm phép thử đường–chữ (mỗi đường
luôn đi qua chính nhãn của nó, dễ báo nhầm).

6.6. **Bẫy từ khóa:** chữ `C4Container` (và `C4Component`, `C4Dynamic`, `C4Deployment`) ở bất kỳ đâu
trong một flowchart làm Mermaid hiểu nhầm cả khối là C4; ghi vào luật nền mục 7.

## 7. Script kiểm `check_step3.py`

7.1. **8 tiêu chí của đặc tả + mục "Khác"**, chặt dần theo tiến độ bước con: chưa làm thì không báo,
đang làm thì WARN, đã chốt hay `--gate` thì FAIL. Chạy lại script Bước 2: FAIL của Bước 2 thành FAIL,
WARN thành INFO.

7.2. Sau chạy thử 1 thêm: hai vùng chung một schema (FAIL); kiểm mọi tên container trong ô Cư trú;
dòng tới hệ thống ngoài phải `External`; cấp ranh giới lạ thành FAIL khi 3.3 đã chốt; độ phủ hệ thống
ngoài phải qua cột Kênh; `--gate` FAIL khi chưa có dòng bàn giao Bước 4 (kể cả khi không có mầm);
`(Claude đề xuất)` còn sau khi duyệt là WARN; `--help`, tùy chọn lạ; bỏ thông điệp trùng.

## 8. Ví dụ ngân hàng

8.1. **Ví dụ đi tiếp Bước 3**: API + Worker nền, hai giao diện, một cụm PostgreSQL bốn schema, 5 ADR.
`OQ-04` (kênh báo cáo quyết toán) đóng bằng ADR-05; `OQ-05` (hồ sơ do quầy lập) dời về Bước 1 để minh
họa câu treo của bước đã duyệt; thêm `OQ-06`, `OQ-07` bàn giao Bước 4. Vùng `RECON` chạy trên cả API
(trang đối soát) và Worker (đối soát cuối ngày), khác ví dụ đặc tả (chỉ Worker). Vì: minh họa "một vùng
chạy trên hai tiến trình vẫn một schema".

## 9. Sau lần chạy thử 2

**Phần 1 của chạy thử 2** (3.1 → 3.2, rồi dừng phiên):

9.1. **Người dùng đề nghị lai ngay ở 3.1** (ví dụ "tách phần bán online cho mùa Tết"): xác định tách
theo vùng hay theo kênh; kiểm có xé bất biến không (tách theo kênh mà cùng ghi một ghế thì CSDL riêng sẽ
xé); đưa ba lựa chọn giữ nguyên / thêm tiến trình dùng chung CSDL / tách dịch vụ có CSDL riêng vào bảng
(vẫn 2–3 dòng); hỏi lại. Vì: chạy thử 2 phải tự ghép bốn luật mới ra được.

9.2. **Kho phụ trợ chỉ giữ dữ liệu dựng lại được** (bản dẫn xuất, cache, khóa có hạn); thực thể Chặng
2, kể cả thực thể tạm như giữ chỗ, luôn có bản gốc ở kho gốc. "Đã có sẵn", "dùng chung với ứng dụng
khác" không phải lý do: nêu đánh đổi một lần. Dùng chung hạ tầng thì ghi cách tách ở cột Ràng buộc.
Kho phụ trợ trên sơ đồ nêu dữ liệu nó giữ, không ghi `Schema:` (script thôi đòi). Vì: chữ cũ "dữ liệu
tạm thời" mâu thuẫn với "không làm chủ thực thể" khi gặp giữ chỗ.

9.3. **Dòng `Ghi chú cho bước con sau:`** dưới bảng tiến độ: dữ kiện người dùng nói sớm cho bước con
sau, và chỗ render còn chồng. *Khác:* chêm vào Câu hỏi treo. Vì: phiên sau chỉ đọc tài liệu; chạy thử
2 phải tự chêm vào một câu treo để không mất dữ kiện.

9.4. **`ContainerDb` điền ở 3.2**, container và `Rel` ở 3.1; `Rel` mẫu còn chỗ trống được script bỏ
qua; chỗ trống của bước con đang làm gộp thành một WARN mỗi mục; "vùng chưa có Module" chỉ báo sau khi
chốt 3.1. Vì: chạy thử 2 gặp 2 FAIL và 20 WARN nhiễu ngay lúc vào bước.

9.5. **Trục 3 tách hai vế** (đối tác nào hay lỗi — sự thật; có cô lập không — lựa chọn), hỏi gộp một
câu có ô khác. **Luật xác nhận khi giao quyền ở 3.1 chỉ áp cho phương án kiến trúc**; giao quyền câu
ngăn xếp thì theo luật chung. Trước khi có ADR, chỗ chính tạm của nhãn là ô bảng đánh đổi.

9.6. **Trạng thái bước con giữ nguyên bốn giá trị**; 3.2, 3.3 khi chờ câu xác nhận thì để `Đang làm`
và ghi câu vào dòng Đang chờ. *Khác:* đổi thành "Chờ người dùng" cho mọi bước con (phải sửa script,
mẫu, ví dụ). Vì: script coi hai trạng thái như nhau, chỉ cần nói rõ.

9.7. **Script Bước 2 bỏ qua dòng ghi chú tiến độ** ("Đang chờ người dùng:", "Ghi chú cho bước con
sau:") khi đếm nhãn `[Giả định]`. Hướng dẫn Bước 3 sửa câu cho khớp script: `[Giả định]` là WARN.

**Phần 2 của chạy thử 2** (phiên mới, chỉ đọc tài liệu, làm 3.3 → cổng duyệt):

9.8. **Script đo luật bố cục**: thiếu dòng thu lề, `$c4BoundaryInRow` khác "1", `Person` hay khung
ngoài khai báo sai thứ tự, hai `Rel` ngược chiều giữa cùng một cặp → mức của 3.4 (WARN khi đang làm,
FAIL khi chốt hay `--gate`); N ngoài 2–4, nhãn `Rel` trùng chữ → WARN. Script Bước 1 chỉ cảnh báo khi
4 khối một hàng mà thiếu dòng thu lề. *Khác:* chỉ dựa vào script render. Vì: tài liệu viết theo bản
skill cũ vẫn ra 0 WARN khi phiên mới làm tiếp.

9.9. **Luật xếp chỗ chi tiết hơn**: hai ý muốn cùng một chỗ thì kho phụ trợ đứng ngay trên tiến trình
dùng nó, giao diện đứng cạnh; `Person` khai báo theo thứ tự cột của giao diện họ dùng; nhiều `Person`
vào một giao diện thì rút gọn nhãn và dời `$offsetX` ±50; bước dời 30–60, có khi tới 100; nhãn `Rel`
không trùng chữ nhau.

9.10. **`In-Process` xét từng container chạy vùng nguồn.** Vùng chạy trên nhiều container thì ô Cấp ranh
giới ghi rõ lời gọi xảy ra ở đâu (`In-Process — trong Core API`); không ghi mà có container chạy vùng
nguồn thiếu vùng đích thì script báo theo mức 3.3. *Khác:* FAIL mọi container thiếu vùng đích (đề xuất
của chạy thử) — báo nhầm cho tiến trình nền chạy vùng đó nhưng không gọi vùng đích. Vì: chạy thử 2 tách
bán vé theo kênh, API online chạy `SALES` mà thiếu `TRIP_OPS`, script cũ vẫn cho qua.

9.11. **Bàn giao Bước 4 đối chiếu từng tên mầm**: ở `--gate`, mỗi mầm trong ma trận phải có trong một
câu treo chặng Bước 4 còn `Mở`. *Khác:* đòi một câu "Chặng 3 Entity" mới phát sinh ở Bước 3 (khó đo).
Vì: câu chặng Bước 4 có sẵn từ Bước 2 làm kiểm cũ gần như không bao giờ hỏng.

9.12. **Yêu cầu mới lộ ra giữa Bước 3** (mục 3g mới, ví dụ màn hình ghế trống tự làm mới): tác nhân
nhận việc mới → câu treo Bước 1; vùng nhận trách nhiệm hay quy tắc mới → mục 3f, 3d; phần kiến trúc →
câu treo Bước 3 có dòng ma trận, hỏi khối có sẵn phục vụ / bản đọc dựng sẵn / khối mới. "Bổ sung ngược
3.1" nay gồm cả thêm module hay cổng đọc vào container có sẵn.

9.13. **Bảng đánh đổi ở 3.3 chỉ trình trong chat** (2 lựa chọn); quyết định và phương án bị loại vào
ADR ngay khi chốt. *Khác:* mục tạm "Ngã rẽ đang cân nhắc" trong `03-architecture.md`. Vì: ngã rẽ 3.3
nhỏ, kết quả đã nằm trong ADR.

9.14. **ADR chỉ cho ngã rẽ có phương án bị loại thật**; mẫu hình hiển nhiên (bỏ qua thông báo trùng
của cùng một giao dịch) chỉ ghi ở ma trận. Vì: tránh ADR rỗng, cột Phương án đã loại phải có nội dung.

9.15. **Câu treo được trả lời bởi một dòng ma trận có sẵn** thì ghi mã câu vào cột Kênh của dòng đó,
khỏi lặp dòng "như dòng trên". Chỗ trỏ `03-architecture.md: <kênh>` phải khớp đầu cột Kênh của một dòng.
Script không phân biệt câu giao tiếp với câu phong cách — việc đó Claude tự xét (ghi rõ trong hướng dẫn).

9.16. **Câu treo của bước đã duyệt đã được để treo ở cổng trước** thì cổng Bước 3 chỉ nhắc một dòng;
script liệt kê mọi chặng của câu nhiều chặng (INFO).

9.17. **Làm tiếp ở phiên mới**: mở đầu 1–2 câu (đã chốt gì, đang ở đâu, câu nào đang chờ) — ghi vào
luật nền mục 2; thiếu dòng `Ghi chú cho bước con sau:` thì script WARN; tài liệu viết theo bản skill cũ
được bổ sung khi chạm tới, không cần hỏi.

9.18. **Script, phần lưu trữ**: kho phụ trợ ghi `Schema:` → WARN; công nghệ đã bị ADR loại mà xuất hiện
ở cột Kho phụ trợ → FAIL; ô Mầm Nhóm 3 không có tên `UPPER_SNAKE_CASE` hay "Không" → WARN; kho gốc
thiếu `Schema:`/`Database:` → FAIL khi 3.2 đã chốt.

## 10. Chỗ mình đã làm lệch đặc tả rồi sửa lại

10.1. Ở `b915738` mình bỏ mất ngoại lệ "hạ xuống mức 1 khi hệ quản trị không tách được schema (như
SQLite)" — điểm `[ĐÃ CHỐT]` của đặc tả — trong lúc làm rõ chuyện MySQL. Đã thêm lại ở `ee9ba60`.

## 11. Kết quả chạy thử

- **Chạy thử 1 (chuỗi nha khoa, 21 lượt):** được duyệt; 13 phát hiện về hướng dẫn, 2 về render (nặng
  nhất: tải lại tab làm sơ đồ C4 thành một cột), 10 chỗ script báo sót. Sửa hết ở `b915738`.
- **Chạy thử 2 (nhà xe, hai phiên):** phần 1 (3.1 → 3.2) tìm ra lỗi bố cục ở màn 1280 px (nặng) cùng 13
  điểm khác, sửa ở `ee9ba60`. Phần 2 do một phiên mới không nhớ gì làm tiếp: tìm đúng chỗ làm tiếp chỉ
  từ tài liệu, không mất dữ kiện, được duyệt ngay lần đầu; 12 phát hiện, sửa ở `f39a890`.
- **Script kiểm:** chạy lại 46 lỗi cài sẵn của phần 2 trên bản cuối: bắt 42 (trước khi sửa: 33/45).
  4 ca còn lại: 2 ca thuộc phần Claude tự xét, 1 ca chỉ cần INFO (script đã báo INFO), 1 ca là giới
  hạn đã ghi rõ (câu giao tiếp đóng bằng ADR mà không có dòng ma trận).
- **Kiểm chứng cuối:** 196 unit test đạt; ví dụ ngân hàng 0 FAIL, 0 WARN ở script Bước 1, 2, 3
  (`--gate`); 33 sơ đồ trong skill cùng sơ đồ cuối của chạy thử 2 đều sạch ở 1280 và 3840 px.
