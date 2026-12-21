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
khi được duyệt, mục "Bàn giao lập trình" trong `README.md` và khối "Luật dùng từ điển khi triển khai"
trong `CLAUDE.md` ở gốc dự án (mục 13). Bốn file đầu ra, các mục và luật dùng từ điển do người dùng chốt
ngày 2026-12-20. Mẫu: `assets/templates/step-4/` — `04-data.md`,
`04-contracts.md`, `04-flows.md`, `04-errors.md`, `README-progress.md`, `README-handoff.md`,
`CLAUDE-glossary-rule.md`, `CLAUDE-design-sync-rule.md`.

**Chia file theo thư mục (hạng Mở rộng).** Ở hạng Mở rộng, file nào trong bốn file `04-*.md` dài quá
khoảng 600 dòng (thường `04-data.md` khi có từ 6 schema, `04-contracts.md` khi có nhiều container) thì
thay file đó bằng **thư mục cùng tên** (`04-data/`, `04-contracts/`…), mỗi phần một file:
- Tên file con có số đầu cho thứ tự đọc: `00-chung.md` giữ phần chung (quy ước vật lý, bảng chỉ mục hợp
  đồng, vỏ lỗi…), rồi `10-<schema>.md`, `20-<schema>.md`… hay theo biên, theo hệ thống con.
- Bảng dùng chung (Bảo vệ bất biến, Chỉ mục vật lý, bảng chỉ mục hợp đồng, Bảng 6B…) có thể chia vào từng
  file con, **giữ đúng dòng tiêu đề bảng**.
- Con trỏ ghi đường dẫn file con: `04-data/20-ledger.md: ledger.holds`, `04-contracts/10-api.md: C-03`.
- Không giữ song song cả `04-data.md` lẫn `04-data/`: có file thì script đọc file.

Script kiểm Bước 4 ghép các file con theo thứ tự tên rồi kiểm như một file, báo lỗi theo đường dẫn file
con. Mục "Bàn giao lập trình" liệt kê thư mục (`04-data/`) thay cho tên file. Dưới hạng Mở rộng thì giữ
bốn file.

## 3. Trình tự chạy Bước 4

```mermaid
flowchart TD
    IN(["Bước 3 đã duyệt"])
    A1["4.1: suy ra lược đồ vật lý từng schema"]
    Q1{"Xác nhận quy ước vật lý chung?"}
    A2["4.2: hợp đồng ở 3 đường biên"]
    A3["4.3: sequenceDiagram, giao dịch, khóa, chỉ mục"]
    Q3{"Xác nhận cơ chế khóa?"}
    A4["4.4: tài liệu mã lỗi, khớp 3 chiều, đóng sổ"]
    GATE(["Cổng duyệt cuối Bước 4"])
    CODE(["Bàn giao lập trình ở phiên mới"])
    IN --> A1 --> Q1
    Q1 -- "Đồng ý hoặc đổi" --> A2 --> A3 --> Q3
    Q3 -- "Đồng ý" --> A4 --> GATE --> CODE
    Q3 -- "Đổi cơ chế" --> A3
    A3 -. "Cột version, chỉ mục, bảng chiếm chỗ" .-> A1
    A2 -. "Cột mã đối tác, bảng chống trùng" .-> A1
```

**a. Vào bước.** Chỉ bắt đầu khi Bước 3 `Đã duyệt` (hạng Gọn: Bước 3 `Chờ duyệt`, chung cổng với Bước 4). Mở đầu theo `foundations.md` mục 3.0 (nói rõ đây
là bước cuối, có tối đa hai câu xác nhận ngắn và cổng duyệt cuối; câu xác nhận nào không có gì để hỏi
thì bỏ, ví dụ không có bài toán khóa đồng thời). Đọc `03-architecture.md`, `adr.md`, các
file vùng (`erDiagram` Chặng 2, vòng đời, Bảng Bất biến, Từ điển Tầng 2), `glossary.md`,
`open-questions.md`. Rồi:
- đặt Bước 4 `Đang làm`, điền cột Tài liệu `[Dữ liệu](04-data.md) · [Hợp đồng](04-contracts.md) ·
  [Luồng](04-flows.md) · [Mã lỗi](04-errors.md)`, chèn mục "Tiến độ Bước 4" từ `README-progress.md`
  (từ dòng tiêu đề trở xuống, không chép khối chú thích);
- tạo 4 file từ mẫu. Chỗ trống `{{…}}` ở mục của bước con chưa làm cứ để nguyên, script không báo;
- `adr.md` còn tiêu đề cột cuối `Ràng buộc xuống Bước 4` thì đổi thành `Ràng buộc xuống Bước 4 & code`
  (ADR `4.x` ràng buộc thẳng xuống code);
- mỗi câu treo chặng `Bước 4` còn `Mở` được gán bước con sẽ giải nó: cột Chặng thành
  `Bước 4 (4.x) — …` (script dựa vào đó để nhắc đóng câu khi bước con chốt).
Phiên mới làm tiếp Bước 4 đọc dòng `Đang chờ người dùng:` và `Ghi chú cho bước con sau:` **của mục
Tiến độ Bước 4**; dòng cùng tên ở mục tiến độ của bước đã duyệt không còn dùng. Ghi chú dài thì viết
thành danh sách ngay dưới dòng đó.

**Ngưỡng dựng nháp.** 4.1 dựng nháp `erDiagram` Chặng 3 của mọi schema ngay khi vào bước: mọi biến số
đã khóa ở Bước 2–3, chỉ còn 3 quy ước chung. Quy ước nào chưa biết thì dựng theo khuyến nghị và gắn
`[Giả định]` ở bảng Quy ước vật lý chung.

**b. Điểm dừng giữa bước** (người dùng chốt ngày 2026-12-20). Mỗi điểm là một câu hỏi lựa chọn;
quyết định có phương án bị loại thật thì ghi ADR `4.x`; không ghi nhật ký cổng duyệt:
- **4.1 — xác nhận nhanh 3 quy ước vật lý chung** (mục 4), chỉ hỏi quy ước chưa chốt từ trước.
- **4.2 — hỏi khi cần** đối chiếu tài liệu API có thật của hệ thống ngoài (mục 5).
- **Sau 4.3 — một câu xác nhận gọn** về cơ chế khóa có hệ quả người dùng thấy được (ai thắng khi hai người
  cùng giữ một chỗ, lúc nào báo "đã có người sửa trước"), trước khi viết tài liệu mã lỗi dựa trên chúng.
  Cột `version` và bảng chỉ mục Claude tự chốt, chỉ báo trong tin "Đã cập nhật": người dùng không rành
  kỹ thuật không đánh giá được chúng.

Cập nhật mục tiến độ ngay khi trạng thái một bước con đổi. Bước con sau chỉ bắt đầu khi bước trước
đã `Đã chốt`. **Sửa ngược** tài liệu của bước con đã chốt thì được, không mở lại nó, khi việc sửa là hệ
quả của quyết định ở bước con sau hay một chỗ sót rõ ràng; ghi từng chỗ vào tin "Đã cập nhật". Ví dụ:
- 4.2 → 4.1: cột giữ mã tham chiếu đối tác (mã hóa đơn, mã lịch), bảng chống trùng `idempotency_records`
  của schema có lệnh ghi (bảng Nhóm 3 chưa có mầm thì kèm ADR `4.2`);
- 4.3 → 4.1: cột `version`, chỉ mục, và bảng, cột hay giá trị `CHECK` phục vụ một cơ chế khóa (ví dụ
  bảng chiếm chỗ, mục 6) kèm ADR `4.3`;
- 4.3 → 4.2: bảng chọn khóa lạc quan thì hợp đồng ghi của nó mang trường `version` và Error Hooks thêm
  `TECH_CONCURRENCY_CONFLICT`; Nơi cài đổi theo ADR nơi chạy; thêm hợp đồng cho lệnh luồng cần;
- 4.3 bỏ bớt luồng 4.1 đã dự kiến khi bất biến của nó hóa ra chỉ cần trỏ hợp đồng (mục 4).
Chỉ ba quy ước vật lý chung và điều người dùng đã chọn mới phải hỏi lại khi đổi. **Đặt một bước con
`Đã chốt` thì đóng luôn câu treo chặng `Bước 4` mà nó giải** (mục 13); đừng để tới 4.4.

