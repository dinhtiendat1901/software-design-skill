# Luật nền — áp dụng cho mọi bước

## Mục lục
1. Triết lý
2. Thư mục tài liệu & file trạng thái
3. Giao thức làm việc Người ↔ Claude
4. Cổng duyệt cuối bước
5. Cơ chế A — Từ điển phân tầng có kế thừa
6. Cơ chế B — erDiagram duy nhất, tiến hóa qua 3 chặng
7. Quy ước Mermaid chung
8. Quy mô dự án và đầu ra không áp dụng
9. Thay đổi sau khi thiết kế khép — giữ hồ sơ đồng bộ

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
và dùng nhất quán. Mỗi bước thêm file của mình:

```
docs/design/
  README.md            ← file trạng thái: các bước, trạng thái, nhật ký cổng duyệt, tiến độ trong bước
  01-context.md        ← Bước 1: sơ đồ C4Context, phạm vi, erDiagram Chặng 1
  glossary.md          ← Từ điển Tầng 1 Cốt lõi (+ mục lục trỏ tới Tầng 2)
  open-questions.md    ← Câu hỏi treo, dùng chung cho mọi bước
  02-domains.md        ← Bước 2, Mục 1: bản đồ vùng nghiệp vụ (sơ đồ 1A, 1B, Hồ sơ Vùng)
  domains/<MÃ VÙNG>.md ← Bước 2: mỗi vùng một file (erDiagram Chặng 2, lưu đồ, vòng đời,
                          Từ điển Tầng 2, Bất biến, Bảng Quyết định)
  03-architecture.md   ← Bước 3: sơ đồ C4Container, bảng Cư trú theo vùng, ma trận Giao tiếp
  adr.md               ← Bảng quyết định kiến trúc (ADR), dùng chung từ Bước 3 trở đi
  04-data.md           ← Bước 4: erDiagram Chặng 3 mỗi schema, chỉ mục, vòng đời bảng Nhóm 3
  04-contracts.md      ← Bước 4: hợp đồng giao diện ở 3 đường biên
  04-flows.md          ← Bước 4: sequenceDiagram kỹ thuật, kiểm soát đồng thời, Từ điển Tầng 3
  04-errors.md         ← Bước 4: kiểm thực đầu vào, mã lỗi, ánh xạ ngoại lệ (tài liệu riêng)
```

**Câu hỏi treo** (`open-questions.md`) có 3 trạng thái: `Mở`; `Đã giải quyết — <ở đâu>` khi một bước
giải quyết xong; `Hoãn — <lý do>` khi người dùng chọn để phiên bản sau, ngoài hồ sơ thiết kế này
(người dùng chốt ngày 2026-12-20). Không xóa dòng nào. Cổng cuối Bước 4 đòi không còn câu `Mở`.

**File trạng thái** `README.md` có dòng đánh dấu `<!-- software-design:state -->` ở đầu và bảng:

| Bước | Nội dung | Trạng thái | Tài liệu |
| :--- | :--- | :--- | :--- |

Giá trị hợp lệ của cột **Trạng thái**: `Chưa bắt đầu` → `Đang làm` → `Chờ duyệt` → `Đã duyệt (YYYY-MM-DD)`,
và `Cần rà lại` cho một bước đã duyệt mà một bước trước nó vừa bị mở lại (mục 9).

Cách xác định bước hiện tại khi bắt đầu một phiên:
- Có bước đang `Đang làm` hoặc `Chờ duyệt` → tiếp tục bước đó. Với `Chờ duyệt`: trình lại kết quả
  và hỏi duyệt (mục 4), không làm việc mới. **Ngoại lệ hạng Gọn:** Bước 3 `Chờ duyệt` mà Bước 4 đang
  `Đang làm` là Bước 3 chờ cổng chung 3+4 (mục 8.1): tiếp tục Bước 4, không hỏi duyệt Bước 3 riêng.
- Không có bước nào như trên mà có bước `Cần rà lại` → rà lại bước sớm nhất trong số đó (mục 9).
- Mọi bước đã làm đều `Đã duyệt` → bước kế tiếp là bước đầu tiên còn `Chưa bắt đầu`.
- Người dùng muốn **mở lại** một bước đã duyệt: chỉ làm khi họ yêu cầu rõ. Đặt bước đó về
  `Đang làm`, ghi một dòng vào nhật ký cổng duyệt, và bước đó phải qua cổng duyệt lại. **Mọi bước sau
  nó đang `Đã duyệt` chuyển sang `Cần rà lại`**: tài liệu của chúng dựng trên phần sắp đổi, nên phải được
  rà lại theo mục 9 trước khi coi là còn đúng.

**Nhật ký cổng duyệt** (bảng cuối `README.md`) ghi một dòng cho mỗi sự kiện: `Xin duyệt`,
`Cần sửa` (kèm điều người dùng muốn sửa), `Duyệt` (kèm tiêu chí chưa đạt nếu có), `Mở lại`, `Rà lại`
(một bước `Cần rà lại` được xác nhận không phải đổi, mục 9), `Đổi hạng` (mục 8), và `Sửa chữ Bước N` (sửa
chữ một tài liệu đã duyệt mà không đổi nghĩa).

**Điểm duyệt giữa bước.** File hướng dẫn của một bước có thể đặt thêm điểm duyệt chính thức bên
trong bước (ví dụ Bước 2 duyệt bản đồ vùng trước khi đi sâu từng vùng). Điểm duyệt đó đi đúng thủ
tục cổng duyệt ở mục 4, ghi nhật ký với cột Bước dạng `2 (Mục 1)`, và trạng thái của nó ghi ở phần
tiến độ của bước trong `README.md`. Bước vẫn ở `Đang làm` cho tới cổng duyệt cuối bước.

**Tiến độ trong bước.** Bước dài (nhiều vùng, nhiều vòng) ghi tiến độ vào một mục riêng của
`README.md` do file hướng dẫn của bước quy định. Phiên mới đọc mục đó là biết làm tiếp từ đâu. Khi làm
tiếp, mở đầu bằng 1–2 câu: đã chốt gì, đang ở đâu, câu nào đang chờ người dùng; rồi vào việc ngay.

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
- Mỗi lượt **tối đa 2–3 câu hỏi**. Không bao giờ đổ 8–10 câu một lượt. Ngoại lệ duy nhất: lượt đóng sổ
  câu hỏi treo cuối Bước 4, tối đa 4 câu (`step-4-detailed-design.md` mục 13).
