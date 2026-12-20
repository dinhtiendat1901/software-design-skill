# Bước 4 — Những điểm Claude tự quyết theo khuyến nghị

Ngày 2026-12-20. Bạn giao: "Nếu có điều gì cần tôi quyết định, hãy lựa chọn theo khuyến nghị của
bạn." File này liệt kê mọi điểm mình đã tự chọn khi triển khai Bước 4 (đặc tả Gemini, tin #74 và phụ
lục #75) và sửa sau hai lần chạy thử. Mỗi điểm ghi: **đã chọn**, *phương án khác*, và lý do.

Không liệt kê ở đây: 6 điểm bạn đã tự chốt trước khi triển khai (4 file `04-data.md`,
`04-contracts.md`, `04-flows.md`, `04-errors.md`; giữ Từ điển Tầng 3 gọn dưới mỗi luồng; trạng thái
`Hoãn`; thêm câu xác nhận sau 4.3; ký pháp hợp đồng kiểu TypeScript; mục "Bàn giao lập trình").

Commit: `7105e27` (bản đầu), `a21706a` (sau chạy thử 1), `1c1b31f` và `a81a9cf` (sau hai phần của
chạy thử 2).

**Nên xem lại trước tiên** (ảnh hưởng lớn nhất nếu bạn muốn khác):
- 8.5: cho phép `<br/>` trong nhãn `sequenceDiagram`, ngoại lệ của luật nền;
- 8.10: được sửa chữ tài liệu Bước 1–3 đã duyệt mà không mở lại;
- 9.11: giao quyền không đủ để mở lại một bước;
- 8.7: mọi lệnh ghi phải có `Idempotency-Key`;
- 8.2: giữ giao dịch xuyên schema mà Bước 3 đã duyệt;
- 8.1, 9.2: ranh giới giữa script Bước 3 và Bước 4.

**Kết quả kiểm cuối:** 294 test đạt; bốn script kiểm trên ví dụ ngân hàng ra 0 FAIL, 0 WARN; 50/50 sơ
đồ Mermaid của skill render sạch, không sơ đồ nào quá rộng. Hai lần chạy thử đều tới được cổng duyệt.
Script bắt 59/71 lỗi cài sẵn ở lần 1 và 66/76 ở lần 2, trước khi sửa thêm theo các lỗi lọt.

---

## 1. Tổ chức tài liệu và tiến độ

1.1. **Tiến độ Bước 4 trong `README.md`**, bảng 4 dòng 4.1–4.4 như Bước 3, kèm dòng "Đang chờ người
dùng" và "Ghi chú cho bước con sau". Khi chờ câu xác nhận (4.1, sau 4.3) thì để `Đang làm`. 4.3 được
bổ sung ngược cột `version` và chỉ mục về 4.1 mà không mở lại 4.1 (về sau thành luật chung, mục 9.12).
*Khác:* đánh dấu 4.1 "mở lại". Vì: đặc tả gọi đây là "khóa lược đồ hai nhịp", không phải sửa quyết
định.

1.2. **Ngưỡng dựng nháp:** 4.1 dựng nháp mọi `erDiagram` Chặng 3 ngay khi vào bước, quy ước chưa chốt
gắn `[Giả định]`. Vì: đặc tả nói 4.1 tự suy ra, chỉ dừng ở 3 quy ước chung.

1.3. **Mục 2B gồm hai bảng**: "Chỉ mục vật lý" và "Bảng Nhóm 3: định nghĩa & vòng đời". *Khác:* một
bảng gộp như mẫu đặc tả. Vì: bảng Nhóm 3 không có chỉ mục vẫn cần một dòng hạn dọn; hai bảng thì kiểm
được "mỗi bảng Nhóm 3 có hạn dọn" và "mỗi chỉ mục có truy vấn nguồn".

1.4. **Bảng "Bảo vệ bất biến"** ở `04-data.md`: mỗi `INV-*` một dòng, ghi cách bảo vệ và chỗ (bảng
hay luồng). *Khác:* để bất biến rải trong chú thích cột và luồng. Vì: tiêu chí 3 của đặc tả cần chứng
minh "mọi INV được bảo vệ"; có bảng thì script đếm được.

1.5. **Bảng "Kiểm soát đồng thời"** ở đầu `04-flows.md` (cột Bài toán, Cơ chế, Luồng, Bảng & cột).
Vì: tiêu chí 6 (cột `version`) cần biết bảng nào dùng khóa lạc quan.