**Theo hạng và công tắc** (`foundations.md` mục 8). **Gọn**: vào bước khi Bước 3 đang `Chờ duyệt` (chung
cổng). Cổng cuối trình cả Bước 3 lẫn Bước 4, chạy script kiểm của cả hai với `--gate`; duyệt xong thì đặt
cả hai `Đã duyệt (YYYY-MM-DD)` và ghi một dòng nhật ký `Duyệt` với cột Bước `3+4`. Bốn file `04-*.md` vẫn
giữ (nâng hạng sau này không phải tách file); mục nào không có gì thì ghi `Không áp dụng`. **Giao dịch
nhạy cảm `Không`**: bảng Kiểm soát đồng thời và `04-flows.md` được ghi `Không áp dụng`, `Idempotency-Key`
là tùy chọn; `Có` thì bắt buộc như các mục dưới. **Mở rộng**: file quá dài thì chia theo thư mục, mục 2,
đoạn "Chia file theo thư mục".

**c. Cổng duyệt cuối Bước 4.** Khi 4.1–4.4 đã chốt: thủ tục `foundations.md` mục 4, chạy script kiểm
với `--gate` và **render lại mọi `04-*`** (4.4 hay thêm nhánh `alt` vào `04-flows.md`; đừng dựa vào lần
render sau 4.3). Phần trình bày thêm: số bảng mỗi schema, số hợp đồng mỗi biên, các luồng đã vẽ, số mã
lỗi mỗi tầng, ADR `4.x`, câu treo đã đóng và đã `Hoãn`, và một dòng báo trước: duyệt xong sẽ ghi luật
dùng từ điển và luật giữ thiết kế đồng bộ vào `CLAUDE.md` của dự án. Đây là cổng cuối của quy trình: sau khi
duyệt, ghi mục "Bàn giao lập trình" và hai khối luật (mục 13) rồi dừng.

**d. Phát hiện phải đổi kiến trúc của Bước 3** (thêm hay bỏ container, đổi kho, đổi cấp ranh giới của
một kênh): dừng và hỏi người dùng. Đồng ý thì **mở lại Bước 3** theo `foundations.md` mục 2: chỉ làm
lại phần bị đổi theo `step-3-architecture.md`, qua lại cổng duyệt Bước 3, rồi quay về bước con đang
dở. Bước 4 không tự sửa tài liệu Bước 3. Người dùng **chưa muốn mở lại ngay**: ghi Câu hỏi treo chặng
`Bước 3 — …`, cột Phát sinh `Bước 4 (4.x)`, ô câu hỏi nêu phần Bước 4 bị ảnh hưởng (mã hợp đồng, luồng);
viết tài liệu Bước 4 trung lập với điểm đó; hỏi lại ở cuối 4.4 (mục 13): mở lại Bước 3 hay `Hoãn`.
Script kiểm Bước 3 không báo câu treo này khi Bước 3 đã duyệt; script Bước 4 nhắc nó tới cổng.
Thêm một bảng Nhóm 3 chưa có mầm ở Bước 3 (ví dụ sổ lọc trùng phía nhận sự kiện, bảng chiếm chỗ)
**không** phải đổi kiến trúc: ghi ADR `4.x` nêu lý do.

**e. Phát hiện quy tắc Bước 2 hay tài liệu Bước 1 cần đổi** (bất biến thiếu, trạng thái thiếu trên
vòng đời): như `step-3-architecture.md` mục 3f — ghi Câu hỏi treo chặng `Bước 2 — …` hay
`Bước 1 — …`, viết tài liệu Bước 4 trung lập với điểm chưa chốt, hỏi ở cuối 4.4 (mục 13). Thuộc tính
nghiệp vụ thiếu trên Chặng 2 mà Chặng 3 cần (ví dụ giờ kết thúc để kiểm chồng giờ) thì không phải câu
treo: thêm cột, gắn `[Giả định]` ở chú thích cột, hỏi trong câu xác nhận 4.1. Chỉ khi nó đổi luật nghiệp
vụ mới ghi câu treo chặng `Bước 2`.

**f. Tách phiên.** Bước 4 dài (4 file, nhiều sơ đồ). Sau khi chốt 4.1 hay 4.2, nếu phiên đã dài thì
gợi ý mở phiên mới. Trước khi dừng giữa chừng, ghi câu đang chờ vào dòng `Đang chờ người dùng:`, dữ
kiện cho bước con sau vào dòng `Ghi chú cho bước con sau:`. Phiên mới mở đầu như `foundations.md`
mục 2.

**g. Yêu cầu mới lộ ra giữa bước** (người dùng nêu tính năng hay ràng buộc chưa có trong hồ sơ). Phân
loại trước khi làm:
- chỉ chạm chi tiết Bước 4 (một cột, một hợp đồng, một nhánh lỗi): làm luôn ở bước con đang làm;
- đổi kiến trúc: mục 3d; đổi luật Bước 2 hay phạm vi Bước 1: mục 3e;
- chạm cả hai: ghi một câu treo ở chặng sớm nhất bị chạm.
Với hai loại sau, trước hết tìm cách đáp ứng gần đúng chỉ chạm Bước 4 (ví dụ "nút Hủy trong tin Zalo"
thành đường dẫn tới trang lịch hẹn đã có, thay vì Zalo gọi ngược vào hệ thống). Có thì đưa nó thành
phương án đầu (`Làm theo cách gần đúng`, nói rõ khác yêu cầu ở đâu). Rồi hỏi một câu lựa chọn:
`Mở lại Bước N ngay` / `Treo tới cuối Bước 4` / `Ngoài phạm vi lần này (Hoãn)`. Khuyến nghị mở lại ngay khi yêu cầu chạm nhiều hợp đồng, luồng; treo khi chỉ chạm một
hai chỗ. Câu treo ghi rõ phần Bước 4 bị ảnh hưởng để lúc đóng sổ biết sửa gì.

**Thứ tự ưu tiên khi hỏi:** 4.1: kiểu khóa chính → độ chính xác tiền → hạn dọn bảng Nhóm 3 →
thuộc tính thiếu (nếu có). 4.2: tài
liệu API của đối tác (nếu có). 4.3: chỉ hỏi khi một bất biến có hai cách bảo vệ ngang nhau (khóa bi
quan hay lạc quan) và hệ quả khác nhau với người dùng.

## 4. Bước 4.1 — Vật lý hóa CSDL, `erDiagram` Chặng 3 (Mục 2)

**Suy ra, không hỏi từng cột.** Từ `erDiagram` Chặng 2, Bảng Bất biến (Bước 2), hệ quản trị, bảng Cư
trú và mầm Nhóm 3 (Bước 3), tự dựng lược đồ vật lý theo 4 bước: giải thể `_REF` → ánh xạ kiểu và cột
đóng dấu → cấy bảng Nhóm 3 → hạ tầng hóa bất biến. Chỉ dừng xác nhận **3 quy ước vật lý chung** (nếu
chưa chốt), ghi vào bảng "Quy ước vật lý chung" đầu `04-data.md`:
1. Khóa chính toàn hệ thống. Khuyến nghị theo hệ quản trị: PostgreSQL, SQL Server → `UUIDv7` sinh ở
   ứng dụng (giữ thứ tự thời gian, ít phân mảnh chỉ mục, sinh được trước khi ghi); MySQL, MariaDB →
   `bigint` tự tăng (khóa chính InnoDB là chỉ mục cụm, khóa 16 byte làm mọi chỉ mục phụ phình to), kèm
   mã công khai ngẫu nhiên nếu ID lộ ra ngoài; SQLite → `integer` tự tăng (tiền thì số nguyên theo đơn
   vị nhỏ nhất, vì SQLite không có kiểu thập phân chính xác). Người dùng nêu dữ kiện mới (đội quen kiểu nào, cần sinh
   ID ngoại tuyến) thì được đổi khuyến nghị, nói rõ vì sao đổi.
2. Độ chính xác tiền: `numeric(19,4)` hay `bigint` theo đơn vị nhỏ nhất (tiền không có số lẻ như VND
   hợp `bigint`).
3. Hạn dọn bảng Nhóm 3 mặc định (ví dụ chống trùng 48 giờ, Outbox đã gửi 7 ngày); bảng nào khác mặc
   định thì ghi ở bảng vòng đời.

Bảng quy ước còn hai dòng không cần hỏi riêng:
- `Múi giờ nghiệp vụ` (ví dụ giờ Việt Nam, UTC+7): lưu UTC, nhưng mốc "0 giờ", "cuối ngày", "đợt nhắc
  sáng" của luật Bước 2 tính theo múi giờ này;