- Chọn những điểm mờ ảnh hưởng lớn nhất tới đầu ra của bước hiện tại (mỗi file bước ghi thứ tự ưu tiên).
- Mỗi câu hỏi kèm 2–4 phương án gợi ý phổ biến.
  - **Câu hỏi thu thập sự thật:** hỏi về điều **đã tồn tại**: quy trình đang chạy, hệ thống đang
    dùng, quy tắc đang áp dụng, ai đang làm việc gì. Không gắn khuyến nghị, vì Claude không biết sự
    thật hơn người dùng. Ví dụ: "Hiện phòng khám nhắc lịch bệnh nhân bằng kênh nào?"
  - **Câu hỏi lựa chọn thiết kế:** hỏi hệ thống mới **nên** làm gì, khi doanh nghiệp chưa có quy
    định sẵn. Phương án khuyến nghị đặt đầu, ghi rõ là khuyến nghị và lý do một vế. Ví dụ: "Bệnh
    nhân có được tự chọn bác sĩ khi đặt lịch không?" khi phòng khám chưa có quy trình đặt online.
    Không chắc người dùng đã có sẵn câu trả lời thì hỏi theo kiểu này: họ chọn một lần là xong,
    đỡ phải giao quyền.
  - **Câu hỏi dạng danh sách** (những vai trò nào, hệ thống ngoài nào): cho chọn nhiều.
  - **Câu hỏi phạm vi:** một câu chọn nhiều "Việc nào nằm NGOÀI phạm vi?", liệt kê tối đa 4 việc
    cụ thể, và ghi rõ trong câu: việc không chọn được coi là *trong phạm vi*, chưa biết thì ghi vào ô
    khác. Không để "không chọn" mang hai nghĩa.
  - **Câu hỏi xác nhận gộp:** khi có nhiều `[Giả định]` nhỏ (kể cả bội số quan hệ), được gộp thành
    một câu liệt kê chúng, **tối đa 4 mục, đánh số** để người dùng chỉ được "sai mục 2"; nhiều hơn
    thì tách thành hai câu. Mỗi mục ghi rõ phương án Claude đang đề xuất. Ba phương án:
    `Đúng hết` / `Có chỗ sai` / `Có mục để Claude quyết`. Chọn `Có chỗ sai` thì hỏi tiếp chỗ nào.
    Mục người dùng để Claude quyết thì xử lý như giao quyền (mục 3.5). Người dùng trả lời một mục
    bằng câu hỏi ("tiền Việt có cần số lẻ không?"): trả lời ngắn một câu, rồi hỏi lại đúng mục đó
    ngay trong lượt, thành câu lựa chọn riêng; các mục khác đã trả lời thì chốt luôn.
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

Sửa tài liệu bằng công cụ sửa và ghi file (Edit, Write), không bằng lệnh shell như `sed -i`, `cat >>`
hay `python - <<EOF`. Người dùng thấy từng thay đổi dưới dạng diff, còn lệnh shell ghi file thường phải
xin quyền riêng ở mỗi lần chạy. Cùng một chỗ thay ở rất nhiều file (ví dụ đổi tên ở mục 3.7) thì ghi
script ra một file rồi chạy file đó. Script in chữ tiếng Việt thì dòng đầu đặt
`sys.stdout.reconfigure(encoding="utf-8")`: cửa sổ lệnh Windows mặc định không in được dấu, script dừng
giữa chừng khi mới sửa được một phần.

Mọi dòng chữ Claude viết ra đều hiện cho người dùng, kể cả dòng đầu tiên của lượt và câu ngắn xen giữa
các lần gọi công cụ, nên viết tất cả bằng tiếng Việt và cho người dùng đọc. Không viết ghi chú trạng thái
cho chính mình, bằng tiếng Anh hay tiếng Việt: việc đọc file, chạy script cứ gọi công cụ, không thuật lại.
Muốn báo đang ở bước nào thì viết một câu tiếng Việt cho người dùng ("Dự án mới, mình bắt đầu Bước 1.",
"Bước 3 đạt hết tiêu chí, mình chuyển sang cổng duyệt."). Thuật ngữ kỹ thuật và tên chuẩn trong tài liệu
giữ nguyên.

### 3.4. Kỷ luật phạm vi — Câu hỏi treo
Khi người dùng hoặc Claude nêu một vấn đề quan trọng nhưng thuộc bước sau, ghi ngay một dòng vào
`open-questions.md`, báo ngắn "đã ghi OQ-xx", rồi kéo cuộc trao đổi về bước hiện tại. Không bàn sâu,
không bỏ quên. Mã `OQ-01`, `OQ-02`… tăng dần, không dùng lại mã cũ.

### 3.5. Không suy diễn ngầm
- Mỗi điều ghi vào tài liệu phải đến từ người dùng, từ tài liệu họ chỉ ra, hoặc mang nhãn `[Giả định]`.
- Mỗi `[Giả định]` phải được đưa vào câu hỏi trong các lượt sau. Người dùng xác nhận thì bỏ nhãn,
  bác bỏ thì sửa.
- Người dùng **chọn để lại** một giả định chưa chốt được (ví dụ chờ bộ phận khác xác nhận): đổi nhãn ở
  chỗ chính thành `[Giả định — người dùng để lại]`, kèm ai sẽ xác nhận. Script chỉ báo INFO cho nhãn này
  (`[Giả định]` chưa hỏi thì báo WARN). Liệt kê nó ở cổng duyệt; ở Bước 4 ghi thêm vào dòng "Việc phải có
  trước khi viết code" của mục Bàn giao lập trình.
- **Người dùng giao quyền** ("chưa biết, bạn đề xuất đi", "tùy bạn"): coi là đã chốt theo đề xuất
  của Claude (người dùng chốt ngày 2026-12-18). Chọn phương án hợp lý nhất, nói lý do trong một
  câu, ghi vào tài liệu với nhãn `(Claude đề xuất)` thay cho `[Giả định]`, không hỏi lại. Mọi điểm
  `(Claude đề xuất)` được liệt kê lại ở cổng duyệt để người dùng xem một lần.
- Tên và nhãn Claude ghép từ dữ kiện đã được xác nhận thì không cần nhãn. Riêng **tên hệ thống
  trung tâm** phải được người dùng xác nhận một lần trước cổng duyệt (có thể nằm trong câu xác nhận
  gộp). Người dùng giao quyền đặt tên thì tên đó mang `(Claude đề xuất)`, và được trình ở cổng duyệt
  như mọi điểm đề xuất khác. Duyệt bước là đã xác nhận.
- Không dùng hai tên cho một khái niệm. Tên chuẩn là tên trong Từ điển (mục 5).

