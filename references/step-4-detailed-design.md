# Bước 4 — Thiết kế chi tiết (LLD)

## Mục lục
1. Mục tiêu và phạm vi
2. Đầu ra và nơi đặt
3. Trình tự chạy Bước 4
4. Bước 4.1 — Vật lý hóa CSDL, `erDiagram` Chặng 3 (Mục 2)
5. Bước 4.2 — Hợp đồng giao diện ở 3 đường biên (Mục 3)
6. Bước 4.3 — Luồng tuần tự kỹ thuật, giao dịch, đồng thời, chỉ mục (Mục 4)
7. Bước 4.4 — Tài liệu kiểm thực, mã lỗi & ngoại lệ (Mục 6), đóng sổ
8. Quy chuẩn `erDiagram` Chặng 3
9. Quy chuẩn bảng chỉ mục & vòng đời bảng Nhóm 3
10. Quy chuẩn tài liệu hợp đồng
11. Quy chuẩn `sequenceDiagram` và Từ điển Tầng 3
12. Quy chuẩn tài liệu mã lỗi
13. Câu hỏi treo, đóng sổ và bàn giao lập trình
14. Rào chắn cứng
15. Checklist 10 tiêu chí, script kiểm & script render
16. Năm sợi dây xuyên 4 bước
17. Ví dụ đầy đủ

---

## 1. Mục tiêu và phạm vi

Bước 4 là bước cuối của quy trình thiết kế. Nó đi vào bên trong từng schema và container của Bước 3
để khóa thiết kế sát mức mã nguồn, theo triết lý: **khóa chặt ranh giới vật lý, đồng thời và xử lý
lỗi; để tự do cách tổ chức lớp bên trong** (người viết code là một coding agent, tự tổ chức lớp theo
ngôn ngữ). Duyệt xong cổng cuối Bước 4 là khép hồ sơ thiết kế, chuyển sang viết code ở phiên mới.

Bước 4 chỉ làm 4 hạng mục (đánh số theo LLD truyền thống, chỉ để đối chiếu; khi nói với người dùng thì
gọi bằng lời thường):
- **Mục 2** — CSDL vật lý: `erDiagram` Chặng 3, ràng buộc toàn vẹn, chỉ mục, vòng đời bảng Nhóm 3.
- **Mục 3** — Hợp đồng giao diện ở 3 đường biên: API đồng bộ và cổng gọi đối tác, cổng module trong
  tiến trình, gói tin sự kiện / Outbox.
- **Mục 4** — `sequenceDiagram` kỹ thuật có chọn lọc: biên giao dịch ngắn, khóa đồng thời.
- **Mục 6** — Kiểm thực đầu vào, danh mục mã lỗi, ánh xạ ngoại lệ: **một tài liệu riêng**.

**Không làm** (tin #74, #75): sơ đồ `C4Component` và `classDiagram` (lát cắt theo vùng đã có ở 1A/1B,
bảng Cư trú và cổng module; lát cắt theo lớp thì giống nhau ở mọi vùng, Claude tự đọc được từ code);
pseudocode (trùng công thức, Bảng Quyết định của Bước 2); test plan hành chính; OpenAPI YAML dài.

## 2. Đầu ra và nơi đặt

| # | Đầu ra (tin #74) | Nơi đặt | Bắt buộc |
| :--- | :--- | :--- | :--- |
| 1 | `erDiagram` Chặng 3, mỗi schema một sơ đồ (Mục 2A) | `04-data.md` | Có, mỗi schema của bảng Cư trú |
| 2 | Bảng chỉ mục vật lý & vòng đời bảng Nhóm 3 (Mục 2B) | `04-data.md` | Có |
| 3 | Hợp đồng giao diện 3 đường biên (Mục 3) | `04-contracts.md` | Có |
| 4 | `sequenceDiagram` kỹ thuật (Mục 4) | `04-flows.md` | Chọn lọc (mục 6) |
| 5 | Kiểm thực, mã lỗi & ngoại lệ (Mục 6) | `04-errors.md` | Có, file riêng |
| 6 | Câu hỏi treo đóng sổ | `open-questions.md` | Có |

Thêm: ADR ghi tiếp vào `adr.md` với cột Bước `4.x`; tiến độ ở mục "Tiến độ Bước 4" của `README.md`;
khi được duyệt, mục "Bàn giao lập trình" trong `README.md` (mục 13). Bốn file đầu ra và các mục do
người dùng chốt ngày 2026-12-20. Mẫu: `assets/templates/step-4/` — `04-data.md`, `04-contracts.md`,
`04-flows.md`, `04-errors.md`, `README-progress.md`, `README-handoff.md`.

## 3. Trình tự chạy Bước 4

```mermaid
flowchart TD
    IN(["Bước 3 đã duyệt"])
    A1["4.1: suy ra lược đồ vật lý từng schema"]
    Q1{"Xác nhận quy ước vật lý chung?"}
    A2["4.2: hợp đồng ở 3 đường biên"]
    A3["4.3: sequenceDiagram, giao dịch, khóa, chỉ mục"]
    Q3{"Xác nhận cơ chế khóa và chỉ mục?"}
    A4["4.4: tài liệu mã lỗi, khớp 3 chiều, đóng sổ"]
    GATE(["Cổng duyệt cuối Bước 4"])
    CODE(["Bàn giao lập trình ở phiên mới"])
    IN --> A1 --> Q1
    Q1 -- "Đồng ý hoặc đổi" --> A2 --> A3 --> Q3
    Q3 -- "Đồng ý" --> A4 --> GATE --> CODE
    Q3 -- "Đổi cơ chế" --> A3
    A3 -. "Cột version, chỉ mục" .-> A1
```

**a. Vào bước.** Chỉ bắt đầu khi Bước 3 `Đã duyệt`. Mở đầu theo `foundations.md` mục 3.0 (nói rõ đây
là bước cuối, có hai câu xác nhận ngắn và cổng duyệt cuối). Đọc `03-architecture.md`, `adr.md`, các
file vùng (`erDiagram` Chặng 2, vòng đời, Bảng Bất biến, Từ điển Tầng 2), `glossary.md`,
`open-questions.md`. Rồi:
- đặt Bước 4 `Đang làm`, điền cột Tài liệu `[Dữ liệu](04-data.md) · [Hợp đồng](04-contracts.md) ·
  [Luồng](04-flows.md) · [Mã lỗi](04-errors.md)`, chèn mục "Tiến độ Bước 4" từ `README-progress.md`;