- `Hạn giữ dữ liệu nghiệp vụ`, chỉ khi người dùng hay luật có yêu cầu (ví dụ giữ hồ sơ khám 10 năm):
  ghi ở bảng quy ước (không sửa Từ điển Tầng 1 đã duyệt), liệt kê các bảng thuộc phạm vi; phạm vi do
  Claude suy ra thì gắn `[Giả định]`.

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
   điển Tầng 1–2. Rà thêm hai loại bảng ma trận Bước 3 có thể chưa đặt mầm (kèm ADR `4.1`):
   - `idempotency_records` cho schema có lệnh ghi qua API không tự lũy đẳng (4.2 đòi `Idempotency-Key`);
   - bảng cấu hình cho chính sách Tầng 1–2 mà người dùng tự đổi được lúc chạy (ví dụ mức cọc do quản lý
     đặt): `Nhóm 3: <TÊN>_SETTING`, ô Định nghĩa trỏ về thuật ngữ chính sách, hạn dọn "giữ lâu dài".
   Dòng `FAILED` của `outbox_events` cần người xử lý tay thì thêm cột `resolved_at`; hạn dọn tính từ đó.
4. **Hạ tầng hóa bất biến, hai nhánh.** Rà từng `INV-*` của Bước 2, ghi vào bảng "Bảo vệ bất biến":
   - ràng buộc một dòng hay chống trùng → DDL ngay ở 4.1: `NOT NULL`, `UK`, `CHECK`; ràng buộc nhiều
     dòng mà DDL diễn tả được (khoảng giờ không chồng nhau: `EXCLUDE` của PostgreSQL) cũng thuộc nhánh
     này, ghi đủ ở bảng Ràng buộc ghép, ADR `4.1`;
   - ràng buộc chuyển trạng thái của một dòng (chỉ hủy khi còn `BOOKED`) → câu lệnh cập nhật có điều kiện
     `UPDATE … WHERE status = …` trong lệnh ghi đó; ô Ở đâu trỏ hợp đồng (`04-contracts.md: C-xx`),
     không cần vẽ luồng;
   - ràng buộc cộng gộp nhiều dòng hay đối chiếu hai bảng (ví dụ `AVAILABLE_BALANCE >= 0`) → chuyển sang
     4.3, bảo vệ bằng khóa đồng thời trong giao dịch ngắn. Lúc 4.1 chưa có luồng thì ghi tên ngắn
     (`04-flows.md: Luồng giữ tiền`); 4.3 vẽ xong thì đổi thành số (`Luồng 2`).
   Mỗi bất biến có một mã `DOM_*` báo vi phạm cho người dùng (mục 7). Ngoại lệ: vi phạm không làm lời
   gọi nào bị từ chối, thì ô Cách bảo vệ ghi thêm `— không mã lỗi: <lý do>`. Ba lý do hợp lệ: chỉ code
   sai mới vi phạm (chữ ký hợp đồng không cho sửa trường đó, giá trị do hệ thống tự sinh); hệ quả là một
   thông báo (báo Lễ tân); bản tin trùng được bỏ qua êm. Bất biến người dùng có thể chạm (hai người cùng
   giữ một chỗ, nhập trùng) luôn có mã, kể cả khi DDL chặn.
5. **Khóa lược đồ hai nhịp.** Chỉ mục chưa chốt ở 4.1: lập nháp, chốt ở 4.3 khi đã có truy vấn thật.

**Xác nhận:** hỏi một câu xác nhận 3 quy ước (gộp với `[Giả định]` khác nếu có, như thuộc tính thiếu ở
mục 3e). Ghi ADR `4.1` cho quy ước có phương án bị loại thật. Đặt 4.1 `Đã chốt`.

## 5. Bước 4.2 — Hợp đồng giao diện ở 3 đường biên (Mục 3)

**Chặn hai phản mẫu:** truyền ORM entity xuyên module hay trả thẳng ra API (đổi cột nội bộ làm gãy API,
dính phiên giao dịch giữa hai module); và ngập tài liệu hình thức (OpenAPI dài cho cả API đọc đơn
giản mà sót timeout bất định hay khóa lọc trùng).

**Bộ lọc:** đặc tả đầy đủ cho lệnh ghi, cổng module, cổng đối tác và sự kiện. API đọc đơn giản chỉ một
dòng trên bảng chỉ mục hợp đồng (mục 10).

**Biên 1 — API đồng bộ và cổng gọi đối tác.**
- Chiều vào: `Method + Path` (hay tên RPC); header bắt buộc: `Authorization` (hay cookie phiên, theo cách
  xác thực ở ADR 3.1), `Idempotency-Key` cho mọi lệnh ghi khi Giao dịch nhạy cảm `Có` (thiếu thì ghi lý do
  miễn ngay dưới chữ ký: `// Không Idempotency-Key: <lý do>`, ví dụ lệnh ghi tự nhiên lũy đẳng; công tắc
  `Không` thì không phải ghi gì), `X-Trace-Id` nếu có; Request/Response DTO. Mỗi kênh vào phải đã biết ai
  gọi và xác thực thế nào; Bước 1–3 chưa chốt (ví dụ bệnh nhân đặt online có đăng nhập không) thì xử lý như
  yêu cầu mới lộ ra (mục 3g), không tự chọn. Giao diện render phía máy chủ (form HTML) vẫn ghi hợp đồng
  theo route và trường của form, cùng ký pháp; lỗi trả về trang dùng cùng mã lỗi, `field_errors` hiện cạnh
  ô nhập. Giao dịch có gọi đối tác phải phân
  biệt **kết quả đã chốt** (`200`/`201`, ví dụ `COMPLETED`) với **đã nhận nhưng đang chờ đối soát**
  (`202`, ví dụ `PROCESSING_PENDING_RECON`), để client không tạo lệnh mới gây chuyển đúp.
- Chiều ra: mỗi `System_Ext` nằm sau một **cổng nội bộ `*Port`** dùng kiểu dữ liệu của hệ thống
  (lớp Adapter cài cổng mới lo dịch sang định dạng của đối tác). Cổng thực hiện việc ghi hay thanh toán
  **bắt buộc** trả kiểu phân nhánh có ít nhất 3 kết cục: `ACK_*` (đã xử lý, kèm mã tham chiếu đối tác),
  `NACK_*` (từ chối rõ ràng, an toàn để giải tỏa), `UNKNOWN_TIMEOUT` (đứt kết nối, hết thời gian chờ,
  lỗi cổng trung gian: chưa biết đối tác đã ghi nhận chưa → giữ nguyên tài nguyên giữ tạm, chờ tra soát
  theo vòng đời Bước 2). Không trả `boolean`, không ném ngoại lệ chung chung. Luật "giữ nguyên, chờ tra
  soát" áp cho lời gọi mà đối tác **có thể đã ghi nhận tiền hay hàng**. Lời gọi không để lại gì ở đối
  tác (tạo link thanh toán khi khách chưa được chuyển đi, tra cứu) thì `UNKNOWN_TIMEOUT` được giải tỏa
  ngay; ghi rõ điều đó ở nhánh luồng.
- Kênh mà ma trận Bước 3 ghi "báo người xử lý tay" khi gửi hỏng: cần một lệnh ghi để đánh dấu đã xử lý
  (cột `resolved_at` của bảng Outbox, mục 4) và đủ khóa lọc cho màn danh sách (chi nhánh, đối tác).
- Đối tác chưa có tài liệu API: cổng nội bộ `*Port` vẫn chốt theo kiểu của hệ thống (đó là phần thiết
  kế); phần Adapter phải chờ tài liệu thật thì ghi vào "Việc phải có trước khi viết code" của mục bàn
  giao (mục 13), cùng mọi điều ADR để lại cho lúc triển khai (đường mạng, tài khoản đối tác).

**Biên 2 — cổng module trong tiến trình.** Mỗi kênh `In-Process` của ma trận Bước 3 đi qua cổng công
khai của vùng đích (`<Vùng>ModuleFacade`). Chỉ truyền **Value DTO bất biến**, không ORM entity, không
phiên DB. Mỗi phương thức ghi kèm **gợi ý biên giao dịch**: mặc định mỗi lần gọi tự mở và tự
`COMMIT`/`ROLLBACK` một giao dịch ngắn trong schema của vùng đích, không kéo dài giao dịch xuyên schema
hay xuyên lời gọi mạng. **Ngoại lệ đã duyệt:** Bước 3 chốt một kênh ghi chung một giao dịch xuyên hai
schema cùng kho (ô ma trận hay ADR, xem `step-3-architecture.md` mục 9) thì phương thức đó ghi `chạy
trong giao dịch của bên gọi (ADR-xx)`. Bước 3 chỉ ghi ở ô ma trận mà chưa có ADR thì ghi ADR `4.2` với
ô Điểm rẽ `Bổ sung ADR-xx:` (`xx` là ADR được bổ sung, thường là ADR chốt kho), nêu bất biến cần nó và
hai schema; đó không phải đổi kiến trúc. ADR đó cũng ghi cách giao dịch lan sang cổng module: qua ngữ
cảnh của khung ứng dụng (ví dụ lan truyền giao dịch của Spring, `AsyncLocalStorage` của Node), **không**
qua tham số phiên DB trên chữ ký. Không tự thêm ngoại lệ mới.