## 2. Bước 4.1 — CSDL vật lý

2.1. **Tên bảng `snake_case` số nhiều** (`ACCOUNT` → `accounts`), theo mẫu đặc tả. Chú thích cột `PK`
mở đầu `Nhóm 1: ACCOUNT` (tên chuẩn của thực thể Chặng 2) hay `Nhóm 3: OUTBOX_EVENT`. *Khác:* tên bảng
số ít để ánh xạ máy móc. Vì: số nhiều là quy ước phổ biến; chú thích `PK` đã nối bảng với thực thể nên
luật `Entity ⊂ Từ điển` vẫn kiểm được.

2.2. **Khóa duy nhất ghép**: đánh `UK` trên cột đầu, chú thích ghi `UK (a, b, c)`. Vì: Mermaid không có
cú pháp khóa ghép.

2.3. **Bảng chỉ ghi thêm** đánh dấu bằng chữ `chỉ ghi thêm` trong chú thích `PK`; không có
`updated_at`, `version`.

2.4. **Mầm Nhóm 3 mới phát sinh ở Bước 4** (chưa có ở ma trận Bước 3) được thêm kèm ADR `4.x`, không
phải mở lại Bước 3. Ví dụ ngân hàng: `recon.received_events`, `recon.settlement_lines`.

## 3. Bước 4.2 — hợp đồng

3.1. **Bảng chỉ mục hợp đồng 7 cột** (Mã, Biên, Hợp đồng, Loại, Nơi cài, Kênh Bước 3, Error Hooks), mã
`C-01`…; Biên `1A`, `1B`, `2`, `3`. Cột Kênh Bước 3 nối hợp đồng với dòng ma trận. Vì: kiểm được mỗi kênh
`In-Process` có cổng module, mỗi hệ thống ngoài có cổng đối tác.

3.2. **Khối chữ ký nối bằng mã**: `// [C-01]` trong khối `typescript`, khóa `"_comment": "[C-14] …"`
trong khối `json`.

## 4. Bước 4.3 — luồng

4.1. **Giao dịch một câu lệnh ghi gọn trên nhãn mũi tên** (`TX 3 (payment) — …`), không cần khung
`rect`. Vì: giữ sơ đồ ngắn; khung `rect` dành cho giao dịch nhiều bước.

4.2. **Bẫy dấu `;` trong `sequenceDiagram`**: Mermaid coi là xuống dòng; ghi vào luật nền, script kiểm
bắt.

## 5. Bước 4.4 — mã lỗi, đóng sổ

5.1. **Mã lỗi `UPPER_SNAKE_CASE`** mở đầu `VAL_`, `DOM_`, `TECH_`, `EXT_`; Mã biên `Nội bộ` cho mã chỉ đi
giữa các module hay trong Worker. Mỗi `INV-*` có một mã `DOM_*` trỏ về nó (cả bất biến chỉ bảo vệ bằng
DDL hay quyền DB). Vì: đặc tả đòi khớp 1–1 bất biến với mã lỗi. Về sau nới cho bất biến mà vi phạm
không làm lời gọi nào bị từ chối (mục 8.11, 9.6).

## 6. Luật nền và các bước trước

6.1. **Đầu cột ADR đổi thành "Ràng buộc xuống Bước 4 & code"** (mẫu, ví dụ, hướng dẫn Bước 3). Vì: ADR
của Bước 4 ghi ràng buộc xuống code.

6.2. **Script Bước 1, 2, 3 nhận trạng thái `Hoãn`**; script Bước 3 tính cả câu bàn giao Bước 4 đã đóng.

6.3. **SKILL.md**: Bước 4 là bước cuối; mọi bước đã duyệt thì chỉ trả lời, mở lại khi được yêu cầu, hay
nhắc mục bàn giao.

## 7. Ví dụ ngân hàng

7.1. **Ví dụ đi hết Bước 4**: 4 schema, 17 hợp đồng, 6 luồng, 31 mã lỗi, ADR-06 tới ADR-10. ADR-10 vá
một chỗ hở của Bước 3 (bộ chuyển Outbox của `payment` chạy ở đâu) bằng "Bổ sung ADR-03" thay vì mở lại
Bước 3. `OQ-05` (hồ sơ do quầy lập) minh họa trạng thái `Hoãn`.