- tạo 4 file từ mẫu. Chỗ trống `{{…}}` ở mục của bước con chưa làm cứ để nguyên, script không báo.

**Ngưỡng dựng nháp.** 4.1 dựng nháp `erDiagram` Chặng 3 của mọi schema ngay khi vào bước: mọi biến số
đã khóa ở Bước 2–3, chỉ còn 3 quy ước chung. Quy ước nào chưa biết thì dựng theo khuyến nghị và gắn
`[Giả định]` ở bảng Quy ước vật lý chung.

**b. Điểm dừng giữa bước** (người dùng chốt ngày 2026-12-20). Mỗi điểm là một câu hỏi lựa chọn;
quyết định có phương án bị loại thật thì ghi ADR `4.x`; không ghi nhật ký cổng duyệt:
- **4.1 — xác nhận nhanh 3 quy ước vật lý chung** (mục 4), chỉ hỏi quy ước chưa chốt từ trước.
- **4.2 — hỏi khi cần** đối chiếu tài liệu API có thật của hệ thống ngoài (mục 5).
- **Sau 4.3 — một câu xác nhận gọn** về cơ chế khóa đồng thời, cột `version` bổ sung ngược và bảng chỉ
  mục, trước khi viết tài liệu mã lỗi dựa trên chúng.

Cập nhật mục tiến độ ngay khi trạng thái một bước con đổi. Bước con sau chỉ bắt đầu khi bước trước
đã `Đã chốt`, trừ chiều ngược 4.3 → 4.1 (cột `version`, chỉ mục) được sửa mà không mở lại 4.1.

**c. Cổng duyệt cuối Bước 4.** Khi 4.1–4.4 đã chốt: thủ tục `foundations.md` mục 4, chạy script kiểm
với `--gate`. Phần trình bày thêm: số bảng mỗi schema, số hợp đồng mỗi biên, các luồng đã vẽ, số mã
lỗi mỗi tầng, ADR `4.x`, câu treo đã đóng và đã `Hoãn`. Đây là cổng cuối của quy trình: sau khi duyệt,
ghi mục "Bàn giao lập trình" (mục 13) rồi dừng.

**d. Phát hiện phải đổi kiến trúc của Bước 3** (thêm hay bỏ container, đổi kho, đổi cấp ranh giới của
một kênh): dừng và hỏi người dùng. Đồng ý thì **mở lại Bước 3** theo `foundations.md` mục 2: chỉ làm
lại phần bị đổi theo `step-3-architecture.md`, qua lại cổng duyệt Bước 3, rồi quay về bước con đang
dở. Bước 4 không tự sửa tài liệu Bước 3. Thêm một bảng Nhóm 3 chưa có mầm ở Bước 3 (ví dụ sổ lọc
trùng phía nhận sự kiện) **không** phải đổi kiến trúc: ghi ADR `4.x` nêu lý do.

**e. Phát hiện quy tắc Bước 2 hay tài liệu Bước 1 cần đổi** (bất biến thiếu, trạng thái thiếu trên
vòng đời): như `step-3-architecture.md` mục 3f — ghi Câu hỏi treo chặng `Bước 2 — …` hay
`Bước 1 — …`, viết tài liệu Bước 4 trung lập với điểm chưa chốt, hỏi ở cổng.

**f. Tách phiên.** Bước 4 dài (4 file, nhiều sơ đồ). Sau khi chốt 4.1 hay 4.2, nếu phiên đã dài thì
gợi ý mở phiên mới. Trước khi dừng giữa chừng, ghi câu đang chờ vào dòng `Đang chờ người dùng:`, dữ
kiện cho bước con sau vào dòng `Ghi chú cho bước con sau:`. Phiên mới mở đầu như `foundations.md`
mục 2.

**Thứ tự ưu tiên khi hỏi:** 4.1: kiểu khóa chính → độ chính xác tiền → hạn dọn bảng Nhóm 3. 4.2: tài
liệu API của đối tác (nếu có). 4.3: chỉ hỏi khi một bất biến có hai cách bảo vệ ngang nhau (khóa bi
quan hay lạc quan) và hệ quả khác nhau với người dùng.

## 4. Bước 4.1 — Vật lý hóa CSDL, `erDiagram` Chặng 3 (Mục 2)

**Suy ra, không hỏi từng cột.** Từ `erDiagram` Chặng 2, Bảng Bất biến (Bước 2), hệ quản trị, bảng Cư
trú và mầm Nhóm 3 (Bước 3), tự dựng lược đồ vật lý theo 4 bước: giải thể `_REF` → ánh xạ kiểu và cột
đóng dấu → cấy bảng Nhóm 3 → hạ tầng hóa bất biến. Chỉ dừng xác nhận **3 quy ước vật lý chung** (nếu
chưa chốt), ghi vào bảng "Quy ước vật lý chung" đầu `04-data.md`:
1. Khóa chính toàn hệ thống: `UUIDv7` sinh ở ứng dụng (khuyến nghị: giữ thứ tự thời gian, ít phân mảnh
   chỉ mục) hay `bigint` tự tăng.
2. Độ chính xác tiền: `numeric(19,4)` hay `bigint` theo đơn vị nhỏ nhất.
3. Hạn dọn bảng Nhóm 3 mặc định (ví dụ chống trùng 48 giờ, Outbox đã gửi 7 ngày); bảng nào khác mặc
   định thì ghi ở bảng vòng đời.

**Năm nguyên tắc:**
1. **Mỗi schema một `erDiagram` Chặng 3.** Tên bảng `snake_case` số nhiều (`ACCOUNT` → `accounts`,
   `LEDGER_ENTRY` → `ledger_entries`). **Xóa mọi hộp `*_REF`**: thay bằng cột ID thường trên bảng
   giữ tham chiếu, chú thích `"NOT NULL, Ref: <schema>.<bảng> (No FK)"`. Không khóa ngoại xuyên schema.