**Biên 3 — gói tin sự kiện / Outbox.** Tách vỏ chuẩn (`event_id`, `event_type` dạng
`<module>.<thực thể>.<động từ quá khứ>`, `schema_version`, `occurred_at` UTC, `producer_module`,
`partition_key` — thường là ID chủ thể để giữ thứ tự) và `payload`. Ghi rõ `deduplication_key`: phía
nhận lọc trùng vì Outbox gửi **ít nhất một lần** (Worker có thể gửi xong rồi sập trước khi đánh dấu).

**Khớp kiểu vật lý của 4.1** (Zero-Float trên đường truyền):

| Nhóm dữ liệu | Kiểu CSDL (4.1) | JSON (Biên 1, 3) | Cổng module (Biên 2) |
| :--- | :--- | :--- | :--- |
| Tiền | `numeric(19,4)` / `bigint` | chuỗi thập phân `"1500000.0000"` + `currency`; tiền `bigint` thì chuỗi số nguyên theo đơn vị nhỏ nhất `"1500000"` | `Decimal`; tiền `bigint` thì `int64` |
| Định danh | `uuid` / `binary_16` / `bigint` | chuỗi; `bigint` cũng truyền dạng chuỗi (JavaScript chỉ chính xác tới 2^53) | `UUID` / `int64` |
| Thời điểm | `timestamptz` / `datetime_3` | chuỗi ISO-8601 UTC | `Instant` |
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
hạn. Bỏ qua đọc và CRUD đơn giản. Không luồng nào qua bộ
lọc (ứng dụng chỉ có thêm, sửa, xóa một bảng một lần) thì `04-flows.md` ghi `Không áp dụng: <lý do>` thay
cho các mục `## Luồng N`. Mỗi bất biến cộng gộp chuyển từ 4.1 sang phải có luồng bảo vệ nó (bất
biến chuyển trạng thái một dòng đã nằm ở hợp đồng, mục 4). Bộ chuyển Outbox của một schema chạy trong
container có module chủ schema đó (bảng Cư trú); container chạy bộ chuyển không chứa module đó thì ghi
ADR `Bổ sung ADR-xx:` nêu nơi chạy, như ví dụ ngân hàng `ADR-10`. Đó không phải đổi kiến trúc: cơ chế
(Outbox, bất đồng bộ) giữ nguyên, chỉ nơi chạy đổi. Ô ma trận Bước 3 còn nhắc nơi chạy cũ thì ghi một câu
treo "sửa chữ" để đóng ở cuối 4.4 (mục 13).

**Năm vai trò `participant`** (thay cho `C4Component`; khoảng 4–6 cột mỗi sơ đồ, tối đa 7 — sơ đồ rộng
hơn bị thu nhỏ khó đọc thì tách luồng; cấm tên tùy hứng như `Manager`, `Helper`, `Processor`):
1. `*Handler` (hay `*Controller`) — nhận request, giải mã, kiểm thực tầng 1 (`VAL_*`) **trước khi chạm
   DB**, gọi `*UseCase`, đóng gói kết quả hay vỏ lỗi.
2. `*UseCase` (hay `*AppService`) — điều phối kịch bản của module, quyết định lúc mở, đóng giao dịch,
   gọi `*Repo` của vùng mình, `*Facade` của vùng khác, `*Port` ra đối tác. Logic miền thuần trong bộ
   nhớ gộp vào cột này (mũi tên tự gọi hay ghi chú); chỉ tách `*RuleEngine` khi có bộ máy luật lớn thật.
3. `*Facade` — cổng công khai của vùng khác trong cùng tiến trình, đúng tên ở Biên 2.
4. `*Repo` — truy cập **đúng một schema**, ghi tên schema trong nhãn (`LedgerRepo (ledger)`); thể hiện
   khóa dòng, cộng tổng kiểm tra, chèn và cập nhật. Không `*Repo` nào truy vấn xuyên hai schema. Kho phụ
   trợ đã có ADR (bộ đệm, kho khóa tạm) cũng là `*Repo`, nhãn ghi tên kho: `SeatLockRepo (redis)`.
5. `*Port` (bọc `System_Ext`, đúng tên ở Biên 1) và `*Poller` hay `*Sweeper` (Worker chạy theo chu kỳ).

**Giao dịch ngắn, tách mạng khỏi khóa DB.** Mỗi giao dịch cục bộ đóng trong một khung `rect`, dòng
đầu là `Note over …: TX n (<schema>) — <việc>`; mọi `*Repo` gọi trong khung thuộc schema đó. Giao dịch
xuyên schema đã duyệt (mục 5, Biên 2) ghi đủ các schema và mã ADR: `TX 1 (sales + revenue, ADR-12)`. **Không bao giờ** để khung `rect` của giao dịch bao
lời gọi `*Port`: đối tác chậm 5–30 giây sẽ treo kết nối và khóa dòng, cạn connection pool. Mẫu chuẩn:
1. giao dịch ngắn chốt bản ghi chống trùng `IN_PROGRESS`, khóa dòng kiểm bất biến, ghi trạng thái giữ
   chỗ (thực thể Nhóm 2, ví dụ khoản giữ `HELD`) rồi `COMMIT` ngay;
2. gọi `*Port` ngoài mọi giao dịch, timeout chặt;
3. giao dịch ngắn theo kết cục: `ACK_*` → quyết toán và **chèn `outbox_events` trong cùng giao dịch**
   (nguyên tử, không cần giao dịch phân tán); `NACK_*` → giải tỏa, đóng lệnh thất bại;
   `UNKNOWN_TIMEOUT` → **không tự giải tỏa**, chuyển lệnh sang chờ tra soát, trả `202` (trừ lời gọi
   không để lại gì ở đối tác, mục 5).

**Kiểm soát đồng thời.** Ghi bảng "Kiểm soát đồng thời" ở đầu `04-flows.md` (mục 11):

| Bài toán | Cơ chế | Trên `sequenceDiagram` | Bổ sung ngược về 4.1 |
| :--- | :--- | :--- | :--- |
| Nhiều luồng cùng trừ hay giữ trên một chủ thể (bất biến cộng gộp) | Khóa bi quan `SELECT … FOR UPDATE` trên dòng cha | Xếp hàng trên ID chủ thể trong giao dịch ngắn | Chỉ mục tra nhanh các dòng con đang hiệu lực |
| Khoảng thời gian không được chồng nhau (lịch hẹn của một ghế, ca làm của một bác sĩ) | PostgreSQL: `EXCLUDE USING gist (chair_id WITH =, tstzrange(start_at, end_at) WITH &&)` (cần extension `btree_gist`); hệ khác: bảng chiếm chỗ theo khung giờ cố định | Chèn hay dời lịch; vi phạm ràng buộc → lỗi `DOM_*` | DDL ở 4.1 (ghi ở bảng Ràng buộc ghép), ADR `4.1` |
| Một chỗ chỉ được một người giữ (ghế, khung giờ), dòng cha nằm ở schema khác hay hệ quản trị không có chỉ mục duy nhất một phần | **Bảng chiếm chỗ** trong schema của chủ ghi, `UK` trên khóa của chỗ; giữ = chèn dòng, nhả = xóa dòng | Chèn dòng chiếm chỗ đầu giao dịch; trùng `UK` → lỗi `DOM_*` | Thêm bảng chiếm chỗ (`Nhóm 2:` nếu là thực thể giữ chỗ của Bước 2, nếu không `Nhóm 3:`), ADR `4.3` |
| Sửa hồ sơ ít va chạm (chống mất cập nhật) | Khóa lạc quan, cột `version` | `UPDATE … SET version = version + 1 WHERE id = ? AND version = ?`; 0 dòng → lỗi xung đột | Thêm `int version "NOT NULL, DEFAULT 1"` vào bảng đó |
| Nhiều Worker cùng quét hàng đợi hay khoản hết hạn | `FOR UPDATE SKIP LOCKED` + `LIMIT n` | Mỗi Worker bốc một lô khác nhau | Chỉ mục khớp điều kiện chờ và thứ tự quét |
| Hai request trùng tới cùng lúc | Chèn có `UK`: `INSERT … ON CONFLICT DO NOTHING` (PostgreSQL, SQLite), `INSERT IGNORE` hay bắt lỗi trùng khóa (MySQL, MariaDB), `MERGE` (SQL Server) | Chèn bản ghi chống trùng đầu giao dịch đầu | Dựa trên `UK` đã khóa ở 4.1 |