## 8. Sau lần chạy thử 1 (nhà xe khách, MySQL; commit `a21706a`)

Lần chạy thử 1 tới được cổng duyệt sau 10 lượt, script bắt 59/71 lỗi cài sẵn, và tìm ra 21 phát hiện
(2 mức cao). Cách sửa từng điểm do mình chọn:

8.1. **Câu treo kiến trúc nảy ra giữa Bước 4** (cao): script Bước 3 chỉ báo INFO cho câu chặng
`Bước 3` có cột Phát sinh `Bước 4…` khi Bước 3 đã duyệt; script Bước 4 nhắc (WARN) tới lúc đóng sổ.
*Khác:* cho Bước 4 sửa `03-architecture.md`; hay giữ FAIL. Vì: Bước 4 không được sửa tài liệu Bước 3,
nên FAIL ở đây không có cách sửa nào đúng luật.

8.2. **Giao dịch xuyên hai schema mà Bước 3 đã duyệt** (cao): Bước 4 giữ đúng quyết định đó, nhãn ghi
`TX n (a + b, ADR-xx)`; cổng module ghi "chạy trong giao dịch của bên gọi (ADR-xx)". Bước 3 chỉ ghi ở
ô ma trận mà chưa có ADR thì Bước 4 ghi ADR `Bổ sung ADR-xx`, không mở lại Bước 3. Từ nay hướng dẫn
Bước 3 đòi ADR cho kênh kiểu này. Script so schema của `*Repo` trong khung với nhãn `TX`. *Khác:* ép
mỗi module một giao dịch (trái Bước 3 đã duyệt); hay mở lại Bước 3.

8.3. **Bảng chiếm chỗ** cho bài "một chỗ một người giữ" khi dòng cha ở schema khác hay hệ quản trị
không có chỉ mục duy nhất một phần: thêm dòng vào bảng Kiểm soát đồng thời. Chiều ngược 4.3 → 4.1 nới
ra: bảng, cột, giá trị `CHECK` phục vụ cơ chế khóa, kèm ADR `4.3`, vẫn không mở lại 4.1. *Khác:* mở
lại 4.1 mỗi lần.

8.4. **Khuyến nghị theo hệ quản trị**: khóa chính PostgreSQL, SQL Server → `UUIDv7`; MySQL, MariaDB →
`bigint` tự tăng. Được đổi khuyến nghị khi người dùng nêu dữ kiện mới, nói rõ vì sao. Thêm bảng kiểu
theo hệ quản trị và cú pháp chèn chống trùng của từng hệ.

8.5. **Sơ đồ quá rộng**: trang render báo `width`, `scale`, `small` theo khung đọc 1000 px, ngưỡng 0,5;
`small` không làm `clean` thành sai. *Khác:* đo theo bề ngang thật của khung trình duyệt (kết quả đổi
theo máy). Cách chữa ghi vào hướng dẫn: tách bảng Nhóm 3 đứng riêng sang khối thứ hai cùng schema, chú
thích cột khoảng 40 ký tự, và **cho phép `<br/>` trong nhãn `sequenceDiagram` của Bước 4**: đây là
ngoại lệ của luật nền "không thẻ HTML trong nhãn". Ví dụ ngân hàng đã sửa theo, 12/12 sơ đồ sạch, không
sơ đồ nào quá rộng.

8.6. **Script bắt thêm** các rào chắn đã ghi trong hướng dẫn:
- tiền kiểu `float`/`number` ở mọi biên, nhận theo mảnh tên (`fare`, `fee`, `deposit`…; bỏ `limit` và
  `total` vì hay là số đếm);
- phương thức `*Port` trả `boolean`;
- lệnh ghi thiếu `Idempotency-Key` mà không ghi lý do miễn;
- mã `EXT_*_TIMEOUT*` trả `500`;
- mã chuẩn `TECH_IDEMPOTENCY_*` sai mã biên hay `Retryable`;
- cột `status` kiểu `enum`;
- khối bảng thiếu `}`;
- bảng Nhóm 3 mới không có ADR;
- Tầng 3 định nghĩa lại thuật ngữ Tầng 1–2.

Bước con đã chốt thì FAIL. Chỉ ba điểm lời khuyên còn là WARN: tên `snake_case`, số cột, chỉ mục trên
bảng chỉ ghi thêm.