### 3.6. Đặt nhãn `[Giả định]` và `(Claude đề xuất)` ở đâu
**Mỗi điểm chỉ gắn nhãn ở một chỗ chính** (người dùng chốt ngày 2026-12-18). Các chỗ khác nhắc tới
điểm đó viết bình thường. Nhờ vậy sơ đồ gọn và nhãn mũi tên ít chồng hơn. Chỗ chính chọn theo thứ
tự ưu tiên:
1. ô **Định nghĩa** của dòng Từ điển nói về điểm đó, nếu có;
2. nếu không, chỗ đầu tiên điểm đó xuất hiện: ô bảng Phạm vi, nhãn `Rel`, nhãn quan hệ `erDiagram`,
   tên hoặc mô tả của `System` trung tâm, ô Hồ sơ Vùng, nhãn mũi tên của sơ đồ 1B, ô Bảng Bất
   biến hay Bảng Quyết định, nhãn nút lưu đồ, nhãn chuyển trạng thái, chú thích thuộc tính
   `erDiagram`, ô Câu hỏi treo. Giá trị `enum` chưa chốt: đặt nhãn ngay trước giá trị đó trong chú
   thích (`enum status "HELD, SETTLED, [Giả định] DISPUTED"`); script bỏ nhãn khi so giá trị.
3. Ở Bước 3 (không có Từ điển): ô Quyết định của ADR, rồi ô ma trận Giao tiếp, rồi nhãn `Rel`.
4. Ở Bước 4: ô Quyết định của ADR; nếu không, ô bảng Quy ước vật lý chung, chú thích cột trên
   `erDiagram` Chặng 3, ô bảng của `04-*.md`, dòng Từ điển Tầng 3. Câu treo người dùng giao quyền
   `Hoãn`: ô Trạng thái của Câu hỏi treo, dạng `Hoãn — (Claude đề xuất) <lý do>`.

Trong một nhãn, đặt nhãn đánh dấu **ngay trước phần chưa chốt**. Cả nhãn chưa chốt thì đặt ở đầu.
Ví dụ: `"Tạo, đổi, hủy lịch hẹn; (Claude đề xuất) xác nhận đã nộp cọc"`.

Không bao giờ đặt ở: nhãn hiển thị (tham số thứ 2) của `Person` và `System_Ext`, tên thực thể, tên
thuộc tính, cột Thuật ngữ chuẩn, cột Tên hiển thị, mã vùng, tên vùng, nhãn làn của lưu đồ, tên
trạng thái trên `stateDiagram-v2`. Đó là những chỗ phải khớp tên từng ký tự.
Không dùng comment `%%` để đánh dấu: comment không hiện khi render.

Khi điểm được xác nhận hoặc bị bác bỏ: bỏ nhãn ở chỗ chính, rồi sửa mọi chỗ nhắc tới điểm đó nếu
nội dung đổi.

### 3.7. Đổi tên trong lúc làm
Người dùng đổi tên một khái niệm (tên hiển thị hay thuật ngữ chuẩn): tìm tên cũ trong **toàn bộ**
thư mục tài liệu và sửa hết, gồm nhãn và alias trên sơ đồ, dòng Từ điển, ô bảng Phạm vi, Câu hỏi
treo, và văn bản trong các ô định nghĩa khác. Script kiểm chỉ bắt chỗ lệch giữa sơ đồ và Từ điển,
không bắt tên cũ còn sót trong câu chữ.

## 4. Cổng duyệt cuối bước

Áp dụng cho **mọi** bước (người dùng chốt ngày 2026-12-18).

1. **Tự kiểm.** Chạy script kiểm và script render của bước (nếu có), rồi tự rà các tiêu chí cần
   đánh giá nghĩa trong checklist của bước. Sửa hết lỗi tìm được. Còn `[Giả định]` thì hỏi cho xong
   trước (một câu xác nhận gộp thường là đủ). Xét từng `WARN`: sửa, hoặc giữ nếu có lý do đúng. `WARN`
   nói phải hỏi người dùng (cầu dao 3 vòng, vùng bị gợn sóng nhiều lần…) thì hỏi bằng câu lựa chọn và
   làm theo trả lời **trước** khi xin duyệt, không giữ lại. Bước đang được **duyệt lại** sau khi mở lại (có bước sau
   `Cần rà lại`) thì chạy thêm `scripts/check_all.py` để thấy ngay bước sau nào bị ảnh hưởng, và nêu điều
   đó ở phần trình bày (mục 9).
2. **Đặt trạng thái** bước là `Chờ duyệt` trong `README.md`, chạy lại script kiểm với `--gate`.
   Còn FAIL thì đặt lại `Đang làm` và sửa. Đạt thì ghi dòng nhật ký `Xin duyệt`.
3. **Trình kết quả** trong một tin nhắn gọn:
   - danh sách file đầu ra, mỗi file một dòng nói nó chứa gì (số phần tử, số thuật ngữ…);
   - kết quả từng tiêu chí của checklist: đạt / chưa đạt, kèm lý do nếu chưa đạt;
   - các điểm `(Claude đề xuất)`: mỗi điểm một dòng, kèm lý do ngắn;
   - các Câu hỏi treo phát sinh trong bước và bước dự kiến giải quyết;
   - các `[Giả định — người dùng để lại]`;
   - các `WARN` còn giữ, mỗi cái một dòng kèm lý do giữ; sơ đồ chưa kiểm được hình (không có cách
     render) cũng nêu ở đây.
4. **Hỏi duyệt** bằng câu hỏi lựa chọn: `Duyệt Bước N` / `Cần sửa`. Người dùng chọn `Cần sửa` thì
   ghi nhật ký, đặt lại `Đang làm`, sửa, rồi quay lại bước 1 của cổng. Lần trình sau chỉ nêu
   **những gì đã đổi** so với lần trước, kèm kết quả checklist đầy đủ và danh sách `(Claude đề xuất)`.
5. **Chỉ coi là đã duyệt** khi người dùng trả lời rõ ràng là duyệt bước này. Câu như "ok", "tiếp
   đi" nói về việc khác thì không tính. Người dùng duyệt dù còn tiêu chí chưa đạt thì vẫn tính,
   nhưng ghi các tiêu chí đó vào cột Ghi chú của nhật ký.