| Kiểm điều kiện ở schema khác rồi ghi (đặt lịch vào ca của bác sĩ, ca có thể bị hủy ngay sau khi đọc) | Đọc qua cổng module, không khóa xuyên schema; bên đổi điều kiện phát sự kiện, bên nhận rà lại các bản ghi tạo trong khoảng chạy đua (chờ quá thời gian tối đa của một giao dịch rồi mới quét) | Ghi chú trên luồng nhận sự kiện; tham số chờ ở Từ điển Tầng 3 | Không; hay chấp nhận khoảng hở, ghi ADR `4.3` |

**SQLite** không có `SELECT … FOR UPDATE` hay `SKIP LOCKED`: giao dịch ghi mở bằng `BEGIN IMMEDIATE`
(khóa ghi cả CSDL, các giao dịch ghi xếp hàng), chỉ một tiến trình ghi, Worker quét hàng đợi chạy một bản.
Script báo FAIL khi gặp `FOR UPDATE`, `SKIP LOCKED` trên dự án SQLite.

Dự án không có bài toán đồng thời nào (một người ghi, không giữ chỗ, không trừ số dư) thì mục "Kiểm soát đồng
thời" ghi `Không áp dụng: <lý do>` (`foundations.md` mục 8) thay cho bảng.

Không khóa dòng cha ở schema của vùng khác (cấm truy vấn xuyên schema); không dựa vào khóa khoảng trống
của InnoDB để chặn trùng (dễ kẹt chéo): dùng bảng chiếm chỗ.

**Nhánh lỗi.** Dùng `alt` / `else` cho các nhánh đụng khóa chống trùng, thiếu điều kiện bất biến,
`NACK_*`, `UNKNOWN_TIMEOUT`; ghi mã lỗi tượng trưng và gợi ý `Retryable` ngay trên nhánh.

**Chốt chỉ mục (khép Mục 2).** Không có truy vấn nào ngoài khóa chính và cột `UK` thì mục "Chỉ mục vật
lý" ghi `Không áp dụng: <lý do>`. Còn lại, trích mọi truy vấn không đi theo khóa chính trên các sơ đồ để lập
bảng chỉ mục (mục 9). Truy vấn theo khóa chính hay cột đã có `UK` thì không cần chỉ mục mới. Màn đọc
không vẽ luồng (lịch trong ngày, báo cáo tháng) thì chỉ mục trỏ hợp đồng `Đọc` của nó (`C-xx`). Thích
ứng hệ quản trị:
- PostgreSQL, SQL Server, SQLite: ưu tiên **chỉ mục một phần** (`WHERE status = 'PENDING'`) cho hàng
  đợi và bảng giữ tạm, để bản ghi đã xong không nằm trong cây chỉ mục;
- MySQL, MariaDB (không có chỉ mục một phần): **chỉ mục tổ hợp** đặt cột trạng thái lên đầu, ví dụ
  `(status, next_retry_at, created_at)`, kết hợp hạn dọn để cây không phình.
Không đánh chỉ mục thừa trên bảng chỉ ghi thêm. Luồng nào chọn khóa lạc quan thì **bổ sung ngược** cột
`version` vào bảng đó trên `erDiagram` Chặng 3.

**Từ điển Tầng 3:** dưới mỗi `sequenceDiagram`, một bảng ngắn cho lệnh, sự kiện, tham số kỹ thuật chỉ
xuất hiện trong sơ đồ đó (mục 11). Tham số kỹ thuật (timeout, số lần thử, chu kỳ quét, kích thước lô)
chốt con số ở đây. Tham số không thuộc luồng nào (nhịp làm mới màn hình, giới hạn tần suất) ghi ở bảng
"Tham số kỹ thuật chung" đầu `04-flows.md`, cũng như tham số dùng ở từ hai luồng trở lên (ghi một lần, các
luồng trỏ về).

**Xác nhận:** sau khi vẽ xong, hỏi một câu xác nhận gọn về cơ chế khóa có hệ quả người dùng thấy được
(mục 3b); cột `version`, bảng chỉ mục chỉ báo trong tin "Đã cập nhật". Ghi ADR `4.3` cho ngã rẽ có
phương án bị loại thật. Đặt 4.3 `Đã chốt`.

## 7. Bước 4.4 — Tài liệu kiểm thực, mã lỗi & ngoại lệ (Mục 6), đóng sổ

**Ba tầng bảo vệ, mỗi tầng một chỗ trong code:**
- **Tầng 1 — `VAL_*`** (ở `*Handler`, trước khi chạm connection pool): định dạng UUID, độ dài chuỗi khớp
  cột `varchar_N` của 4.1, tiền dạng chuỗi thập phân `> 0`, mã danh mục, header `Idempotency-Key`. Sai
  thì `400` kèm `field_errors` chỉ từng trường.
- **Tầng 2 — `DOM_*`** (trong `*UseCase` / `*Facade`, sau khi đọc và khóa dữ liệu): mỗi `INV-*` và mỗi
  điều kiện chắn `[…]` trên `stateDiagram-v2` của Bước 2 ánh xạ về một mã `DOM_*`. Ngoại lệ: bất biến
  **một trường** mà tầng 1 chặn hết (ví dụ `amount > 0`, hạn mức `> 0`) không cần mã `DOM_*` riêng; ô Quy
  tắc của dòng 6A ghi mã `INV-*` đó để giữ vết.
- **Tầng 3 — `TECH_*` / `EXT_*`** (va chạm kỹ thuật của 4.1 và 4.3):
  - gửi trùng `Idempotency-Key` khi lệnh gốc **đã xong** → không báo lỗi, trả lại nguyên kết quả đã lưu;
  - trùng khi lệnh gốc **đang chạy** → `409`, `TECH_IDEMPOTENCY_IN_PROGRESS`, `YES_SAME_KEY`;
  - trùng key nhưng khác `request_hash` → `422`, `TECH_IDEMPOTENCY_MISMATCH`, `NO`;
  - lệch `version` hay hết thời gian chờ khóa dòng → `TECH_CONCURRENCY_CONFLICT`;
  - chưa đăng nhập hay phiên hết hạn → `401`, `TECH_UNAUTHENTICATED`, `NO`; đã đăng nhập mà không có
    quyền → `403`, `TECH_FORBIDDEN`, `NO` (chỉ khi hệ thống có xác thực, theo ADR 3.1);
  - đối tác `UNKNOWN_TIMEOUT` → `202` kèm `EXT_*_TIMEOUT_PENDING`, không bao giờ `500` mù (client tưởng
    lệnh chưa chạy rồi tạo lệnh mới bằng key mới); lời gọi không để lại gì ở đối tác thì `503`
    `EXT_*_UNAVAILABLE`, `YES_BACKOFF`.

**Vỏ lỗi thống nhất** (`error_code`, `message`, `retryable`, `retry_after_ms`, `trace_id`,
`field_errors`). Bộ lọc ngoại lệ toàn cục ghi log nội bộ kèm `trace_id` và chỉ trả ra vỏ sạch. **Cấm**
lộ thông báo thô của driver SQL (tên schema, bảng, constraint), stack trace, hay nguyên văn lỗi của đối
tác.

**`Retryable`:** `NO` | `YES_SAME_KEY` (gửi lại đúng key cũ) | `YES_BACKOFF` (thử lại sau, giãn cách),
kèm **trạng thái để lại dưới DB**: chưa mở giao dịch / rollback sạch / commit `FAILED` và lưu kết quả
chống trùng / giữ nguyên khoản giữ chờ tra soát.

**Khớp 3 chiều.** Ba chiều là tài liệu mã lỗi, hợp đồng và luồng:
- mỗi mã trên dòng `Error Hooks` hay nhánh `alt`/`else` phải có dòng ở `04-errors.md`;
- mỗi mã ở `04-errors.md` phải được ít nhất một dòng `Error Hooks` hay một nhánh luồng dùng (luồng chỉ
  vẽ cho đường trọng yếu nên không phải mã nào cũng có nhánh; mã `Nội bộ` của Worker có thể chỉ ở luồng);