8.7. **Mọi lệnh ghi có `Idempotency-Key`**, hay một dòng `// Không Idempotency-Key: <lý do>`. Ví dụ ngân
hàng ghi lý do miễn cho `C-03` (hủy lệnh), `C-06` (thêm danh bạ, đã có `UK`), `C-07` (kết luận ghi
một lần). *Khác:* chỉ đòi cho "lệnh ghi nhạy cảm" như đặc tả gốc (script không biết lệnh nào nhạy cảm).

8.8. **Nhãn giao quyền cho `Hoãn`**: `Hoãn — (Claude đề xuất) <lý do>`, script nhận cả dạng
`Hoãn (Claude đề xuất) — …`, quét nhãn trong `open-questions.md`. Script Bước 2 không đếm nhãn trong
Nhật ký cổng duyệt.

8.9. **Mục 3g — yêu cầu mới lộ ra giữa bước**: phân loại (chỉ chi tiết Bước 4 / đổi kiến trúc / đổi
luật Bước 2 hay phạm vi Bước 1), rồi một câu lựa chọn `Mở lại Bước N ngay` / `Treo tới cuối Bước 4` /
`Ngoài phạm vi lần này (Hoãn)`. Khuyến nghị: mở lại khi chạm nhiều hợp đồng, luồng; treo khi chỉ chạm
một hai chỗ.

8.10. **Đóng sổ câu treo là việc cuối của 4.4**:
- tối đa 4 câu một lượt (ngoại lệ của giới hạn 2–3 câu ở luật nền);
- thêm phương án `Sửa chữ, không mở lại` cho câu treo chỉ về chữ của tài liệu cũ, ghi dòng nhật ký
  `Sửa chữ Bước N`;
- script FAIL nếu còn câu `Mở` khi 4.4 đã chốt.

*Khác:* chỉ có mở lại hay `Hoãn`. Mở lại Bước 1 để sửa một nhãn thì quá nặng; `Hoãn` thì để lại sơ đồ
sai mãi.

8.11. **Nghĩa của "khớp 1–1"**: mã ở hợp đồng hay luồng phải có ở `04-errors.md`; mã ở `04-errors.md`
phải được ít nhất một hợp đồng hay luồng dùng (mã mồ côi FAIL khi 4.4 đã chốt). Bất biến mà không lời
gọi hợp lệ nào vi phạm được thì ghi `— không mã lỗi: chỉ code sai mới vi phạm`, khỏi đặt mã nhân tạo.

8.12. **Kho phụ trợ có ADR** (Redis…) vẽ như `*Repo (<kho>)`. *Khác:* thêm hậu tố mới (`*Cache`).

8.13. **Hai luật tuyệt đối được thu hẹp**:
- Tiền `bigint` thì JSON là chuỗi số nguyên, Biên 2 là `int64`.
- "Không tự giải tỏa khi `UNKNOWN_TIMEOUT`" chỉ áp cho lời gọi mà đối tác có thể đã ghi nhận tiền hay
  hàng. Lời gọi không để lại gì ở đối tác (tạo link thanh toán) thì giải tỏa ngay, trả `503`
  `EXT_*_UNAVAILABLE`.

8.14. **Chỗ cho dữ kiện chưa có chỗ**:
- thuộc tính nghiệp vụ thiếu ở Chặng 2: thêm cột `[Giả định]`, hỏi ở câu xác nhận 4.1;
- dòng tùy chọn `Hạn giữ dữ liệu nghiệp vụ` trong bảng quy ước;
- bảng "Tham số kỹ thuật chung" đầu `04-flows.md`.

8.15. **Việc nhỏ**:
- khối chú thích của mẫu tiến độ (Bước 3, 4) đưa lên trên tiêu đề, kèm lời "không chép khối này";
- WARN còn lại của Bước 2 hiện thành INFO ở Bước 4;
- thông báo "không có chỉ mục một phần" chỉ ghi tên hệ quản trị.

## 9. Sau lần chạy thử 2

Lần chạy thử 2 (chuỗi nha khoa, PostgreSQL) chia hai phần để thử việc nối phiên. Phần A làm 4.1–4.2
rồi dừng phiên. Phần B do một agent khác làm tiếp, chỉ đọc tài liệu, qua 4.3, 4.4 và cổng duyệt.

**Sửa theo phần A (commit `1c1b31f`, 20 phát hiện, 1 mức cao):**