6. **Sau khi duyệt:** đổi trạng thái thành `Đã duyệt (YYYY-MM-DD)`. Các điểm `(Claude đề xuất)` nay
   là quyết định đã được duyệt: **bỏ nhãn khỏi tài liệu** và liệt kê chúng trong cột Ghi chú của dòng
   nhật ký `Duyệt` (người dùng chốt ngày 2026-12-18). Rồi dừng. Không tự bắt đầu bước sau trong cùng
   lượt.
   - Bước sau **đã có** trong skill: gợi ý người dùng mở phiên chat mới để bắt đầu nó (Phase Reset:
     ngữ cảnh sạch; phiên mới đọc `README.md` là biết làm tiếp từ đâu). Người dùng muốn làm tiếp
     ngay trong phiên này thì được.
   - Bước sau **chưa có** đặc tả: báo bước đó chưa có trong skill. Khi skill có bước đó thì mở
     phiên mới để bắt đầu.
   - **Bước 4 là bước cuối.** Duyệt xong là khép hồ sơ thiết kế: ghi mục "Bàn giao lập trình" vào
     `README.md` và luật dùng từ điển vào `CLAUDE.md` ở gốc dự án (`step-4-detailed-design.md`
     mục 13), gợi ý mở phiên mới để viết code, rồi dừng. Skill không viết code.

## 5. Cơ chế A — Từ điển phân tầng có kế thừa

**Ba tầng**, tầng dưới mặc định kế thừa tầng trên và **không định nghĩa lại** khái niệm đã có:

| Tầng | Tên | Lập ở | Nằm ở đâu | Chứa gì |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Từ điển Cốt lõi | Bước 1 | `glossary.md`, mục Tầng 1 | Khái niệm gốc toàn cục: tác nhân, hệ thống ngoài, thực thể hạt nhân, quy tắc/đại lượng toàn cục |
| 2 | Từ điển Vùng nghiệp vụ | Bước 2 | `domains/<MÃ VÙNG>.md`, mục Từ điển Vùng | Thực thể Nhóm 1 và Nhóm 2 của vùng, công thức dẫn xuất (vd. `AVAILABLE_BALANCE`), chính sách của vùng (vd. `HOLD_TTL`), vết tái cấu trúc từ Bước 1 |
| 3 | Từ điển Cục bộ | Bước 4 | ngay dưới từng `sequenceDiagram` của `04-flows.md` | Lệnh, sự kiện, tham số kỹ thuật chỉ xuất hiện trong sơ đồ đó |