- mỗi `DOM_*` trỏ về `INV-*` hay điều kiện chắn của Bước 2, và mỗi `INV-*` có một `DOM_*` (trừ ngoại lệ
  "chỉ code sai mới vi phạm", mục 4).

**Việc cuối của 4.4: đóng sổ câu hỏi treo** (mục 13). Xong mới đặt 4.4 `Đã chốt`, render lại (mục 3c),
rồi cổng duyệt.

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

- Mỗi schema một khối, đặt dưới tiêu đề `## Schema \`<schema>\` — erDiagram Chặng 3`. Schema nhiều
  bảng làm sơ đồ thu nhỏ khó đọc (trang render báo tỉ lệ dưới 0,5) thì tách các bảng Nhóm 3 đứng riêng
  sang khối thứ hai, tiêu đề `## Schema \`<schema>\` — bảng Nhóm 3`. Khối gồm nhiều bảng không quan hệ
  (Mermaid xếp chúng thành một hàng ngang) thì thêm dòng `direction LR` ngay dưới `erDiagram` để chúng
  xếp dọc. Khối có quan hệ mà vẫn quá rộng cũng thử `direction LR` trước khi tách. Vẫn quá rộng thì
  tách theo cụm bảng quan hệ chặt, mỗi cụm một khối dưới tiêu đề `## Schema \`<schema>\` — <tên cụm>`
  (script gộp mọi khối của cùng schema). Quan hệ sang bảng ở cụm khác không vẽ đường: chú thích cột
  khóa ngoại đã ghi bảng đích (`"FK → <bảng>"`).
- **Thuộc tính:** `<kiểu> <cột> [PK|FK|UK] "<ràng buộc, chú thích>"`. Kiểu không ngoặc, không dấu phẩy,
  theo hệ quản trị:

| Dữ liệu | PostgreSQL | MySQL, MariaDB | SQL Server | SQLite |
| :--- | :--- | :--- | :--- | :--- |
| Định danh | `uuid` / `bigint` | `bigint` / `binary_16` | `uniqueidentifier` / `bigint` | `integer` (tự tăng) / `text` (UUID) |
| Tiền | `numeric_19_4` / `bigint` | `decimal_19_4` / `bigint` | `decimal_19_4` / `bigint` | `integer` theo đơn vị nhỏ nhất |
| Thời điểm (UTC) | `timestamptz` | `datetime_3` | `datetimeoffset` | `text` ISO-8601 UTC |
| Chuỗi | `varchar_N`, `text` | `varchar_N`, `text` | `nvarchar_N` | `text` (độ dài chặn bằng `CHECK`) |
| JSON | `jsonb` | `json` | `nvarchar_max` | `text` |
| Đúng sai | `boolean` | `tinyint_1` | `bit` | `integer` 0/1 |

  Kiểu tiền không bao giờ `float`, `double`, `real`.
- **Chú thích cột ngắn** (khoảng 40 ký tự; `CHECK IN (…)` của cột `status` thì ghi đủ tập giá trị):
  chú thích dài làm hộp bảng rộng, cả sơ đồ thu nhỏ. Ràng buộc
  ghép dài (khóa duy nhất nhiều cột, `CHECK` nhiều vế) ghi đủ ở bảng nhỏ "Ràng buộc ghép" ngay dưới sơ
  đồ; chú thích cột chỉ ghi `UK ghép, xem dưới`.
- **Khóa chính:** mỗi bảng đúng một cột `PK` (khóa ghép thì `PK` trên từng cột); chú thích của cột `PK`
  mở đầu `Nhóm 1: <THỰC THỂ>`, `Nhóm 2: <THỰC THỂ>` (tên chuẩn của Chặng 2) hay `Nhóm 3: <MẦM>`. Nhờ vậy
  mỗi thực thể Chặng 2 khớp đúng một bảng. Bảng chỉ ghi thêm ghi thêm chữ `chỉ ghi thêm`.
- **Khóa ngoại** chỉ trong cùng schema; nhãn quan hệ là tên cột khóa ngoại kèm `(FK)`. Tham chiếu sang
  schema khác là cột thường có `Ref: <schema>.<bảng> (No FK)`. Ngược lại, tham chiếu tới bảng **cùng**
  schema luôn là khóa ngoại thật (`FK`), không ghi `Ref:` (hạng Gọn chung schema `main` cũng vậy).
- `status`: `varchar_N` + `CHECK IN (…)` liệt kê đúng tập trạng thái của vòng đời Bước 2.
- Ngay dưới mỗi sơ đồ, không cần bảng giải thích cột: chú thích đã đủ (trừ bảng Ràng buộc ghép nếu có).

## 9. Quy chuẩn bảng chỉ mục & vòng đời bảng Nhóm 3

Đầu ra #2 gồm hai bảng ở cuối `04-data.md`:

| Bảng | Chỉ mục & cột / điều kiện | Loại | Truy vấn nguồn |
| :--- | :--- | :--- | :--- |
| `ledger.balance_holds` | `idx_holds_active_by_acc (account_id) WHERE status IN ('HELD', 'EXPIRED_PENDING_RECON')` | Một phần | `04-flows.md` Luồng 1, bước tổng khoản giữ |

| Bảng Nhóm 3 | Định nghĩa | Hạn dọn (Retention) | Cách dọn |
| :--- | :--- | :--- | :--- |
| `payment.idempotency_records` | Sổ chống trùng lệnh ghi theo `Idempotency-Key` | 48 giờ sau `expires_at` | `IdempotencyCleanupPoller` xóa theo lô |

- Cột **Bảng** ghi `<schema>.<bảng>`. Cột **Loại**: `B-Tree`, `Một phần`, `Tổ hợp`, `Một phần tổ hợp`,
  `Duy nhất`, `Của ràng buộc` (chỉ mục do `UK` hay `EXCLUDE` tự tạo: ghi một dòng để không ai tạo chỉ mục
  trùng, Truy vấn nguồn trỏ luồng dùng nó). Hệ quản trị không có chỉ mục một phần (MySQL, MariaDB) thì không dùng loại `Một phần`.
- Cột **Truy vấn nguồn** trỏ tới luồng trên `04-flows.md` (`Luồng N`), hay hợp đồng `Đọc` (`C-xx`), hay
  việc dọn bảng Nhóm 3, và việc dùng nó. Chỉ mục trên bảng chỉ ghi thêm phải có nguồn như vậy.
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
  `[C-04]`. Một khối có thể chứa nhiều hợp đồng, mỗi hợp đồng một dòng `// [C-xx]`.
- Tiền là `string` (JSON) hay `Decimal` / `int64` (Biên 2), không bao giờ `number`, `float`, `double`,
  ở mọi biên. Script nhận trường tiền theo tên (`amount`, `price`, `fee`, `fare`, `balance`, `total`,
  `cost`, đuôi `_amount`, `_price`…).
- Mỗi phương thức của `*Port` ghi việc hay thanh toán trả kiểu kết quả có `UNKNOWN_TIMEOUT`; không trả
  `boolean`. Phương thức không ghi gì ở đối tác (kiểm chữ ký thông báo đối tác gửi tới, tính toán tại chỗ)
  được trả kiểu không có `UNKNOWN_TIMEOUT` khi có ghi chú `// Không ghi ở đối tác: <lý do>` ngay trên dòng
  đó; tra cứu qua mạng thì vẫn nên có nhánh `UNKNOWN_TIMEOUT`. Biên 2 không có kiểu tên `*Entity`, `*Repository`, `Session`, `EntityManager`.
- Hợp đồng Loại `Lệnh ghi` có header `Idempotency-Key`, hay dòng `// Không Idempotency-Key: <lý do>`
  (chỉ khi Giao dịch nhạy cảm `Có`).

## 11. Quy chuẩn `sequenceDiagram` và Từ điển Tầng 3

`04-flows.md` mở đầu bằng bảng "Kiểm soát đồng thời" (mục 6), cột thêm **Luồng** và **Bảng & cột**
(ví dụ `` `ledger.accounts` FOR UPDATE ``, `` `profile.beneficiaries.version` ``), rồi bảng "Tham số kỹ
thuật chung" (cột như Từ điển Tầng 3; ghi `Không có` khi không có). Rồi mỗi luồng một mục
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
  schema (hay tên kho phụ trợ có ADR) trong ngoặc. Từ 2 tới 7 cột, nên 4–6.