2. **Kiểu vật lý theo hệ quản trị đã chốt ở ADR**, viết an toàn với Mermaid (mục 8): không ngoặc,
   không dấu phẩy trong cột kiểu (`numeric_19_4`, `varchar_32`); ràng buộc SQL ghi trong chú thích.
   **Cấm `float`, `double` cho tiền.** Thời điểm lưu UTC. Cột `status` dùng `varchar` + `CHECK` khớp
   tập trạng thái trên `stateDiagram-v2` (dễ đổi hơn `ENUM`). **Cột đóng dấu theo loại bảng:** bảng
   chỉ ghi thêm (bút toán, nhật ký) chỉ có `created_at` hay `posted_at`, không `updated_at`, không
   `version`; bảng đổi trạng thái có `created_at`, `updated_at` (và `version` nếu 4.3 chọn khóa lạc quan).
3. **Cấy mầm Nhóm 3 thành bảng đủ cột**, đúng schema mà ma trận Bước 3 chỉ định, chú thích khóa chính
   mở đầu `Nhóm 3:`:
   - `idempotency_records`: `idempotency_key` (UK), `request_hash`, `status` (`IN_PROGRESS`,
     `COMPLETED`, `FAILED`), `response_code`, `response_body`, `expires_at`;
   - `outbox_events`: `aggregate_type`, `aggregate_id`, `event_type`, `payload` (json), `status`
     (`PENDING`, `PUBLISHED`, `FAILED`), `retry_count`, `next_retry_at`, `created_at`;
   - `external_call_logs`: mã tham chiếu đối tác, thời điểm gọi, kết cục (`ACK`, `NACK`, `TIMEOUT`).
   Mỗi bảng Nhóm 3 có **định nghĩa ngắn và hạn dọn** ở bảng vòng đời (Đầu ra #2), không đưa vào Từ
   điển Tầng 1–2.
4. **Hạ tầng hóa bất biến, hai nhánh.** Rà từng `INV-*` của Bước 2, ghi vào bảng "Bảo vệ bất biến":
   - ràng buộc một dòng hay chống trùng → DDL ngay ở 4.1: `NOT NULL`, `UK`, `CHECK`;
   - ràng buộc cộng gộp nhiều dòng hay đối chiếu hai bảng (ví dụ `AVAILABLE_BALANCE >= 0`) → chuyển sang
     4.3, bảo vệ bằng khóa đồng thời trong giao dịch ngắn; ghi tên luồng sẽ bảo vệ nó.
5. **Khóa lược đồ hai nhịp.** Chỉ mục chưa chốt ở 4.1: lập nháp, chốt ở 4.3 khi đã có truy vấn thật.

**Xác nhận:** hỏi một câu xác nhận 3 quy ước (gộp với `[Giả định]` khác nếu có). Ghi ADR `4.1` cho quy
ước có phương án bị loại thật. Đặt 4.1 `Đã chốt`.

## 5. Bước 4.2 — Hợp đồng giao diện ở 3 đường biên (Mục 3)

**Chặn hai phản mẫu:** truyền ORM entity xuyên module hay trả thẳng ra API (đổi cột nội bộ làm gãy API,
dính phiên giao dịch giữa hai module); và ngập tài liệu hình thức (OpenAPI dài cho cả API đọc đơn
giản mà sót timeout bất định hay khóa lọc trùng).

**Bộ lọc:** đặc tả đầy đủ cho lệnh ghi, cổng module, cổng đối tác và sự kiện. API đọc đơn giản chỉ một
dòng trên bảng chỉ mục hợp đồng (mục 10).

**Biên 1 — API đồng bộ và cổng gọi đối tác.**
- Chiều vào: `Method + Path` (hay tên RPC); header bắt buộc: `Authorization`, `Idempotency-Key` cho mọi
  lệnh ghi nhạy cảm, `X-Trace-Id` nếu có; Request/Response DTO. Giao dịch có gọi đối tác phải phân
  biệt **kết quả đã chốt** (`200`/`201`, ví dụ `COMPLETED`) với **đã nhận nhưng đang chờ đối soát**
  (`202`, ví dụ `PROCESSING_PENDING_RECON`), để client không tạo lệnh mới gây chuyển đúp.
- Chiều ra: mỗi `System_Ext` nằm sau một **cổng nội bộ `*Port`** dùng kiểu dữ liệu của hệ thống
  (lớp Adapter cài cổng mới lo dịch sang định dạng của đối tác). Cổng thực hiện việc ghi hay thanh toán
  **bắt buộc** trả kiểu phân nhánh có ít nhất 3 kết cục: `ACK_*` (đã xử lý, kèm mã tham chiếu đối tác),
  `NACK_*` (từ chối rõ ràng, an toàn để giải tỏa), `UNKNOWN_TIMEOUT` (đứt kết nối, hết thời gian chờ,
  lỗi cổng trung gian: chưa biết đối tác đã ghi nhận chưa → giữ nguyên tài nguyên giữ tạm, chờ tra soát
  theo vòng đời Bước 2). Không trả `boolean`, không ném ngoại lệ chung chung.

**Biên 2 — cổng module trong tiến trình.** Mỗi kênh `In-Process` của ma trận Bước 3 đi qua cổng công
khai của vùng đích (`<Vùng>ModuleFacade`). Chỉ truyền **Value DTO bất biến**, không ORM entity, không
phiên DB. Mỗi phương thức ghi kèm **gợi ý biên giao dịch**: mặc định mỗi lần gọi tự mở và tự
`COMMIT`/`ROLLBACK` một giao dịch ngắn trong schema của vùng đích, không kéo dài giao dịch xuyên schema
hay xuyên lời gọi mạng.

**Biên 3 — gói tin sự kiện / Outbox.** Tách vỏ chuẩn (`event_id`, `event_type` dạng
`<module>.<thực thể>.<động từ quá khứ>`, `schema_version`, `occurred_at` UTC, `producer_module`,
`partition_key` — thường là ID chủ thể để giữ thứ tự) và `payload`. Ghi rõ `deduplication_key`: phía
nhận lọc trùng vì Outbox gửi **ít nhất một lần** (Worker có thể gửi xong rồi sập trước khi đánh dấu).

**Khớp kiểu vật lý của 4.1** (Zero-Float trên đường truyền):

| Nhóm dữ liệu | Kiểu CSDL (4.1) | JSON (Biên 1, 3) | Cổng module (Biên 2) |
| :--- | :--- | :--- | :--- |
| Tiền | `numeric(19,4)` / `bigint` | chuỗi thập phân `"1500000.0000"` + `currency` (hay số nguyên đơn vị nhỏ nhất) | `Decimal` |
| Định danh | `uuid` / `bigint` | chuỗi; `bigint` cũng truyền dạng chuỗi (JavaScript chỉ chính xác tới 2^53) | `UUID` / `int64` |
| Thời điểm | `timestamptz` / `datetime(3)` | chuỗi ISO-8601 UTC | `Instant` |
| Trạng thái | `varchar` + `CHECK` | chuỗi in hoa khớp tập `CHECK` | kiểu liệt kê |

**Tách luật kiểm thực sang Mục 6:** hợp đồng chỉ giữ cấu trúc trường, bắt buộc hay tùy chọn và một
dòng `Error Hooks` liệt kê mã lỗi có thể phát sinh. Biểu thức kiểm thực, mã HTTP, `Retryable` nằm ở
`04-errors.md`.

**Tương tác:** tự tổng hợp hợp đồng nội bộ. Chỉ hỏi khi cần khớp tài liệu API có thật của đối tác, hay
quy ước truyền tải chung chưa rõ (ví dụ tiền dạng chuỗi hay số nguyên). Đặt 4.2 `Đã chốt` khi bảng chỉ
mục hợp đồng phủ hết kênh của ma trận Bước 3.

## 6. Bước 4.3 — Luồng tuần tự kỹ thuật, giao dịch, đồng thời, chỉ mục (Mục 4)

**Chỉ vẽ luồng trọng yếu:** (a) luồng ghi nhạy cảm đồng thời hay bảo vệ bất biến nhiều dòng; (b) luồng
phối hợp nhiều schema, nhiều container hay gọi `System_Ext`; (c) luồng Worker quét Outbox, quét hết
hạn. Bỏ qua đọc và CRUD đơn giản. Mỗi bất biến chuyển từ 4.1 sang phải có luồng bảo vệ nó.

**Năm vai trò `participant`** (thay cho `C4Component`; khoảng 4–7 cột mỗi sơ đồ; cấm tên tùy hứng
như `Manager`, `Helper`, `Processor`):
1. `*Handler` (hay `*Controller`) — nhận request, giải mã, kiểm thực tầng 1 (`VAL_*`) **trước khi chạm
   DB**, gọi `*UseCase`, đóng gói kết quả hay vỏ lỗi.
2. `*UseCase` (hay `*AppService`) — điều phối kịch bản của module, quyết định lúc mở, đóng giao dịch,
   gọi `*Repo` của vùng mình, `*Facade` của vùng khác, `*Port` ra đối tác. Logic miền thuần trong bộ
   nhớ gộp vào cột này (mũi tên tự gọi hay ghi chú); chỉ tách `*RuleEngine` khi có bộ máy luật lớn thật.
3. `*Facade` — cổng công khai của vùng khác trong cùng tiến trình, đúng tên ở Biên 2.
4. `*Repo` — truy cập **đúng một schema**, ghi tên schema trong nhãn (`LedgerRepo (ledger)`); thể hiện
   khóa dòng, cộng tổng kiểm tra, chèn và cập nhật. Không `*Repo` nào truy vấn xuyên hai schema.
5. `*Port` (bọc `System_Ext`, đúng tên ở Biên 1) và `*Poller` hay `*Sweeper` (Worker chạy theo chu kỳ).

**Giao dịch ngắn, tách mạng khỏi khóa DB.** Mỗi giao dịch cục bộ đóng trong một khung `rect`, dòng
đầu là `Note over …: TX n (<schema>) — <việc>`. **Không bao giờ** để khung `rect` của giao dịch bao
lời gọi `*Port`: đối tác chậm 5–30 giây sẽ treo kết nối và khóa dòng, cạn connection pool. Mẫu chuẩn:
1. giao dịch ngắn chốt bản ghi chống trùng `IN_PROGRESS`, khóa dòng kiểm bất biến, ghi trạng thái giữ
   chỗ (thực thể Nhóm 2, ví dụ khoản giữ `HELD`) rồi `COMMIT` ngay;
2. gọi `*Port` ngoài mọi giao dịch, timeout chặt;
3. giao dịch ngắn theo kết cục: `ACK_*` → quyết toán và **chèn `outbox_events` trong cùng giao dịch**
   (nguyên tử, không cần giao dịch phân tán); `NACK_*` → giải tỏa, đóng lệnh thất bại;
   `UNKNOWN_TIMEOUT` → **không tự giải tỏa**, chuyển lệnh sang chờ tra soát, trả `202`.

**Kiểm soát đồng thời.** Ghi bảng "Kiểm soát đồng thời" ở đầu `04-flows.md` (mục 11):

| Bài toán | Cơ chế | Trên `sequenceDiagram` | Bổ sung ngược về 4.1 |
| :--- | :--- | :--- | :--- |
| Nhiều luồng cùng trừ hay giữ trên một chủ thể (bất biến cộng gộp) | Khóa bi quan `SELECT … FOR UPDATE` trên dòng cha | Xếp hàng trên ID chủ thể trong giao dịch ngắn | Chỉ mục tra nhanh các dòng con đang hiệu lực |
| Sửa hồ sơ ít va chạm (chống mất cập nhật) | Khóa lạc quan, cột `version` | `UPDATE … SET version = version + 1 WHERE id = ? AND version = ?`; 0 dòng → lỗi xung đột | Thêm `int version "NOT NULL, DEFAULT 1"` vào bảng đó |
| Nhiều Worker cùng quét hàng đợi hay khoản hết hạn | `FOR UPDATE SKIP LOCKED` + `LIMIT n` | Mỗi Worker bốc một lô khác nhau | Chỉ mục khớp điều kiện chờ và thứ tự quét |
| Hai request trùng tới cùng lúc | `INSERT … ON CONFLICT` / `UK` | Chèn bản ghi chống trùng đầu giao dịch đầu | Dựa trên `UK` đã khóa ở 4.1 |

**Nhánh lỗi.** Dùng `alt` / `else` cho các nhánh đụng khóa chống trùng, thiếu điều kiện bất biến,
`NACK_*`, `UNKNOWN_TIMEOUT`; ghi mã lỗi tượng trưng và gợi ý `Retryable` ngay trên nhánh.

**Chốt chỉ mục (khép Mục 2).** Trích mọi truy vấn không đi theo khóa chính trên các sơ đồ để lập
bảng chỉ mục (mục 9). Truy vấn theo khóa chính hay cột đã có `UK` thì không cần chỉ mục mới. Thích
ứng hệ quản trị:
- PostgreSQL, SQL Server, SQLite: ưu tiên **chỉ mục một phần** (`WHERE status = 'PENDING'`) cho hàng
  đợi và bảng giữ tạm, để bản ghi đã xong không nằm trong cây chỉ mục;
- MySQL, MariaDB (không có chỉ mục một phần): **chỉ mục tổ hợp** đặt cột trạng thái lên đầu, ví dụ
  `(status, next_retry_at, created_at)`, kết hợp hạn dọn để cây không phình.
Không đánh chỉ mục thừa trên bảng chỉ ghi thêm. Luồng nào chọn khóa lạc quan thì **bổ sung ngược** cột
`version` vào bảng đó trên `erDiagram` Chặng 3.

**Từ điển Tầng 3:** dưới mỗi `sequenceDiagram`, một bảng ngắn cho lệnh, sự kiện, tham số kỹ thuật chỉ
xuất hiện trong sơ đồ đó (mục 11). Tham số kỹ thuật (timeout, số lần thử, chu kỳ quét, kích thước lô)
chốt con số ở đây.

**Xác nhận:** sau khi vẽ xong, hỏi một câu xác nhận gọn: cơ chế khóa từng bài toán, cột `version` đã
bổ sung, bảng chỉ mục. Ghi ADR `4.3` cho ngã rẽ có phương án bị loại thật. Đặt 4.3 `Đã chốt`.

## 7. Bước 4.4 — Tài liệu kiểm thực, mã lỗi & ngoại lệ (Mục 6), đóng sổ

**Ba tầng bảo vệ, mỗi tầng một chỗ trong code:**
- **Tầng 1 — `VAL_*`** (ở `*Handler`, trước khi chạm connection pool): định dạng UUID, độ dài chuỗi khớp
  cột `varchar_N` của 4.1, tiền dạng chuỗi thập phân `> 0`, mã danh mục, header `Idempotency-Key`. Sai
  thì `400` kèm `field_errors` chỉ từng trường.
- **Tầng 2 — `DOM_*`** (trong `*UseCase` / `*Facade`, sau khi đọc và khóa dữ liệu): mỗi `INV-*` và mỗi
  điều kiện chắn `[…]` trên `stateDiagram-v2` của Bước 2 ánh xạ về một mã `DOM_*`.
- **Tầng 3 — `TECH_*` / `EXT_*`** (va chạm kỹ thuật của 4.1 và 4.3):
  - gửi trùng `Idempotency-Key` khi lệnh gốc **đã xong** → không báo lỗi, trả lại nguyên kết quả đã lưu;
  - trùng khi lệnh gốc **đang chạy** → `409`, `TECH_IDEMPOTENCY_IN_PROGRESS`, `YES_SAME_KEY`;
  - trùng key nhưng khác `request_hash` → `422`, `TECH_IDEMPOTENCY_MISMATCH`, `NO`;
  - lệch `version` hay hết thời gian chờ khóa dòng → `TECH_CONCURRENCY_CONFLICT`;
  - đối tác `UNKNOWN_TIMEOUT` → `202` kèm `EXT_*_TIMEOUT_PENDING`, không bao giờ `500` mù (client tưởng
    lệnh chưa chạy rồi tạo lệnh mới bằng key mới).

**Vỏ lỗi thống nhất** (`error_code`, `message`, `retryable`, `retry_after_ms`, `trace_id`,
`field_errors`). Bộ lọc ngoại lệ toàn cục ghi log nội bộ kèm `trace_id` và chỉ trả ra vỏ sạch. **Cấm**
lộ thông báo thô của driver SQL (tên schema, bảng, constraint), stack trace, hay nguyên văn lỗi của đối
tác.

**`Retryable`:** `NO` | `YES_SAME_KEY` (gửi lại đúng key cũ) | `YES_BACKOFF` (thử lại sau, giãn cách),
kèm **trạng thái để lại dưới DB**: chưa mở giao dịch / rollback sạch / commit `FAILED` và lưu kết quả
chống trùng / giữ nguyên khoản giữ chờ tra soát.

**Khớp 3 chiều.** Mỗi mã lỗi của `04-errors.md` khớp 1–1 với: `INV-*` / điều kiện chắn của Bước 2; dòng
`Error Hooks` của `04-contracts.md`; nhánh `alt`/`else` của `04-flows.md`. Mã nào chỉ xuất hiện một
phía là thiếu.

**Đóng sổ câu hỏi treo** (mục 13), đặt 4.4 `Đã chốt`, rồi cổng duyệt (mục 3c).

## 8. Quy chuẩn `erDiagram` Chặng 3

```mermaid
erDiagram
    accounts ||--o{ balance_holds : "account_id (FK)"
    accounts ||--o{ ledger_entries : "account_id (FK)"

    accounts {
        uuid account_id PK "Nhóm 1: ACCOUNT"
        varchar_32 account_number UK "NOT NULL"
        uuid customer_id "NOT NULL, Ref: profile.customers (No FK)"
        numeric_19_4 posted_balance "NOT NULL, DEFAULT 0, CHECK >= 0"
        varchar_16 status "NOT NULL, CHECK IN (ACTIVE, FROZEN, CLOSED)"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    balance_holds {
        uuid hold_id PK "Nhóm 2: BALANCE_HOLD"
        uuid account_id FK "NOT NULL"
        numeric_19_4 held_amount "NOT NULL, CHECK > 0"
        varchar_32 status "NOT NULL, CHECK IN (HELD, SETTLED, RELEASED)"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    ledger_entries {
        uuid entry_id PK "Nhóm 1: LEDGER_ENTRY, chỉ ghi thêm"
        uuid account_id FK "NOT NULL"
        numeric_19_4 amount "NOT NULL, CHECK > 0"
        timestamptz posted_at "NOT NULL"
    }
```

- Mỗi schema một khối, đặt dưới tiêu đề `## Schema \`<schema>\` — erDiagram Chặng 3`.
- **Thuộc tính:** `<kiểu> <cột> [PK|FK|UK] "<ràng buộc, chú thích>"`. Kiểu viết `numeric_19_4`,
  `varchar_32`, `timestamptz`, `uuid`, `bigint`, `int`, `boolean`, `text`, `jsonb`, `date`… — không
  ngoặc, không dấu phẩy. Kiểu tiền là `numeric_*` hay `bigint`, không bao giờ `float`, `double`, `real`.
- **Khóa chính:** mỗi bảng đúng một cột `PK` (khóa ghép thì `PK` trên từng cột); chú thích của cột `PK`
  mở đầu `Nhóm 1: <THỰC THỂ>`, `Nhóm 2: <THỰC THỂ>` (tên chuẩn của Chặng 2) hay `Nhóm 3: <MẦM>`. Nhờ vậy
  mỗi thực thể Chặng 2 khớp đúng một bảng. Bảng chỉ ghi thêm ghi thêm chữ `chỉ ghi thêm`.
- **Khóa ngoại** chỉ trong cùng schema; nhãn quan hệ là tên cột khóa ngoại kèm `(FK)`. Tham chiếu sang
  schema khác là cột thường có `Ref: <schema>.<bảng> (No FK)`.
- `status`: `varchar_N` + `CHECK IN (…)` liệt kê đúng tập trạng thái của vòng đời Bước 2.
- Ngay dưới mỗi sơ đồ, không cần bảng giải thích cột: chú thích đã đủ.

## 9. Quy chuẩn bảng chỉ mục & vòng đời bảng Nhóm 3

Đầu ra #2 gồm hai bảng ở cuối `04-data.md`:

| Bảng | Chỉ mục & cột / điều kiện | Loại | Truy vấn nguồn |
| :--- | :--- | :--- | :--- |
| `ledger.balance_holds` | `idx_holds_active_by_acc (account_id) WHERE status IN ('HELD', 'EXPIRED_PENDING_RECON')` | Một phần | `04-flows.md` Luồng 1, bước tổng khoản giữ |

| Bảng Nhóm 3 | Định nghĩa | Hạn dọn (Retention) | Cách dọn |
| :--- | :--- | :--- | :--- |
| `payment.idempotency_records` | Sổ chống trùng lệnh ghi theo `Idempotency-Key` | 48 giờ sau `expires_at` | `IdempotencyCleanupPoller` xóa theo lô |

- Cột **Bảng** ghi `<schema>.<bảng>`. Cột **Loại**: `B-Tree`, `Một phần`, `Tổ hợp`, `Một phần tổ hợp`,
  `Duy nhất`. Hệ quản trị không có chỉ mục một phần (MySQL, MariaDB) thì không dùng loại `Một phần`.
- Cột **Truy vấn nguồn** trỏ tới luồng trên `04-flows.md` (`Luồng N`) và việc dùng nó.
- Mỗi bảng có chú thích `Nhóm 3:` trên `erDiagram` có đúng một dòng ở bảng thứ hai, cột Hạn dọn không
  trống.

## 10. Quy chuẩn tài liệu hợp đồng

`04-contracts.md` mở đầu bằng **bảng chỉ mục hợp đồng**, mỗi hợp đồng một dòng:

| Mã | Biên | Hợp đồng | Loại | Nơi cài | Kênh Bước 3 | Error Hooks |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `C-01` | 1A | `POST /api/v1/transfers` | Lệnh ghi | Online Core API (`PAYMENT`) | `OQ-02` | `VAL_INVALID_TRANSFER_AMOUNT`, `DOM_INSUFFICIENT_FUNDS` |

- **Biên:** `1A` (API vào), `1B` (cổng đối tác), `2` (cổng module), `3` (sự kiện). **Loại:** `Lệnh ghi`,
  `Đọc` (chỉ một dòng, không khối chữ ký), `Cổng đối tác`, `Cổng module`, `Sự kiện`.
- **Kênh Bước 3:** dòng ma trận Giao tiếp mà hợp đồng hiện thực (`` `PAYMENT → LEDGER` ``, `OQ-xx`, hay
  `` `PAYMENT → Mạng Liên ngân hàng` ``). Mỗi kênh `In-Process` có ít nhất một hợp đồng Biên 2; mỗi hệ
  thống ngoài có ít nhất một hợp đồng Biên 1B; mỗi sự kiện Outbox có một hợp đồng Biên 3.
- **Error Hooks:** mã lỗi cách nhau bằng dấu phẩy, hay `Không`.
- Sau bảng là các khối chữ ký, ký pháp **kiểu TypeScript trung lập** cho mọi dự án (người dùng chốt
  ngày 2026-12-20): ` ```typescript ` cho Biên 1, 2; ` ```json ` cho Biên 3. Khối `typescript` mở đầu
  bằng dòng chú thích `// [C-01] …` trùng mã trên bảng; khối `json` có khóa `"_comment"` mở đầu bằng
  `[C-04]`. Một khối có thể chứa nhiều hợp đồng, mỗi hợp đồng một dòng `// [C-xx]`. Tiền là `string` (JSON) hay `Decimal` (Biên 2),
  không bao giờ `number`. Cổng đối tác có kiểu kết quả gồm `UNKNOWN_TIMEOUT`. Biên 2 không có kiểu
  tên `*Entity`, `*Repository`, `Session`, `EntityManager`.

## 11. Quy chuẩn `sequenceDiagram` và Từ điển Tầng 3

`04-flows.md` mở đầu bằng bảng "Kiểm soát đồng thời" (mục 6), cột thêm **Luồng** và **Bảng & cột**
(ví dụ `` `ledger.accounts` FOR UPDATE ``, `` `profile.beneficiaries.version` ``). Rồi mỗi luồng một mục
`## Luồng N — <tên>`, gồm một dòng mục đích (luồng nhóm (a), (b) hay (c) nào, bảo vệ `INV-*` nào), sơ đồ,
và bảng Từ điển Tầng 3.

```mermaid
sequenceDiagram
    autonumber
    participant H as PaymentHandler
    participant U as TransferUseCase
    participant PR as PaymentRepo (payment)
    participant IP as InterbankTransferPort
    H->>U: createTransfer(key, dto)
    rect rgb(235, 245, 255)
        Note over U,PR: TX 1 (payment) — chống trùng, tạo lệnh
        U->>PR: insertIdempotencyRecord(IN_PROGRESS)
        U->>PR: insertTransferOrder(FUNDS_HELD)
    end
    Note over U,IP: Ngoài giao dịch — không giữ khóa khi gọi mạng
    U->>IP: dispatchTransfer(order)
    alt ACK_SETTLED
        U-->>H: 200 COMPLETED
    else UNKNOWN_TIMEOUT
        U-->>H: 202 EXT_INTERBANK_TIMEOUT_PENDING (YES_SAME_KEY)
    end
```

- `participant X as <Tên><Hậu tố>`; hậu tố là một trong `Handler`, `Controller`, `UseCase`,
  `AppService`, `Facade`, `Repo`, `Port`, `Poller`, `Sweeper`, `RuleEngine`. Nhãn của `*Repo` có tên
  schema trong ngoặc. Từ 2 tới 7 cột.
- Mỗi giao dịch một khung `rect`, dòng đầu `Note over …: TX n (<schema>) — <việc>`. Khung `rect` không
  chứa lời gọi tới `*Port`.
- Nhãn mũi tên ngắn: tên hàm và tham số chính, hay mã kết quả. Mã lỗi viết đúng tên ở `04-errors.md`.
  Không dùng dấu `;` trong nhãn hay ghi chú (Mermaid coi là xuống dòng). Giao dịch một câu lệnh có thể
  ghi gọn trên nhãn mũi tên: `U->>PR: TX 3 (payment) — markPublished(event_id)`.
- **Từ điển Tầng 3** ngay dưới sơ đồ (người dùng chốt ngày 2026-12-20):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `INTERBANK_TIMEOUT` | Tham số kỹ thuật | Chờ phản hồi Mạng Liên ngân hàng tối đa 10 giây | `HOLD_TTL` (Tầng 2, `LEDGER`) |

  Loại: `Lệnh`, `Sự kiện`, `Tham số kỹ thuật`. Không định nghĩa lại khái niệm đã có ở Tầng 1–2; con số
  nghiệp vụ đã có ở tầng trên thì trỏ về, không chép.

## 12. Quy chuẩn tài liệu mã lỗi

`04-errors.md` là **file riêng** (không gộp vào `04-contracts.md`), gồm 3 phần:
1. **Vỏ lỗi thống nhất:** một khối ` ```json ` có đủ `error_code`, `message`, `retryable`,
   `retry_after_ms`, `trace_id`, `field_errors`; kèm luật chống lộ thông tin nội bộ.
2. **Bảng 6A — kiểm thực đầu vào (tầng 1):**

| Hợp đồng nguồn | Trường / header | Quy tắc (trước khi mở giao dịch) | Mã lỗi |
| :--- | :--- | :--- | :--- |
| `C-01` | `amount` | Chuỗi thập phân, `> 0`, tối đa 4 chữ số thập phân | `VAL_INVALID_TRANSFER_AMOUNT` |

3. **Bảng 6B — mã lỗi nghiệp vụ và kỹ thuật (tầng 2, 3):**

| Mã lỗi | Tầng & vết nguồn | Mã biên | Retryable | Trạng thái để lại dưới DB |
| :--- | :--- | :--- | :--- | :--- |
| `DOM_INSUFFICIENT_FUNDS` | Tầng 2 — `INV-LEDGER-01` (Luồng 1) | `422` | `NO` | Rollback TX 2; lệnh `FAILED`, lưu kết quả chống trùng |

- Mã lỗi `UPPER_SNAKE_CASE` mở đầu `VAL_`, `DOM_`, `TECH_` hay `EXT_`. Bảng 6A chỉ có `VAL_*`; mã `VAL_*`
  không nằm ở 6B. Mỗi mã một dòng duy nhất trong cả tài liệu.
- Cột **Tầng & vết nguồn** của `DOM_*` ghi mã `INV-*` hay điều kiện chắn (`[Guard] <vòng đời>: …`).
- Cột **Retryable** là `NO`, `YES_SAME_KEY` hay `YES_BACKOFF`.

## 13. Câu hỏi treo, đóng sổ và bàn giao lập trình

**Trạng thái câu hỏi treo** thêm giá trị thứ ba `Hoãn — <lý do>` (người dùng chốt ngày 2026-12-20,
tương ứng "Deferred Backlog"): việc người dùng chọn để phiên bản sau, nằm ngoài hồ sơ thiết kế này.
- Câu chặng `Bước 4` được đóng ngay ở bước con giải nó: `Đã giải quyết — <file>: <phần tử>` (ví dụ
  `04-flows.md: Luồng 2`, `04-data.md: ledger.balance_holds`).
- **Đóng sổ ở 4.4:** không còn câu `Mở` nào, ở mọi chặng. Câu còn `Mở` của Bước 1–3 (người dùng từng để
  treo) được hỏi ở cổng bằng câu lựa chọn: mở lại bước đó (`foundations.md` mục 2) hay `Hoãn`. Không
  tự đặt `Hoãn` thay người dùng.

**Bàn giao lập trình** (người dùng chốt ngày 2026-12-20). Ngay sau khi người dùng duyệt Bước 4, thêm
mục `## Bàn giao lập trình` vào `README.md` từ mẫu `README-handoff.md`:
- thứ tự đọc hồ sơ khi viết code (`04-data.md` → `04-contracts.md` → `04-flows.md` → `04-errors.md`,
  rồi `adr.md`, `03-architecture.md`, file vùng khi cần nghĩa nghiệp vụ);
- các ràng buộc ADR phải giữ (mỗi ADR một dòng: mã và ràng buộc xuống code);
- các câu treo đã `Hoãn`;
- lời nhắc mở **phiên mới** để viết code (Phase Reset: ngữ cảnh sạch, chỉ nạp hồ sơ đã khóa).
Rồi dừng. Skill không viết code; phiên viết code đọc mục này là biết bắt đầu từ đâu.

## 14. Rào chắn cứng

Trong Bước 4, **không được**:
1. vẽ `C4Component`, `classDiagram`, viết pseudocode, OpenAPI YAML dài, test plan hành chính;
2. giữ hộp `*_REF` trên Chặng 3, tạo khóa ngoại xuyên schema, thiết kế `JOIN` hay ghi xuyên schema;
3. dùng `float`, `double` hay JSON `number` cho tiền; truyền ORM entity hay phiên DB qua cổng module
   hay ra API ngoài;
4. để khung giao dịch bao lời gọi mạng tới `System_Ext`;
5. gộp tài liệu mã lỗi vào tài liệu hợp đồng;
6. tạo hay sửa mã nguồn, chạy script migration trước khi người dùng duyệt cổng cuối Bước 4 — kể cả sau
   khi duyệt, skill chỉ ghi mục bàn giao rồi dừng.

## 15. Checklist 10 tiêu chí, script kiểm & script render

Chạy **ở gốc dự án**:

```
python "<skill>/scripts/check_step4.py" docs/design             # trong lúc làm
python "<skill>/scripts/check_step4.py" docs/design --gate      # sau khi đặt Bước 4 "Chờ duyệt"
python "<skill>/scripts/render_check.py" docs/design --only "04-*" --serve 0
```

Script kiểm chặt dần theo mục tiến độ như Bước 3: phần của bước con chưa làm không bị báo (kể cả chỗ
trống mẫu), đang làm thì WARN, đã chốt (hay `--gate`) thì FAIL. Script chạy lại script kiểm Bước 3 (và
qua đó Bước 2): tài liệu trước phải vẫn đạt; WARN còn lại hiện thành INFO. Cách đọc kết quả và dùng
script render: như `step-1-context.md` mục 9 (chạy nền, mở đúng địa chỉ trên dòng `Mở http://…`).

| # | Tiêu chí | Script kiểm | Claude tự xét |
| :--- | :--- | :--- | :--- |
| 1 | Mỗi schema một `erDiagram` Chặng 3 đúng cú pháp; không `*_REF`, không khóa ngoại xuyên schema | Đủ schema của bảng Cư trú; cú pháp; không hộp `_REF`; kiểu không ngoặc; mỗi bảng có `PK`; mỗi thực thể Chặng 2 khớp một bảng; mỗi `_REF` của Chặng 2 thành cột `Ref: … (No FK)`; tiền không kiểu số thực | Kiểu và độ dài cột hợp dữ liệu thật |
| 2 | Mọi mầm Nhóm 3 thành bảng `Nhóm 3:` có hạn dọn | Mỗi mầm ở ma trận Bước 3 có bảng đúng schema; mỗi bảng Nhóm 3 có dòng vòng đời, hạn dọn không trống | Hạn dọn hợp nhu cầu tra soát |
| 3 | Mọi `INV-*` được bảo vệ bằng DDL hay khóa + giao dịch | Mỗi `INV-*` của Bước 2 có dòng ở bảng Bảo vệ bất biến; dòng chuyển 4.3 có luồng trên `04-flows.md` nhắc mã đó | Cơ chế thật sự chặn được vi phạm |
| 4 | Hợp đồng 3 biên đúng Zero-Float, UTC, Value DTO, `UNKNOWN_TIMEOUT` | Bảng chỉ mục hợp đồng; tiền không `number`; mỗi `*Port` có `UNKNOWN_TIMEOUT`; Biên 2 không lộ entity; sự kiện có vỏ chuẩn và `deduplication_key`; phủ kênh `In-Process`, hệ thống ngoài | Hợp đồng đủ cho luồng thật |
| 5 | `sequenceDiagram` đúng 5 hậu tố, khung `rect` cho giao dịch ngắn, tách gọi mạng | Hậu tố `participant`, số cột, `rect` không chứa lời gọi `*Port`, `*Repo` ghi schema, có Từ điển Tầng 3 | Chọn đúng luồng trọng yếu |
| 6 | Bảng dùng khóa lạc quan có cột `version` | Dòng "Kiểm soát đồng thời" dùng `version` → bảng đó có cột `version` | — |
| 7 | Chỉ mục dẫn chiếu truy vấn thật, không thừa | Mỗi dòng chỉ mục có bảng thật và trỏ tới một luồng; không loại `Một phần` trên MySQL, MariaDB; cảnh báo chỉ mục trên bảng chỉ ghi thêm | Chỉ mục thật sự cần |
| 8 | Tài liệu mã lỗi là file riêng, đủ vỏ, 6A, 6B | `04-errors.md` có vỏ JSON đủ khóa, 6A chỉ `VAL_*`, 6B có `Retryable` hợp lệ; `04-contracts.md` không chứa bảng mã lỗi | Thông điệp lỗi không lộ nội bộ |
| 9 | Mã lỗi khớp 3 chiều | Mã trong `Error Hooks` và `04-flows.md` có ở `04-errors.md`; mỗi `INV-*` có mã `DOM_*` trỏ về nó; mã mồ côi (WARN) | Điều kiện chắn của vòng đời cũng có mã |
| 10 | Câu hỏi treo đóng sổ | `--gate`: không còn câu `Mở`; `Hoãn` có lý do; sau khi duyệt có mục "Bàn giao lập trình" | — |

Script còn báo `[Giả định]` (WARN), `(Claude đề xuất)` (INFO; WARN nếu còn sót sau khi duyệt), chỗ
trống mẫu, khối `C4Component`, `classDiagram`, trạng thái Bước 3 phải đã duyệt, 4.4 phải `Đã chốt` khi
xin duyệt.

## 16. Năm sợi dây xuyên 4 bước

Bước 4 là chỗ năm sợi dây của quy trình khép lại. Ở cổng, rà nhanh từng sợi:
1. **Tiến hóa thực thể:** Chặng 1 (Bước 1) → Chặng 2 mỗi vùng, Nhóm 1–2, hộp `_REF` (Bước 2; Bước 3 giữ
   nguyên, chỉ đặt mầm Nhóm 3) → Chặng 3 mỗi schema (Bước 4: xóa `_REF`, cấy Nhóm 3, kiểu, khóa, chỉ mục).
2. **Từ điển:** Tầng 1 (Bước 1) → Tầng 2 mỗi vùng (Bước 2) → định nghĩa bảng Nhóm 3 ở bảng vòng đời và
   Từ điển Tầng 3 dưới từng luồng (Bước 4); không làm nhiễu Từ điển nghiệp vụ.
3. **Bất biến `INV-*`:** phát biểu (Bước 2) → một chủ ghi, kho ACID (Bước 3) → DDL, khóa + giao dịch,
   mã `DOM_*` (Bước 4).
4. **ADR:** ghi cuốn chiếu từ 3.1; Bước 4 ghi tiếp `4.x` và không gợi ý lại phương án đã loại.
5. **Câu hỏi treo:** van phạm vi ở Bước 1–2 → giải ở tầm kiến trúc (Bước 3) → giải ở tầm vật lý, luồng
   (Bước 4) → đóng sổ, bàn giao lập trình.

## 17. Ví dụ đầy đủ

`assets/examples/banking/` đã qua cả 4 bước: `04-data.md` (4 schema), `04-contracts.md`,
`04-flows.md`, `04-errors.md`, ADR `4.x`, câu hỏi treo đã đóng sổ, mục "Bàn giao lập trình". Không chép
nội dung nghiệp vụ hay lựa chọn công nghệ của ví dụ sang dự án khác.