Bảng kỹ thuật Nhóm 3 (chống trùng, Outbox…) không vào Từ điển: định nghĩa và hạn dọn của chúng nằm ở
bảng vòng đời bảng Nhóm 3 của `04-data.md` (tin #75), để Từ điển giữ thuần khái niệm nghiệp vụ.

**Sau khi thiết kế khép**, từ điển (ba tầng, cùng bảng vòng đời Nhóm 3 và tên trạng thái) là từ vựng
bắt buộc của giai đoạn triển khai: luật nằm ở `CLAUDE.md` của dự án, do Bước 4 ghi khi được duyệt
(`step-4-detailed-design.md` mục 13; người dùng chốt ngày 2026-12-20).

Khuôn bảng cụ thể của mỗi tầng do file hướng dẫn của bước lập ra tầng đó quy định.

**Tham số nghiệp vụ thuộc tầng nào:**
- Giá trị người dùng nêu như một quy tắc kinh doanh áp dụng **toàn hệ thống** (giữ chỗ 15 phút,
  phụ thu ngày lễ 20%, hủy trước 24h hoàn 90%) thuộc **Tầng 1**.
- Công thức và chính sách **chỉ một vùng dùng** (số dư khả dụng, thời hạn giữ tiền) thuộc
  **Tầng 2** của vùng đó, kèm giá trị nghiệp vụ nếu người dùng đã nêu. Giá trị đã có ở Tầng 1 thì
  không chép xuống Tầng 2: nhãn và công thức gọi thẳng tên dòng Tầng 1.
- Tham số kỹ thuật chỉ xuất hiện trong một sơ đồ của Bước 4 (chu kỳ quét, số lần thử lại) thuộc
  **Tầng 3**, và trỏ về dòng tầng trên chứa giá trị nghiệp vụ của nó nếu có. Bước 3 không lập Từ điển:
  tên container, schema, mẫu hình được giải thích ngay trong mô tả container và trong ADR.

**Luật bất biến `Entity ⊂ Từ điển`:**
- Mọi thực thể trên **mọi** `erDiagram` phải có một dòng định nghĩa ở tầng tương ứng, và tên phải
  khớp từng ký tự với cột *Thuật ngữ chuẩn*. Ở Chặng 3, bảng vật lý viết `snake_case`: chú thích khóa
  chính của bảng ghi tên chuẩn của thực thể Chặng 2 (`Nhóm 1: ACCOUNT`); bảng Nhóm 3 có dòng ở bảng
  vòng đời thay cho dòng Từ điển.
- Từ điển còn chứa các khái niệm không thành thực thể: vai trò, chính sách, hạn mức, công thức,
  lệnh, sự kiện.

**Khi khái niệm thay đổi ở bước sau** (đổi tên, tách nhỏ, gộp, hạ cấp thành công thức, nâng một
khái niệm thành thực thể): không xóa
dòng từ điển cũ một cách im lặng. Làm cả hai việc (người dùng chốt ngày 2026-12-18):
1. **Ghi chú trỏ tới** ở cuối ô Định nghĩa của dòng cũ, dạng `→ Bước N: <thay bằng gì, ở đâu>`.
   Ví dụ: `→ Bước 2: tách thành LEDGER_ENTRY và BALANCE_HOLD, số dư khả dụng thành công thức
   AVAILABLE_BALANCE (vùng LEDGER)`. Ghi chú này không đổi nghĩa đã duyệt nên **không phải mở lại**
   bước cũ. Không sửa gì khác trong dòng cũ.
2. **Ghi vết** ở cột Nguồn gốc của dòng tầng mới, nêu tên cũ.

Nhờ vậy không ai đọc tài liệu cũ rồi làm ra thiết kế hay code mâu thuẫn với tài liệu mới.

## 6. Cơ chế B — erDiagram duy nhất, tiến hóa qua 3 chặng

**Chỉ dùng `erDiagram`** cho mô hình thực thể ở mọi bước. Không dùng `classDiagram` hay loại khác.

**Phạm vi "Entity"** là các đối tượng mang dữ liệu và trạng thái của toàn hệ thống, gồm 3 nhóm:

| Nhóm | Tên | Ví dụ |
| :--- | :--- | :--- |
| 1 | Thực thể kinh doanh cốt lõi | Khách hàng, Đơn hàng, Tài khoản, Hóa đơn |
| 2 | Thực thể trung gian & trạng thái nghiệp vụ | `SOFT_RESERVATION`, `BALANCE_HOLD`, `STATUS_HISTORY`, yêu cầu hoàn tiền |
| 3 | Thực thể kỹ thuật & vận hành | `IDEMPOTENCY_RECORD`, `OUTBOX_EVENT`, `DEAD_LETTER_MESSAGE`, nhật ký gọi webhook |

Cùng một chữ có thể ở hai nhóm: lô chạy máy để khớp file với đối tác là Nhóm 3, còn phiên đối
soát mà nhân viên nghiệp vụ mở, xử lý và đóng (`RECON_BATCH`) là Nhóm 1.

**Không bao giờ** đưa vào `erDiagram` các thành phần hạ tầng hay mã nguồn: server, module,
controller, service, repository, middleware, worker. Ở đây là nghĩa kỹ thuật (lớp `OrderService`,
`UserRepository`…). Khái niệm kinh doanh trùng chữ vẫn là thực thể bình thường: dịch vụ nha khoa
(`DENTAL_SERVICE`), tin tuyển dụng (`JOB_POSTING`), sổ hành trình (`DRIVER_LOG`).

**Ba chặng:**

| Chặng | Ở đâu | Nội dung |
| :--- | :--- | :--- |
| 1 | Bước 1 | Thực thể hạt nhân: chỉ Nhóm 1 cơ bản, mức khái niệm |
| 2 | Bước 2, sau khi phân rã vùng nghiệp vụ | Tái cấu trúc Chặng 1, thêm Nhóm 2, mỗi vùng một `erDiagram` |
| 3 | Bước 4, mỗi schema một `erDiagram` | Vật lý: xóa hộp `_REF` thành cột ID không khóa ngoại, cấy bảng Nhóm 3 từ mầm của Bước 3, kiểu cột theo hệ quản trị, `PK`/`FK`/`UK`/`CHECK`, chỉ mục. Bước 3 giữ nguyên Chặng 2, chỉ đặt "mầm" Nhóm 3 trong ma trận Giao tiếp |

Quy chuẩn chi tiết của Chặng 2 nằm trong `references/step-2-domains.md`; của Chặng 3 trong
`references/step-4-detailed-design.md` mục 8.

**Quyền tái cấu trúc:** sơ đồ của chặng trước là bản nháp, không phải khuôn cứng. Chặng sau được
quyền xóa, tách, gộp, đổi tên hay hạ cấp thực thể của chặng trước. Ví dụ: `BALANCE` ở Chặng 1 có
thể thành bút toán `LEDGER_ENTRY` cộng `BALANCE_HOLD` ở Chặng 2, còn *Số dư khả dụng* về Từ điển
dưới dạng công thức. Mỗi lần như vậy phải cập nhật Từ điển theo mục 5. Sơ đồ của chặng trước
**giữ nguyên** trong tài liệu của bước cũ làm lịch sử; không sửa đè.

## 7. Quy ước Mermaid chung

- Mỗi sơ đồ một khối ` ```mermaid `. Dòng đầu là loại sơ đồ (`C4Context`, `erDiagram`…). Riêng sơ
  đồ C4 (`C4Context`, `C4Container`) có thêm một dòng đứng trước:
  `%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%`. Mermaid xếp sơ đồ C4 theo bề
  ngang màn hình; với lề mặc định, màn rộng 1280 px chỉ chứa 3 khối một hàng, nên cùng một sơ đồ ra
  hai hình khác nhau trên laptop và màn lớn. Thu lề như trên thì 4 khối một hàng vừa từ 1280 px trở
  lên.
- Chuỗi hiển thị đặt trong `"..."`. Bên trong chuỗi không dùng dấu `"`. Cần trích dẫn thì dùng `'...'` hoặc `«...»`.
- **Tên chuẩn** (tên thực thể `erDiagram`, cột Thuật ngữ chuẩn của Từ điển) viết bằng **tiếng
  Anh, chỉ ký tự ASCII**, không dấu cách, thống nhất một kiểu cho cả dự án: `UPPER_SNAKE_CASE`
  (mặc định) hoặc `PascalCase`. Người dùng chốt ngày 2026-12-18, vì các bước sau ánh xạ tên này
  sang code. Tên tiếng Việt đặt ở cột Tên hiển thị. Riêng bảng và cột vật lý ở Chặng 3 (Bước 4)
  viết `snake_case`.
- Không dùng thẻ HTML (`<br>`) trong nhãn. Nhãn dài thì rút gọn câu. Ngoại lệ duy nhất:
  `sequenceDiagram` của Bước 4 được xuống dòng nhãn bằng `<br/>` (nhãn liệt kê nhiều mã lỗi, ghi chú
  giao dịch), vì nhãn dài giữa hai cột liền nhau kéo giãn cả sơ đồ.
- **Nhãn mũi tên ngắn** (`flowchart`, `stateDiagram-v2`, `erDiagram`): khoảng 2–8 từ. Mermaid
  không cho đặt vị trí nhãn bằng tay ở các loại sơ đồ này, nên nhãn dài là nguyên nhân chính của
  chồng chữ. Chi tiết để ở bảng ngay dưới sơ đồ.
- Id nút và id `subgraph` viết ASCII, không dấu cách; mỗi dòng một khai báo hoặc một mũi tên.
- **Bẫy dấu chấm phẩy trong `sequenceDiagram`:** Mermaid coi `;` là xuống dòng, nên nhãn mũi tên hay
  ghi chú có `;` làm cả sơ đồ lỗi cú pháp. Dùng dấu phẩy.
- **Bẫy nhận nhầm loại sơ đồ:** trong sơ đồ không phải C4, không viết các chữ `C4Container`,
  `C4Component`, `C4Dynamic`, `C4Deployment` ở bất cứ đâu (kể cả trong nhãn). Mermaid thấy chữ đó
  là coi cả khối là sơ đồ C4 và báo lỗi cú pháp ở dòng 1. Viết "sơ đồ khối thực thi" thay vào.
- Sau khi sửa sơ đồ, đọc lại khối mã một lượt: thiếu ngoặc, thiếu dấu `"` hay alias chưa khai báo
  đều làm cả sơ đồ không render.
- Kiểm mọi sơ đồ bằng script render của skill (`scripts/render_check.py`): nó dò nhãn thiếu, nhãn
  chồng nhau hoặc đè lên hộp, mũi tên xuyên qua hộp cho `C4Context`, `C4Container`, `flowchart`,
  `stateDiagram-v2`, `erDiagram`, và chữ chồng nhau trên `sequenceDiagram`; nó cũng báo sơ đồ quá rộng
  (`small`: đọc ở khung 1000 px chữ còn dưới nửa cỡ). Có công cụ trình duyệt thì chạy với `--serve 0` rồi mở trang; không có
  (ví dụ Claude Code chạy không giao diện) thì chạy với `--headless` (`step-1-context.md` mục 9).

## 8. Quy mô dự án và đầu ra không áp dụng

Skill co giãn theo quy mô dự án (người dùng chốt ngày 2026-12-20). **Hạng quy mô** quyết định khung:
số cổng duyệt, sơ đồ nào bắt buộc, cách chia file. **Công tắc "Giao dịch nhạy cảm"** quyết định bộ luật
chống rủi ro của Bước 4. Cả hai ghi ở mục "Hồ sơ quy mô" của `README.md`; mọi bước và mọi script kiểm đọc
chúng. Chưa có mục đó (dự án làm từ trước khi skill có hạng) thì coi như hạng Chuẩn, có giao dịch nhạy cảm.

### 8.1. Ba hạng

Số đo lấy thẳng từ tài liệu: tác nhân và hệ thống ngoài trên `C4Context`, thực thể trên `erDiagram`
Chặng 1, vùng trong Hồ sơ Vùng, container ứng dụng trên `C4Container`. Số đo chưa có (bước chưa làm) thì
không xét.

| Hạng | Dấu hiệu | Khung |
| :--- | :--- | :--- |
| **Gọn** | Mọi số đo trong ngưỡng: ≤ 2 tác nhân, ≤ 1 hệ thống ngoài, ≤ 4 thực thể hạt nhân, ≤ 1 vùng, ≤ 2 container ứng dụng | Một vùng thì không có Sơ đồ 1A, 1B và điểm duyệt bản đồ vùng; 3.1 xác nhận một cấu hình thay cho bảng đánh đổi; **Bước 3 và 4 chung một cổng duyệt**; đầu ra không cần thì ghi `Không áp dụng` (mục 8.5) |
| **Chuẩn** | Còn lại | Như các file hướng dẫn bước |
| **Mở rộng** | ≥ 9 vùng, hay ≥ 8 container ứng dụng | Như Chuẩn, thêm nhóm vùng và sơ đồ theo nhóm ở Bước 2, sơ đồ khối theo hệ thống con ở Bước 3, file Bước 4 chia theo thư mục (mục 8.6) |

Mỗi file hướng dẫn bước có đoạn "Theo hạng" nói bước đó khác đi thế nào.

**Sát ngưỡng.** Hạng chỉ đi theo số đo, nên một khái niệm được vẽ thành thực thể hạt nhân hay chỉ là thuộc
tính (ví dụ tiền phạt) có thể làm cùng một dự án ra hai hạng khác nhau. Script kiểm báo `INFO sát ngưỡng`
khi một số đo chạm đúng mức tối đa của hạng (4 thực thể hạt nhân, 2 tác nhân, 2 container ứng dụng ở hạng
Gọn; 8 vùng hay 7 container ở hạng Chuẩn). Khi đó, lúc báo hạng (cổng Bước 1, hay khi một thay đổi làm số
đo đổi), nói thêm một câu: dự án đang sát ngưỡng, và khái niệm nào nếu vẽ thành thực thể riêng thì sẽ lên
hạng trên. Người dùng muốn lên hạng thì ghi theo mục 8.4; không thì giữ hạng theo số đo.

### 8.2. Công tắc "Giao dịch nhạy cảm"

`Có` khi hệ thống ghi đồng thời lên một giá trị dùng chung mà ghi sai là mất tiền hay mất chỗ: tiền, số
dư, giữ chỗ, tồn kho, suất có hạn. Khi `Có`, Bước 4 bắt buộc bảng Kiểm soát đồng thời, luồng bảo vệ bất
biến, `Idempotency-Key` cho lệnh ghi (hay lý do miễn) và `UNKNOWN_TIMEOUT` ở cổng đối tác. Khi `Không`, bảng
và luồng đó được ghi `Không áp dụng`, `Idempotency-Key` là tùy chọn. Công tắc độc lập với hạng: dự án Gọn
mà giữ tiền vẫn bật.

### 8.3. Chốt ở cổng Bước 1

Trước cổng duyệt Bước 1, chạy `scripts/check_all.py` (dòng đầu in số đo và hạng đề xuất) rồi **ghi tạm**
mục "Hồ sơ quy mô" theo đề xuất (công tắc chưa rõ thì `Có`), Ghi chú `Đề xuất — chờ chốt ở cổng Bước 1`.
Ở cổng, hỏi kèm câu duyệt hai câu lựa chọn: hạng (câu lựa chọn thiết kế, hạng đã ghi đặt đầu là khuyến
nghị) và công tắc (câu thu thập sự thật: hệ thống có ghi đồng thời lên tiền, số dư, chỗ, tồn kho không).
Có câu trả lời thì ghi giá trị chốt và lý do (`step-1-context.md` mục 3e). **Duyệt lại Bước 1** (mở lại
sau khi khép, mục 9) thì không hỏi lại hạng (hạng đi theo số đo, mục 8.4); chỉ hỏi lại công tắc khi thay
đổi thêm hay bỏ việc ghi đồng thời lên giá trị dùng chung (mục 8.4, đoạn "Đổi công tắc"). Khuôn của mục,
đặt ngay dưới dòng "Câu hỏi treo của mọi bước" trong `README.md`:

```
## Hồ sơ quy mô

Chốt ở cổng Bước 1. Số đo lúc chốt: <số đo>.

| Mục | Giá trị | Ghi chú |
| :--- | :--- | :--- |
| Hạng | Gọn / Chuẩn / Mở rộng | <số đo quyết định hạng> |
| Giao dịch nhạy cảm | Có — <giá trị dùng chung> / Không — <lý do> | <bộ luật bật hay tắt> |

Lịch sử đổi hạng: chưa có.
```

Script kiểm Bước 1 đòi mục này khi xin duyệt.

### 8.4. Đổi hạng khi dự án lớn lên

**Nhận diện.** Mọi script kiểm (từ Bước 1) và `check_all.py` đo lại quy mô mỗi lần chạy, so với hạng đã
ghi. Số đo vượt ngưỡng hạng đã ghi thì báo "cần nâng hạng": WARN khi đang làm, FAIL ở cổng duyệt và ở
`check_all.py`. **Script báo lúc nào thì nâng hạng lúc đó**, kể cả giữa thủ tục mục 9 (thường lộ ra ngay
khi dựng nháp Bước 1 vừa mở lại), không đợi tới cổng hay cuối thủ tục.

**Nâng hạng** (người dùng chốt ngày 2026-12-20: skill tự nhận diện, tự nâng hạng, bổ sung tài liệu còn
thiếu rồi báo người dùng). Ngay trong lượt phát hiện:
1. Ghi hạng mới vào Hồ sơ quy mô. Thêm một dòng vào bảng "Lịch sử đổi hạng" (thay dòng "chưa có"), cột:
   Ngày, Từ, Sang, Lý do (số đo vượt ngưỡng), Đầu ra bổ sung. Ghi nhật ký cổng duyệt `Đổi hạng`.
2. Lập danh sách bổ sung **từ bảng khung** (mục 8.1, 8.6): những gì hạng mới đòi mà hạng cũ không có, đối
   chiếu với tài liệu đang có. Không lấy nguyên FAIL của `check_all.py`: đang giữa một thay đổi (mục 9)
   thì FAIL gồm cả phần do thay đổi. Danh sách theo từng cặp hạng:
   - **Gọn → Chuẩn:** Bước 2 có từ hai vùng thì vẽ Sơ đồ 1A, 1B và qua điểm duyệt bản đồ vùng (một vùng
     thì vẫn không có, mục 8.5); Bước 3 và 4 từ nay duyệt riêng (xem dưới); 3.1 chỉ bày bảng đánh đổi khi
     thay đổi chạm 3.1, quyết định đã chốt không phải trình lại. Phân tích sâu vùng Core (lưu đồ, vòng
     đời) theo bộ lọc của Bước 2 cho phần qua bộ lọc.
   - **Chuẩn → Mở rộng:** các việc chia của mục 8.6 mà số đo đòi.
3. **Báo người dùng** trong một tin: "Dự án đã chuyển từ hạng X sang hạng Y vì <số đo>. Cần bổ sung:
   <đầu ra, ở bước nào>." Không xin phép nâng: hạng đi theo số đo. Người dùng muốn giữ hạng cũ thì ghi
   `Hạng | X (giữ theo người dùng: <lý do>)`; script không đòi nâng nữa.
4. Bổ sung: bước đã duyệt thiếu đầu ra thì chuyển `Cần rà lại`, thêm đầu ra theo file hướng dẫn của bước
   (suy ra từ tài liệu có sẵn, chỉ hỏi điểm mới thật), rồi duyệt lại, chỉ trình phần bổ sung (mục 9.3 ý
   4). Bước đang làm thì bổ sung ngay trong bước. Bổ sung xong, cột Đầu ra bổ sung ghi đủ.

**Rời hạng Gọn khi Bước 3 và 4 đã duyệt chung cổng.** Lần duyệt chung đó vẫn có hiệu lực; không phải
duyệt lại riêng chỉ vì đổi hạng. Từ lúc nâng, mọi lần duyệt Bước 3 hay 4 (kể cả khi rà lại) là cổng riêng;
script Bước 4 không còn nhận Bước 3 `Chờ duyệt`.

**Hạ hạng** không tự làm (bỏ đầu ra là mất dữ kiện): script chỉ báo INFO khi số đo hợp hạng thấp hơn.
Người dùng muốn hạ thì ghi lịch sử như trên; đầu ra đã có giữ nguyên.

**Đổi công tắc.** Công tắc "Giao dịch nhạy cảm" là sự thật về hệ thống, không đo được từ tài liệu. Thay
đổi sau khi khép mà thêm hay bỏ việc ghi đồng thời lên giá trị dùng chung (giữ chỗ, tồn kho, số dư…) thì
ở cổng duyệt lại Bước 1 hỏi lại câu công tắc (câu thu thập sự thật). Giá trị đổi thì làm như nâng hạng:
ghi giá trị mới và lý do vào Hồ sơ quy mô; thêm một dòng vào bảng "Lịch sử đổi hạng" (cột Từ, Sang ghi
`Công tắc Không` / `Công tắc Có`); nhật ký `Đổi công tắc`; báo người dùng một tin: "Công tắc Giao dịch nhạy
cảm đổi từ X sang Y vì <lý do>. Cần bổ sung ở Bước 4: <bảng Kiểm soát đồng thời, luồng bảo vệ bất biến,
`Idempotency-Key`…>". Đổi từ `Có` sang `Không` thì đầu ra đã có giữ nguyên.

### 8.5. Dòng `Không áp dụng`

Một đầu ra bắt buộc của bước mà dự án này không có gì để ghi (không có kênh
giao tiếp nào, không có luồng nào qua bộ lọc, không có bài toán đồng thời, không có chỉ mục ngoài khóa
chính…) thì thay bảng hay sơ đồ bằng **một dòng** ngay dưới tiêu đề của mục đó:

```
Không áp dụng: <lý do một vế, gắn với dữ kiện của dự án>
```

Ví dụ: `Không áp dụng: hệ thống một vùng, không có hệ thống ngoài.` Dự án chỉ có **một vùng** (ở mọi
hạng) thì Sơ đồ 1A, 1B ghi dòng này và không có điểm duyệt bản đồ vùng. Script kiểm nhận dòng này thay cho
bảng hay sơ đồ. Không dùng nó để bỏ qua một đầu ra có nội dung thật: lý do phải đúng với tài liệu (script
còn kiểm vài điều kiện, ví dụ ma trận Giao tiếp chỉ được "không áp dụng" khi Bước 1–2 không có kênh nào).
Mỗi file hướng dẫn bước ghi rõ mục nào được thay bằng dòng này.

### 8.6. Hạng Mở rộng

Mỗi việc chia chỉ làm khi chính số đo của nó vượt ngưỡng: dự án lên Mở rộng vì nhiều container mà ít
vùng thì không chia bản đồ vùng, và ngược lại.

| Số đo vượt ngưỡng | Bước | Thay đổi | Ở đâu |
| :--- | :--- | :--- | :--- |
| ≥ 9 vùng | 2 | Cột `Nhóm` trong Hồ sơ Vùng; Sơ đồ nhóm vùng; Sơ đồ 1A, 1B theo nhóm | `step-2-domains.md` mục 4.7 |
| ≥ 8 container ứng dụng | 3 | Một `C4Container` mỗi hệ thống con; bảng Cư trú, ma trận có thể chia theo hệ thống con | `step-3-architecture.md` mục 7, đoạn "Nhiều hệ thống con" |
| File `04-*.md` quá ~600 dòng | 4 | File thành thư mục cùng tên, mỗi phần một file | `step-4-detailed-design.md` mục 2, đoạn "Chia file theo thư mục" |

Bảng chia thành nhiều bảng **cùng dòng tiêu đề** được script đọc như một bảng (ở mọi bước). Nâng từ Chuẩn
lên Mở rộng thì các thay đổi trên là danh sách bổ sung của mục 8.4: bản đồ vùng chia theo nhóm phải qua
lại điểm duyệt Mục 1 (chỉ trình phần chia nhóm; ranh giới vùng không đổi thì không hỏi lại).

## 9. Thay đổi sau khi thiết kế khép — giữ hồ sơ đồng bộ

Hồ sơ trong `docs/design` là **nguồn sự thật** của thiết kế suốt đời dự án, không chỉ tới lúc khép
(người dùng chốt ngày 2026-12-20). Mục này áp dụng khi mọi bước đã duyệt mà dự án còn thay đổi, và cho mọi
lần mở lại một bước đã duyệt.

**9.1. Thay đổi tới từ đâu.** Người dùng yêu cầu đổi thiết kế hay thêm tính năng; phiên viết code gặp
việc lệch hồ sơ (luật "giữ thiết kế đồng bộ" trong `CLAUDE.md`, `step-4-detailed-design.md` mục 13);
người dùng hay phiên viết code phát hiện code đã lệch hồ sơ từ trước.

**9.2. Phân loại: bước sớm nhất bị chạm.**

| Thay đổi chạm tới | Bước sớm nhất |
| :--- | :--- |
| Tác nhân, hệ thống ngoài, phạm vi, tính năng người dùng thấy được | 1 |
| Thực thể, quan hệ, quy tắc, bất biến, trạng thái, vòng đời, vùng nghiệp vụ | 2 |
| Container, kho dữ liệu, mức cô lập, kênh giao tiếp, cơ chế chịu lỗi | 3 |
| Bảng, cột, chỉ mục, hợp đồng, luồng giao dịch, khóa, mã lỗi | 4 |

Chỉ đổi **chữ** mà không đổi nghĩa (tên hiển thị, lỗi chính tả, câu định nghĩa rõ hơn): sửa thẳng chỗ đó,
ghi nhật ký `Sửa chữ Bước N`, chạy `scripts/check_all.py`. Không mở lại bước nào. Đường này cũng dùng được
khi đang làm một bước sau mà lộ ra một chi tiết nhỏ của bước trước đã duyệt, không đổi phạm vi hay quyết
định (ví dụ thêm một việc cho tác nhân đã có): hỏi người dùng `Sửa chữ Bước N` / `Mở lại Bước N`.

**9.3. Thủ tục.**
1. **Nói rõ và hỏi.** Nêu thay đổi chạm bước nào, phần tử nào, kéo theo bước sau nào. Người dùng đã chọn
   `Cập nhật thiết kế trước — mở lại Bước N` theo luật đồng bộ trong `CLAUDE.md` là đã yêu cầu rõ: không
   hỏi lại. Người dùng chưa yêu cầu mở lại rõ ràng thì hỏi một câu lựa chọn: `Mở lại Bước N` (khuyến nghị khi thay đổi cần làm
   ngay) / `Hoãn` (ghi Câu hỏi treo chặng `Bước N — …`, để phiên bản sau). Giao quyền không đủ để mở lại
   (mục 2): hỏi lại một câu đơn.
2. **Mở lại Bước N** theo mục 2: `Đang làm`, nhật ký `Mở lại` kèm thay đổi; mọi bước sau đang `Đã duyệt`
   chuyển `Cần rà lại`. Ghi thay đổi vào dòng `Ghi chú cho bước con sau:` (hay dòng tương đương) ở mục
   tiến độ của Bước N để phiên sau biết đang đổi gì; Bước 1 không có mục tiến độ thì ghi ở cột Ghi chú
   của dòng nhật ký `Mở lại`. Câu treo `Hoãn` mà thay đổi này đưa lại vào phạm vi thì đổi thành
   `Đã giải quyết — <ở đâu>` khi thiết kế xong phần đó, không mở câu mới.
3. **Chỉ làm lại phần bị chạm**, theo file hướng dẫn của Bước N (Bước 2: vùng bị chạm, qua Delta Queue;
   Bước 3, 4: bước con bị chạm và các chiều sửa ngược). Rồi cổng duyệt Bước N (mục 4), kèm kết quả
   `check_all.py` và danh sách phần tử ở bước sau có thể bị chạm.
4. **Rà lại từng bước `Cần rà lại`**, từ sớm tới muộn:
   - chạy script kiểm của bước đó với `--gate` (đã có trong `check_all.py`) và tự rà các phần tử trong
     danh sách ở ý 3;
   - không có gì phải đổi: trả trạng thái về `Đã duyệt (ngày duyệt cũ)`, ghi nhật ký `Rà lại` "không
     đổi"; không cần hỏi duyệt;
   - phải đổi: đặt `Đang làm`, ghi nhật ký `Mở lại` kèm phần phải đổi, sửa đúng phần bị chạm, rồi cổng
     duyệt bước đó, chỉ trình phần đã đổi.
5. **Bước 4 được duyệt lại:** cập nhật mục "Bàn giao lập trình" (ADR mới, câu treo đã `Hoãn`) và các
   khối luật trong `CLAUDE.md` nếu nội dung của chúng đổi.
6. **Kết thúc:** `check_all.py` không còn FAIL; báo người dùng một tin gọn: bước nào đã đổi gì, bước nào
   rà lại không đổi, phần code nào giờ mới được viết hay sửa.
7. **Đo lại quy mô lần cuối** (mục 8): hạng đã nâng giữa chừng thì xác nhận bảng "Lịch sử đổi hạng" ghi đủ
   đầu ra bổ sung; chưa nâng mà số đo vượt ngưỡng thì nâng ngay theo mục 8.4.

**9.5. Dữ liệu thật đã có.** Thay đổi chạm bảng đang có dữ liệu (cột mới `NOT NULL`, tách bảng, đổi kiểu,
ràng buộc chặt hơn) thì hỏi một câu thu thập sự thật: hệ thống đã chạy với dữ liệu thật chưa, dòng cũ xử
lý thế nào (giá trị mặc định, điền tay, bỏ). Ghi cách xử lý vào "Việc phải có trước khi viết code" của mục
Bàn giao lập trình; migration dữ liệu là việc của phiên viết code.

**9.4. Code đã lệch hồ sơ.** Skill không đọc mã nguồn để so. Phiên viết code theo luật trong `CLAUDE.md`
báo chỗ lệch; khi đó hỏi một câu lựa chọn: `Đưa thay đổi của code vào hồ sơ` (đi thủ tục 9.3) / `Sửa code
theo hồ sơ`. Không tự chọn thay người dùng.