9.1. **Ô mầm Nhóm 3 nêu nhiều schema** (cao): script ghép mầm với schema trong cùng cụm (tách theo
`;`), thay vì ghép chéo mọi mầm với mọi schema. Lỗi cũ sinh 2 FAIL vĩnh viễn, làm cổng duyệt không qua
được.

9.2. **Phát hiện kênh ghi chung một giao dịch**:
- Script Bước 3 nhắc (WARN) khi dòng `In-Process` ghi "một giao dịch", "chung một giao dịch" hay "giao
  dịch chung" mà không nêu ADR. Không bắt "ghi cùng giao dịch", vì đó thường là Outbox cục bộ (ví dụ
  ngân hàng).
- Script Bước 4 đòi cổng module của kênh đó ghi "chạy trong giao dịch của bên gọi (ADR-xx)" với ADR
  có thật.
- Mọi mã ADR nhắc trong `04-*.md` phải có trong `adr.md`.

*Khác:* FAIL ở Bước 3. Bị loại vì Bước 3 đã duyệt thì FAIL mới không có cách sửa hợp luật.

9.3. **`EXCLUDE` của PostgreSQL** cho "khoảng giờ không chồng nhau", xếp vào DDL ở 4.1; hệ quản trị khác
dùng bảng chiếm chỗ theo khung giờ.

9.4. **Nhánh thứ ba của bất biến**: chuyển trạng thái một dòng được bảo vệ bằng `UPDATE … WHERE status`
trong lệnh ghi; ô Ở đâu trỏ hợp đồng, không phải vẽ luồng. Lúc 4.1 chưa có luồng thì ghi tên tạm
(`Luồng giữ tiền`), 4.3 đổi thành số (script FAIL nếu còn tên tạm khi 4.3 đã chốt). Chỉ mục được trỏ
hợp đồng `Đọc`.

9.5. **Chiều ngược 4.2 → 4.1** được phép cho cột giữ mã đối tác và bảng `idempotency_records`. Ở 4.1
cũng rà trước bảng chống trùng, và bảng cấu hình cho chính sách người dùng tự đổi lúc chạy
(`Nhóm 3: <TÊN>_SETTING`). *Khác:* thêm một loại nhóm bảng mới cho chính sách (script phải đổi nhiều).

9.6. **Ngoại lệ "không mã lỗi"** mở rộng thành ba lý do: chỉ code sai mới vi phạm; hệ quả là thông
báo; bản tin trùng bỏ qua êm.

9.7. **Sơ đồ toàn bảng rời**: thêm `direction LR` (script nhận dòng này); script đọc mọi khối
`erDiagram` của một schema, kể cả hai khối dưới cùng tiêu đề.

9.8. **Nhãn `(Claude đề xuất)` ở ADR `4.x`** do script Bước 4 xét; script Bước 3 bỏ qua các dòng đó.
Trước đây script Bước 3 báo nhầm là nhãn Bước 3 sót lại.

9.9. **Bàn giao lập trình** thêm dòng "Việc phải có trước khi viết code" (tài liệu đối tác còn thiếu,
đường mạng, tài khoản). Đối tác không có tài liệu: cổng nội bộ vẫn chốt, Adapter chờ tài liệu.

9.10. **Thêm vài dòng hướng dẫn nhỏ**:
- bảng quy ước có thêm dòng `Múi giờ nghiệp vụ`; hạn giữ dữ liệu nghiệp vụ ghi ở bảng quy ước (không
  sửa Từ điển Tầng 1 đã duyệt), kèm danh sách bảng thuộc phạm vi;
- Outbox `FAILED` cần xử lý tay thì có cột `resolved_at`;
- kênh vào chưa chốt cách xác thực thì xử lý như yêu cầu mới (mục 3g);
- `Bổ sung ADR-xx` nghĩa là `xx` là ADR được bổ sung;
- giao dịch lan sang cổng module qua ngữ cảnh của khung ứng dụng, không qua tham số phiên DB;
- bộ chuyển Outbox chạy ở container có module chủ schema;
- khi vào Bước 4 thì đổi tiêu đề cột ADR;
- phiên mới đọc dòng chờ và dòng ghi chú của mục Tiến độ Bước 4 (ghi chú dài được viết thành danh
  sách);
- luật nền: người dùng trả lời một mục của câu xác nhận gộp bằng một câu hỏi thì Claude trả lời ngắn
  rồi hỏi lại đúng mục đó.