- Mỗi giao dịch một khung `rect`, dòng đầu `Note over …: TX n (<schema>) — <việc>`; mọi `*Repo` trong
  khung thuộc schema ghi trên nhãn. Giao dịch xuyên schema đã duyệt: `TX n (a + b, ADR-xx) — <việc>`.
  Khung `rect` không chứa lời gọi tới `*Port`.
- Nhãn mũi tên ngắn: tên hàm và tham số chính, hay mã kết quả. Mã lỗi viết đúng tên ở `04-errors.md`.
  Nhãn dài (nhiều mã lỗi, ghi chú giao dịch) thì xuống dòng bằng `<br/>`: nhãn dài giữa hai cột liền
  nhau kéo giãn cả sơ đồ. Mỗi mã lỗi nằm trọn một dòng, không ngắt giữa mã.
  Không dùng dấu `;` trong nhãn hay ghi chú (Mermaid coi là xuống dòng). Giao dịch một câu lệnh có thể
  ghi gọn trên nhãn mũi tên: `U->>PR: TX 3 (payment) — markPublished(event_id)`.
- **Từ điển Tầng 3** ngay dưới sơ đồ (người dùng chốt ngày 2026-12-20):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `INTERBANK_TIMEOUT` | Tham số kỹ thuật | Chờ phản hồi Mạng Liên ngân hàng tối đa 10 giây | `HOLD_TTL` (Tầng 2, `LEDGER`) |

  Loại: `Lệnh`, `Sự kiện`, `Tham số kỹ thuật`. Không định nghĩa lại khái niệm đã có ở Tầng 1–2 (cột
  Thuật ngữ không trùng thuật ngữ chuẩn của `glossary.md` hay Từ điển Tầng 2); con số nghiệp vụ đã có ở
  tầng trên thì trỏ về, không chép.

## 12. Quy chuẩn tài liệu mã lỗi

`04-errors.md` là **file riêng** (không gộp vào `04-contracts.md`), gồm 3 phần (Bảng 6A hay 6B không có
mã nào thì ghi `Không áp dụng: <lý do>` dưới tiêu đề của nó; vỏ lỗi luôn có):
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
- Mã chuẩn của mục 7 giữ đúng mã biên và `Retryable`: `TECH_IDEMPOTENCY_IN_PROGRESS` `409`
  `YES_SAME_KEY`; `TECH_IDEMPOTENCY_MISMATCH` `422` `NO`; `TECH_UNAUTHENTICATED` `401` `NO`;
  `TECH_FORBIDDEN` `403` `NO`. Mã `EXT_*_TIMEOUT*` không bao giờ `500`.
- Bất biến một trường do tầng 1 chặn hết: ô Quy tắc của dòng 6A ghi mã `INV-*` (mục 7, Tầng 2).

## 13. Câu hỏi treo, đóng sổ và bàn giao lập trình

**Trạng thái câu hỏi treo** thêm giá trị thứ ba `Hoãn — <lý do>` (người dùng chốt ngày 2026-12-20,
tương ứng "Deferred Backlog"): việc người dùng chọn để phiên bản sau, nằm ngoài hồ sơ thiết kế này.
- Câu chặng `Bước 4` được đóng ngay khi bước con giải nó được đặt `Đã chốt`: `Đã giải quyết — <file>:
  <phần tử>` (ví dụ `04-flows.md: Luồng 2`, `04-data.md: ledger.balance_holds`).
- Câu đã đóng ở bước trước mà ghi "phần còn lại: `OQ-xx`" thì đã đủ; không phải sửa lại.
- **Đóng sổ là việc cuối của 4.4**, trước khi đặt 4.4 `Đã chốt`: không còn câu `Mở` nào, ở mọi chặng.
  Mỗi câu còn `Mở` (của Bước 1–3, hay câu treo phát sinh trong Bước 4 theo mục 3d, 3e, 3g) là một câu
  hỏi lựa chọn, tối đa 4 câu một lượt (ngoại lệ của giới hạn 2–3 câu ở `foundations.md` mục 3.2: mỗi
  câu chỉ cần chọn); nhiều hơn thì chia lượt, câu cùng bước đi cùng lượt. Phương án, khuyến nghị đặt
  đầu kèm lý do một vế:
  - `Mở lại Bước N` (`foundations.md` mục 2): khi điểm đó đổi nghĩa đã duyệt và ảnh hưởng hồ sơ ngay;
  - `Sửa chữ, không mở lại`: chỉ cho câu treo về **chữ** (nhãn `Rel` thiếu chi tiết, ô Hồ sơ Vùng lệch
    chữ với tài liệu sau) mà không đổi nghĩa đã duyệt. Sửa đúng chỗ đó, ghi dòng nhật ký `Sửa chữ Bước
    N: <chỗ sửa>` (cột Bước ghi `4`), chạy lại script kiểm của bước đó; câu treo thành `Đã giải quyết —
    sửa chữ <file>: <phần tử>`, phần tử chép đúng như script của bước đó đòi (ví dụ
    `sửa chữ 03-architecture.md: \`CLINIC → BOOKING\``, tên kênh đúng đầu cột Kênh);
  - `Hoãn`: tính năng để phiên bản sau, hồ sơ hiện tại vẫn đúng khi thiếu nó. Câu treo là lỗ hổng chứ
    không phải tính năng (vòng đời thiếu một nhánh) thì phương án `Hoãn` nêu hệ quả một vế ("Lễ tân tự
    gọi bệnh nhân khi …").
- Không tự đặt `Hoãn` thay người dùng. Người dùng giao quyền ("bạn đề xuất đi"):
  - câu có khuyến nghị `Sửa chữ` hay `Hoãn`: chốt theo khuyến nghị, ghi nhãn `(Claude đề xuất)` (dạng
    `Hoãn — (Claude đề xuất) <lý do>` ở ô Trạng thái); nhãn được liệt kê ở cổng và bỏ khi duyệt;
  - câu có khuyến nghị `Mở lại Bước N`: giao quyền chưa đủ để mở lại bước đã duyệt (`foundations.md`
    mục 2 đòi yêu cầu rõ). Hỏi lại ngay trong lượt một câu đơn `Mở lại Bước N` / `Hoãn`, nêu hệ quả của
    `Hoãn`.

**Bàn giao lập trình** (người dùng chốt ngày 2026-12-20). Ngay sau khi người dùng duyệt Bước 4, thêm
mục `## Bàn giao lập trình` vào `README.md` từ mẫu `README-handoff.md`:
- thứ tự đọc hồ sơ khi viết code (`04-data.md` → `04-contracts.md` → `04-flows.md` → `04-errors.md`,
  rồi `adr.md`, `03-architecture.md`, file vùng khi cần nghĩa nghiệp vụ);
- các ràng buộc ADR phải giữ (mỗi ADR một dòng: mã và ràng buộc xuống code);
- các câu treo đã `Hoãn`;
- **việc phải có trước khi viết code**: tài liệu API đối tác còn thiếu, đường mạng, tài khoản đối tác,
  điều ADR để lại cho lúc triển khai (ghi `Không có` nếu không có);
- dòng trỏ tới hai khối luật trong `CLAUDE.md` (dưới đây);
- lời nhắc mở **phiên mới** để viết code (Phase Reset: ngữ cảnh sạch, chỉ nạp hồ sơ đã khóa).

**Luật dùng từ điển khi triển khai** (người dùng chốt ngày 2026-12-20). Từ điển là từ vựng bắt buộc của
giai đoạn viết code. Cùng lúc với mục bàn giao, ghi khối luật từ mẫu `CLAUDE-glossary-rule.md` vào
`CLAUDE.md` ở **gốc dự án** (Claude Code tự nạp file này ở mọi phiên, nên phiên viết code luôn theo luật),
thay `{{docs/design}}` bằng đường dẫn thật của thư mục tài liệu:
- chưa có `CLAUDE.md` thì tạo file chỉ gồm khối đó;
- đã có và đã có khối (hai dòng đánh dấu `software-design:luat-tu-dien`) thì thay đúng phần giữa hai dấu;
- đã có mà chưa có khối thì thêm khối vào cuối file. Không sửa, không xóa nội dung khác của `CLAUDE.md`.
Báo trong tin "Đã cập nhật": `CLAUDE.md: thêm luật dùng từ điển khi triển khai`. Tóm tắt luật:
1. Nhắc tới thực thể, sự kiện, lệnh, vai trò, chính sách, trạng thái, khái niệm của hệ thống thì dùng đúng
   từ của từ điển (Tầng 1, Tầng 2, Tầng 3, bảng Nhóm 3, tên trạng thái): gọi bằng Tên hiển thị, lần nhắc
   đầu trong mỗi câu trả lời kèm Thuật ngữ chuẩn trong ngoặc ("Lịch hẹn (`APPOINTMENT`)"); không dùng tên
   khác hay từ ở cột "Phân biệt & từ cấm dùng lẫn".
2. Mã và tên đã có trong hồ sơ (mã vùng, `INV-*`, `ADR-*`, `C-*`, tên API, lệnh, sự kiện, luồng, bảng,
   cột, mã lỗi) tính là đã định nghĩa. Hạn chế tối đa từ mới. Bắt buộc dùng thì giải thích ở mục "Từ chưa
   có trong từ điển" cuối câu trả lời; không có từ mới thì không viết mục đó.
3. Từ mới là khái niệm nghiệp vụ sẽ còn dùng lâu thì kết mục bằng một câu hỏi có bổ sung vào từ điển
   không; chỉ ghi khi người dùng đồng ý.
Luật không áp cho từ ngữ lập trình thông dụng (hàm, test, commit, migration).

**Luật giữ thiết kế đồng bộ khi triển khai** (người dùng chốt ngày 2026-12-20). Cùng lúc, ghi khối thứ
hai từ mẫu `CLAUDE-design-sync-rule.md` vào `CLAUDE.md` theo đúng cách trên (hai dòng đánh dấu
`software-design:dong-bo`). Tóm tắt: hồ sơ là nguồn sự thật; trước khi viết code lệch hồ sơ (bảng, cột, API,
sự kiện, mã lỗi, luồng, luật nghiệp vụ, kiến trúc, tính năng mới) thì dừng, nói rõ chỗ lệch, hỏi người
dùng, rồi cập nhật thiết kế bằng skill theo `foundations.md` mục 9 trước khi code; chỉ đổi chữ thì sửa
thẳng và ghi `Sửa chữ Bước N`; phát hiện code đã lệch hồ sơ thì báo và hỏi. Script kiểm đòi cả hai khối
sau khi duyệt.

Rồi dừng. Skill không viết code; phiên viết code đọc mục bàn giao là biết bắt đầu từ đâu. Thay đổi về
sau đi theo `foundations.md` mục 9.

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
trống mẫu), đang làm thì WARN, đã chốt (hay `--gate`) thì FAIL. Vài điểm là lời khuyên nên luôn chỉ
WARN: tên bảng `snake_case`, số cột `sequenceDiagram`, chỉ mục trên bảng chỉ ghi thêm. Script chạy lại
script kiểm Bước 3 (và qua đó Bước 2): tài liệu trước phải vẫn đạt; WARN còn lại của Bước 2, 3 hiện
thành INFO. Cú pháp Mermaid do script render kiểm. Cách đọc kết quả và dùng script render: như
`step-1-context.md` mục 9 (chạy nền, mở đúng địa chỉ trên dòng `Mở http://…`; không có công cụ trình
duyệt thì thay `--serve 0` bằng `--headless`); sơ đồ `small` (quá rộng) thì tách hay rút nhãn trước cổng
duyệt: `erDiagram` theo mục 8, `sequenceDiagram` bớt cột (gộp hai `participant` cùng tầng) hay tách thành
hai luồng nối nhau.

| # | Tiêu chí | Script kiểm | Claude tự xét |
| :--- | :--- | :--- | :--- |
| 1 | Mỗi schema một `erDiagram` Chặng 3; không `*_REF`, không khóa ngoại xuyên schema | Đủ schema của bảng Cư trú; dòng thuộc tính đúng dạng, khối bảng đóng `}`; không hộp `_REF`; kiểu không ngoặc; mỗi bảng có `PK`; mỗi thực thể Chặng 2 khớp một bảng; mỗi `_REF` của Chặng 2 thành cột `Ref: … (No FK)`; tiền không kiểu số thực; `status` là `varchar` + `CHECK` khớp vòng đời | Kiểu và độ dài cột hợp dữ liệu thật |
| 2 | Mọi mầm Nhóm 3 thành bảng `Nhóm 3:` có hạn dọn | Mỗi mầm ở ma trận Bước 3 có bảng đúng schema; mỗi bảng Nhóm 3 có dòng vòng đời, hạn dọn không trống; bảng Nhóm 3 không có mầm thì có ADR nhắc tên nó | Hạn dọn hợp nhu cầu tra soát |
| 3 | Mọi `INV-*` được bảo vệ bằng DDL hay khóa + giao dịch | Mỗi `INV-*` của Bước 2 có dòng ở bảng Bảo vệ bất biến; dòng chuyển 4.3 có luồng trên `04-flows.md` nhắc mã đó | Cơ chế thật sự chặn được vi phạm |
| 4 | Hợp đồng 3 biên đúng Zero-Float, UTC, Value DTO, `UNKNOWN_TIMEOUT` | Bảng chỉ mục hợp đồng; trường tiền không `number`, `float`, `double`; mỗi `*Port` có `UNKNOWN_TIMEOUT`, không phương thức nào trả `boolean`; lệnh ghi có `Idempotency-Key` hay lý do miễn; Biên 2 không lộ entity; sự kiện có vỏ chuẩn, `event_type` đúng dạng, có `deduplication_key`; phủ kênh `In-Process`, hệ thống ngoài | Hợp đồng đủ cho luồng thật |
| 5 | `sequenceDiagram` đúng 5 hậu tố, khung `rect` cho giao dịch ngắn, tách gọi mạng | Hậu tố `participant`, số cột (WARN), `rect` không chứa lời gọi `*Port`; `*Repo` ghi schema hay kho có ADR; `*Repo` trong giao dịch thuộc schema ghi trên nhãn `TX`; giao dịch xuyên schema có ADR; có Từ điển Tầng 3, không định nghĩa lại thuật ngữ Tầng 1–2 | Chọn đúng luồng trọng yếu |
| 6 | Bảng dùng khóa lạc quan có cột `version` | Dòng "Kiểm soát đồng thời" dùng `version` → bảng đó có cột `version` | — |
| 7 | Chỉ mục dẫn chiếu truy vấn thật, không thừa | Mỗi dòng chỉ mục có bảng thật và trỏ tới một luồng; không loại `Một phần` trên MySQL, MariaDB; cảnh báo chỉ mục trên bảng chỉ ghi thêm | Chỉ mục thật sự cần |
| 8 | Tài liệu mã lỗi là file riêng, đủ vỏ, 6A, 6B | `04-errors.md` có vỏ JSON đủ khóa, 6A chỉ `VAL_*`, 6B có `Retryable` hợp lệ; mã chuẩn `TECH_IDEMPOTENCY_*` đúng mã biên và `Retryable`; `EXT_*_TIMEOUT*` không `500`; `04-contracts.md` không chứa bảng mã lỗi | Thông điệp lỗi không lộ nội bộ |
| 9 | Mã lỗi khớp 3 chiều | Mã trong `Error Hooks` và `04-flows.md` có ở `04-errors.md`; mã ở `04-errors.md` được hợp đồng hay luồng dùng (không mồ côi); mỗi `INV-*` có mã `DOM_*` trỏ về nó, trừ dòng ghi `không mã lỗi` | Điều kiện chắn của vòng đời cũng có mã |
| 10 | Câu hỏi treo đóng sổ, bàn giao | Không còn câu `Mở` khi 4.4 đã chốt hay `--gate`; nhắc câu chặng Bước 4 còn `Mở` sau khi bước con của nó chốt, câu của Bước 1–3 còn chờ quyết; `Hoãn` có lý do; sau khi duyệt có mục "Bàn giao lập trình" trỏ tới luật dùng từ điển, và (khi thư mục tài liệu là `docs/design`) `CLAUDE.md` ở gốc dự án có khối luật | — |

Script còn báo `[Giả định]` (WARN), `(Claude đề xuất)` ở `04-*.md` và `open-questions.md` (INFO; WARN
nếu còn sót sau khi duyệt), chỗ trống mẫu, khối `C4Component`, `classDiagram`, trạng thái Bước 3 phải
đã duyệt, 4.4 phải `Đã chốt` khi xin duyệt.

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

`assets/examples/book-club/` là ví dụ **hạng Gọn** (sổ mượn sách câu lạc bộ: một tác nhân, một vùng, 2 bảng, SQLite, không có giao dịch nhạy cảm): bản đồ vùng `Không áp dụng`, 3.1 xác nhận một cấu hình, Bước 3 và 4 chung một cổng, các mục Bước 4 không cần thì ghi `Không áp dụng`.