**Sửa theo phần B:**

9.11. **Giao quyền ở lượt đóng sổ** (cao):
- câu có khuyến nghị `Sửa chữ` hay `Hoãn` thì chốt theo khuyến nghị, kèm nhãn `(Claude đề xuất)`;
- câu có khuyến nghị `Mở lại Bước N` thì hỏi lại ngay một câu đơn `Mở lại` / `Hoãn`, kèm hệ quả.

*Khác:* coi giao quyền là đồng ý mở lại. Bị loại vì luật nền chỉ mở lại khi người dùng yêu cầu rõ.

9.12. **Sửa ngược bước con đã chốt** thành một luật chung: được sửa khi đó là hệ quả của quyết định ở
bước con sau, hay một chỗ sót rõ ràng; ghi vào tin "Đã cập nhật". Ví dụ: 4.3 → 4.2 thêm trường
`version` và `TECH_CONCURRENCY_CONFLICT`. Chỉ ba quy ước vật lý chung và điều người dùng đã chọn mới
phải hỏi lại. *Khác:* liệt kê từng chiều được phép (lần 1, lần 2 phần A đều thiếu chiều).

9.13. **Câu xác nhận sau 4.3** chỉ hỏi cơ chế khóa có hệ quả người dùng thấy được (ai thắng khi hai
người cùng giữ một chỗ). Cột `version` và chỉ mục Claude tự chốt, chỉ báo trong "Đã cập nhật". *Khác:*
giữ nguyên đặc tả (hỏi cả chỉ mục). Bị loại vì chủ phòng khám không đánh giá được chỉ mục.

9.14. **Mục 3g tìm cách gần đúng trong Bước 4 trước** (ví dụ nút Hủy trong tin Zalo thành đường dẫn tới
trang lịch hẹn đã có), đưa nó thành phương án đầu, rồi mới tới mở lại / treo / Hoãn.

9.15. **`Hoãn` một lỗ hổng** (không phải tính năng) phải nêu hệ quả một vế. Sự kiện nhật ký `Sửa chữ
Bước N` thêm vào luật nền; script đòi dòng nhật ký đó khi có câu treo đóng bằng sửa chữ.

9.16. **Câu treo chặng Bước 4 được gán bước con khi vào bước** (`Bước 4 (4.x) — …`), để script nhắc đóng
đúng lúc. Câu không ghi bước con thì script nhắc khi 4.3 đã chốt.

9.17. **Hai mẫu hình mới**:
- dòng "Kiểm điều kiện ở schema khác rồi ghi" trong bảng Kiểm soát đồng thời: bên nhận sự kiện quét
  lại sau thời gian tối đa của một giao dịch, hay chấp nhận khoảng hở và ghi ADR;
- dời bộ chuyển Outbox về container chủ schema không phải đổi kiến trúc: ghi ADR bổ sung và một câu
  treo sửa chữ cho ô ma trận.

9.18. **Loại chỉ mục `Của ràng buộc`** (chỉ mục do `UK` hay `EXCLUDE` tự tạo); tham số dùng ở từ hai
luồng trở lên ghi ở bảng chung; mỗi mã lỗi nằm trọn một dòng (script bắt mã bị `<br/>` ngắt giữa
chừng).

9.19. **Script bắt thêm**:
- con trỏ chết trong câu treo đã đóng (`Luồng N`, `C-xx`, `schema.bảng`);
- nhãn giao dịch xuyên schema trỏ ADR không nhắc đủ hai schema;
- dãy mã câu treo bị hở;
- tiêu đề cột ADR chưa đổi;
- Bước 4 đã duyệt mà 4.4 chưa chốt;
- thiếu `}` giữa hai bảng giờ báo thẳng "thiếu dấu } trước bảng …".

9.20. **Để ngỏ, không làm**:
- *Ghi phiên bản skill vào hồ sơ* để phiên sau biết luật đã đổi (phát hiện N1). Không có hệ thống phiên
  bản; lưới an toàn là `--gate`, vốn coi mọi luật là FAIL.
- *Kiểm thuật ngữ trên sơ đồ có dòng định nghĩa* (thử p68), và *bảng Outbox thiếu `resolved_at` khi ma
  trận ghi "xử lý tay"* (thử p66). Cả hai khó nhận bằng máy, nên để Claude tự xét.
