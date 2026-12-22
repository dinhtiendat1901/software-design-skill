# Đồng bộ thiết kế & co giãn theo quy mô — Những điểm Claude tự quyết theo khuyến nghị

Ngày 2026-12-20. Bạn giao hai mục cần cải tiến: "Skill luôn đảm bảo cập nhật thiết kế và tài liệu mới
nhất" và "Skill co giãn linh hoạt theo quy mô dự án", kèm lời dặn: "Nếu có điều gì cần tôi quyết định,
hãy lựa chọn theo khuyến nghị của bạn." Giữa chừng bạn bổ sung: skill phải nhận diện lúc dự án đổi quy
mô, cập nhật hạng, bổ sung thiết kế và tài liệu còn thiếu, rồi báo người dùng.

File này liệt kê mọi điểm mình đã tự chọn. Mỗi điểm ghi: **đã chọn**, *phương án khác*, và lý do.

Không liệt kê ở đây, vì bạn đã tự chốt:
- 4 điểm qua câu hỏi lựa chọn: ba hạng Gọn / Chuẩn / Mở rộng; chốt hạng ở cổng Bước 1; hạng Gọn gộp
  cổng Bước 3 và 4; làm và commit giai đoạn 1 trước.
- Hướng vá đồng bộ mình đề xuất (bạn đồng ý cả gói).

Commit: `a6d5903` (giai đoạn 1: dòng `Không áp dụng`, sửa chỗ hướng dẫn lệch script), `854b78b` (đồng
bộ sau khi khép), `60b90d7` (giai đoạn 2: hạng, công tắc, hạng Gọn, nâng hạng), `9c13249` (giai đoạn 3:
hạng Mở rộng), `e60d7fa` (sửa sau chạy thử 1), và commit cuối (sửa sau chạy thử 2, file này).

**Nên xem lại trước tiên** (ảnh hưởng lớn nhất nếu bạn muốn khác):
- 5.2: nâng hạng tự động, không xin phép, chỉ báo;
- 8.3: xác thực (đăng nhập) không thành vùng nghiệp vụ;
- 8.7: dự án một vùng không vẽ bản đồ vùng ở mọi hạng;
- 2.1: ngưỡng của ba hạng;
- 2.3: chỉ một công tắc "Giao dịch nhạy cảm";
- 1.3: bước rà lại mà không đổi gì thì tự về ngày duyệt cũ, không hỏi lại;
- 3.1: hạng Gọn vẫn giữ 4 file `04-*.md`.

**Kết quả kiểm cuối:** 343 test đạt. Hai ví dụ (ngân hàng hạng Chuẩn, sổ mượn sách hạng Gọn) qua
`check_all.py` 0 FAIL, mọi bước 0 WARN. 45/45 sơ đồ Mermaid của skill render sạch, không sơ đồ nào quá
rộng. Hai lần chạy thử bằng agent đóng vai Claude, người dùng mô phỏng chọn theo khuyến nghị:
- **Dự án Gọn mới** (sổ chi tiêu cá nhân, 2 bảng): đi hết 4 bước, 11 lượt hỏi, cổng chung 3+4, 0 FAIL.
- **Dự án Gọn lớn lên** (sổ mượn sách thêm hội viên, đặt giữ sách, tiền phạt, nhắc qua Zalo): skill nhận
  ra vượt hạng ngay khi dựng nháp Bước 1 vừa mở lại (5 thực thể hạt nhân), tự nâng Gọn → Chuẩn, báo
  người dùng kèm danh sách cần bổ sung, đổi công tắc sang `Có`, rà lại và duyệt lại cả 4 bước, 0 FAIL.

Hai lần chạy thử báo tổng 23 chỗ vướng; mục 8 ghi các chỗ mình phải tự chọn cách sửa.

---

## 1. Giữ thiết kế đồng bộ sau khi khép

1.1. **Luật đồng bộ là khối thứ hai trong `CLAUDE.md`** (`software-design:dong-bo`), đứng riêng cạnh
khối luật từ điển. *Khác:* gộp vào khối luật từ điển. Vì: hai luật khác mục đích; khối riêng thì cập
nhật hay gỡ một luật không đụng luật kia, và script kiểm được từng khối.

1.2. **Trạng thái mới `Cần rà lại`.** Mở lại một bước thì mọi bước sau đã duyệt chuyển `Cần rà lại`.
*Khác:* đưa về `Đang làm`, hay giữ `Đã duyệt` và chỉ ghi chú. Vì: `Đang làm` lẫn với việc chưa xong;
giữ `Đã duyệt` thì không ai biết phải xem lại. Script chạy `--gate` trên bước `Cần rà lại`, nên chỗ lệch
lộ ra ngay.

1.3. **Bước rà lại mà không phải sửa gì thì tự về `Đã duyệt` với ngày duyệt cũ**, ghi nhật ký `Rà lại`,
không hỏi người dùng. Bước có sửa thì qua cổng duyệt lại, chỉ trình phần đổi. *Khác:* luôn hỏi duyệt lại.
Vì: hỏi duyệt một thứ không đổi là thủ tục suông; nhật ký vẫn giữ vết.

1.4. **Script `check_all.py` kiểm cả hồ sơ theo trạng thái từng bước:** bước đã duyệt, `Chờ duyệt` hay
`Cần rà lại` chạy `--gate`; `Đang làm` chạy thường; `Chưa bắt đầu` bỏ qua; không có bảng trạng thái thì
thoát mã 2. *Khác:* chạy `--gate` cho mọi bước. Vì: bước đang làm dở mà bị đòi đủ đầu ra thì báo sai.

1.5. **Thủ tục 7 bước khi thay đổi sau khi khép** (`foundations.md` mục 9.3) và bảng phân loại thay đổi
(mục 9.2): sửa chữ, làm rõ, đổi thiết kế. Thay đổi chạm bước nào thì mở lại bước sớm nhất bị chạm.
*Khác:* luôn mở lại từ Bước 1. Vì: tốn công, người dùng phải duyệt lại thứ không đổi.

1.6. **Code lệch thiết kế** (mục 9.4): sửa thiết kế trước bằng skill, rồi mới sửa code. Luật này nằm
trong khối `CLAUDE.md`, nên phiên lập trình nào cũng đọc. *Khác:* cho sửa code trước, ghi nợ thiết kế.
Vì: nợ thiết kế hay bị quên; hồ sơ phải là nguồn sự thật.

1.7. **Bước sau ở `Cần rà lại` mà bước trước chưa duyệt lại** thì script chỉ báo INFO, không báo FAIL
"bước trước chưa duyệt". Vì: đó là trạng thái hợp lệ giữa thủ tục rà lại.

1.8. **Script Bước 4 đòi đủ hai dòng ở mục Bàn giao và hai khối `CLAUDE.md`** sau khi Bước 4 duyệt, chỉ
khi hồ sơ nằm ở `docs/design` của dự án. Ví dụ trong `assets/examples/` không có `CLAUDE.md` nên không
bị đòi.

## 2. Hạng quy mô và công tắc

2.1. **Ngưỡng ba hạng.** Gọn khi mọi số đo đều trong ngưỡng: tối đa 2 tác nhân, 1 hệ thống ngoài, 4
thực thể hạt nhân, 1 vùng, 2 container ứng dụng. Mở rộng khi có từ 9 vùng, hay từ 8 container ứng dụng.
Còn lại là Chuẩn. *Khác:* đếm bảng dữ liệu, hay cho người dùng tự xếp hạng. Vì: ví dụ 2 bảng của bạn
rơi vào Gọn; ví dụ ngân hàng (4 vùng, 2 container) là Chuẩn. Từ khoảng 9 vùng, một Sơ đồ 1A hay 1B bắt
đầu quá rộng, chữ nhỏ không đọc được; với container cũng vậy từ khoảng 8 khối.

2.2. **Số đo lấy thẳng từ tài liệu** (`C4Context`, `erDiagram` Chặng 1, Hồ sơ Vùng, `C4Container`). Bước
chưa làm thì không xét số đo của nó. *Khác:* hỏi người dùng quy mô. Vì: số ghi tay sẽ lệch dần với tài
liệu; đo từ tài liệu thì lúc nào cũng đúng.

2.3. **Chỉ một công tắc: "Giao dịch nhạy cảm"**, bật bộ luật chống rủi ro của Bước 4 (bảng Kiểm soát
đồng thời, luồng bảo vệ bất biến, `Idempotency-Key`). *Khác:* thêm công tắc "có hệ thống ngoài", "có
việc nền", "nhiều người dùng". Vì: những điều đó đã hiện trong tài liệu, script tự suy ra được; công tắc
chỉ dành cho điều tài liệu không tự nói ra.

2.4. **Dự án chưa có Hồ sơ quy mô** (làm từ trước khi skill có hạng) thì coi là hạng Chuẩn, có giao
dịch nhạy cảm. Vì: giữ nguyên bộ luật đầy đủ mà các dự án đó đã qua.

2.5. **Script kiểm Bước 1 đòi Hồ sơ quy mô khi xin duyệt** (FAIL ở `--gate`, im lặng khi đang làm).

2.6. **Người dùng giữ hạng cũ** bằng cách ghi `Gọn (giữ theo người dùng: <lý do>)` vào ô Hạng; script
thôi đòi nâng hạng. Vì: số đo có thể vượt ngưỡng mà dự án vẫn nhỏ thật (ví dụ thêm một vùng rất mỏng).

2.7. **Nơi ghi:** mục "Hồ sơ quy mô" trong `README.md`, ngay dưới dòng câu hỏi treo, bảng 3 cột Mục /
Giá trị / Ghi chú, cộng dòng "Lịch sử đổi hạng".

## 3. Hạng Gọn

3.1. **Hạng Gọn vẫn giữ 4 file `04-*.md`**, mục nào không có gì thì ghi `Không áp dụng`. Đây là chỗ
mình đi lệch ghi chú phương án (ghi chú định gộp thành một file `04-design.md`). Vì: nâng hạng sau này
không phải tách file; script và mục Bàn giao không phải có hai dạng.

3.2. **Một vùng thì không vẽ Sơ đồ 1A, 1B và bỏ điểm duyệt bản đồ vùng.** Dòng tiến độ ghi `Bản đồ
vùng (Mục 1): Không áp dụng — một vùng`. Gom ra từ hai vùng là đã vượt hạng Gọn, nên nâng hạng. (Ban đầu
luật này chỉ dành cho hạng Gọn; sau chạy thử 2 mở cho mọi hạng, xem 8.7.)

3.3. **3.1 hỏi một câu xác nhận cấu hình** thay cho bảng đánh đổi. ADR vẫn ghi, ô "Phương án đã loại"
một vế.

3.4. **Cổng chung Bước 3+4:** xong 3.4 thì Bước 3 đặt `Chờ duyệt`, ghi nhật ký `Xin duyệt` với cột Bước
`3 (chung cổng với 4)`, rồi vào Bước 4 ngay. Script Bước 4 chỉ nhận Bước 3 `Chờ duyệt` khi hạng là Gọn.
Duyệt xong ghi một dòng `Duyệt` với cột Bước `3+4`.

3.5. **Bỏ ba cảnh báo dành cho dự án lớn** khi hạng Gọn: "Chặng 1 thường 5–10 thực thể", "vùng Core
chưa có lưu đồ", "thực thể Nhóm 1 chưa có trên 1A".

3.6. **Ví dụ hạng Gọn mới:** `assets/examples/book-club/` (sổ mượn sách của câu lạc bộ, 2 bảng,
SQLite), qua đủ 4 script kiểm. *Khác:* chỉ mô tả trong hướng dẫn. Vì: ví dụ chạy được là cách nhanh
nhất để Claude bắt chước đúng định dạng.

## 4. Đầu ra không áp dụng (giai đoạn 1)

4.1. **Một dòng `Không áp dụng: <lý do>`** ngay dưới tiêu đề thay cho bảng hay sơ đồ. Script chỉ nhận
dòng này ở chỗ được phép và khi lý do đúng với tài liệu. Ví dụ: ma trận Giao tiếp chỉ được "không áp
dụng" khi 1B không có kênh và không có hệ thống ngoài. Luồng và bảng đồng thời chỉ được "không áp dụng"
khi công tắc là `Không`.

4.2. **Nhận mức cô lập 1 (chung schema) từ ô Quyết định của ADR 3.2**, ô phải nói "mức cô lập 1, chung
schema". *Khác:* tìm cụm "chung schema" trong toàn ADR. Vì: cách đó bắt nhầm phương án đã loại của ví
dụ ngân hàng.

4.3. **Luật biên `_REF` chỉ xét khi có ít nhất một vùng tham chiếu vùng khác.**

4.4. **Mẫu SQLite:** cột SQLite trong bảng kiểu dữ liệu; khóa chính, tiền và `BEGIN IMMEDIATE`. Dùng
`FOR UPDATE` hay `SKIP LOCKED` trên SQLite là FAIL vì SQLite không có.

4.5. **Ô ADR "Không có ngã rẽ"** cho bước con không có gì để quyết (ví dụ 3.3 của dự án một vùng).

## 5. Đổi hạng khi dự án lớn lên (phần bạn bổ sung)

5.1. **Mọi script kiểm và `check_all.py` đo lại mỗi lần chạy:** WARN khi đang làm, FAIL ở cổng duyệt
và ở `check_all.py`. *Khác:* chỉ `check_all.py` đo. Vì: bắt được sớm nhất, ngay ở bước đang làm.

5.2. **Nâng hạng tự động, không xin phép, rồi báo:** "Dự án đã chuyển từ hạng X sang hạng Y vì <số đo>.
Cần bổ sung: <đầu ra, ở bước nào>." Người dùng muốn giữ hạng cũ thì ghi theo 2.6. *Khác:* hỏi trước khi
nâng. Vì: lời bạn dặn là nhận diện, cập nhật hạng, rồi thông báo; hạng đi theo số đo.

5.3. **Không tự hạ hạng**; script chỉ báo INFO khi số đo hợp hạng thấp hơn. Vì: hạ hạng là bỏ đầu ra,
mất dữ kiện đã thu.

5.4. **Bổ sung đầu ra:** bước đã duyệt mà thiếu đầu ra của hạng mới thì chuyển `Cần rà lại`, thêm đầu ra
(suy ra từ tài liệu có sẵn, chỉ hỏi điểm mới thật), rồi duyệt lại, chỉ trình phần bổ sung. Từ Gọn lên
Chuẩn thì từ đó Bước 3 và 4 duyệt riêng.

5.5. **Vết ghi:** bảng "Lịch sử đổi hạng" (Ngày, Từ, Sang, Lý do, Đầu ra bổ sung) và sự kiện `Đổi hạng`
trong nhật ký cổng duyệt.

## 6. Hạng Mở rộng

6.1. **Mỗi việc chia chỉ làm khi chính số đo của nó vượt ngưỡng:** từ 9 vùng thì chia nhóm vùng; từ 8
container ứng dụng thì chia sơ đồ khối theo hệ thống con; file Bước 4 dài quá khoảng 600 dòng thì tách
thành thư mục. *Khác:* hạng Mở rộng là chia tất cả. Vì: dự án nhiều container mà ít vùng không cần nhóm
vùng, và ngược lại.

6.2. **Nhóm vùng:** cột `Nhóm` trong Hồ sơ Vùng; Sơ đồ nhóm vùng (mỗi nhóm một nút); mỗi nhóm một Sơ đồ
1A và một Sơ đồ 1B, tiêu đề "— nhóm `MÃ`"; tối đa 8 vùng mỗi nhóm; trao đổi giữa hai nhóm vẽ ở 1B của cả
hai.

6.3. **Hệ thống con:** mỗi hệ thống con một `C4Container`. Container của hệ thống con khác vẽ lại y hệt
(cùng alias, loại, nhãn, công nghệ) trong một khung riêng khai báo sau cùng; script render xác nhận cách
này vẽ sạch.

6.4. **File Bước 4 chia theo thư mục:** file con đánh số theo thứ tự đọc; con trỏ ghi đường dẫn file con;
script ghép các file rồi báo lỗi đúng file con và dòng.

6.5. **Bảng chia thành nhiều bảng cùng dòng tiêu đề được đọc như một bảng**, ở mọi script.

6.6. **Mức ép:** chia nhóm vùng là bắt buộc (FAIL) khi từ 9 vùng ở hạng Mở rộng. Sơ đồ khối từ 8
container mà chưa chia thì FAIL ở cổng, WARN khi đang làm. Chia file Bước 4 chỉ là hướng dẫn, script
không đòi. Dưới ngưỡng mà chia thì script báo WARN.

6.7. **Kiểm hạng Mở rộng bằng cách chia nhân tạo ví dụ ngân hàng** (2 nhóm vùng, 2 hệ thống con, thư mục
`04-data/`, `04-contracts/`). *Khác:* dựng hẳn một ví dụ 9 vùng. Vì: chi phí lớn; test nhân tạo đã đi qua
mọi nhánh của script.

## 7. Khác

7.1. **Mô tả skill (`description` trong `SKILL.md`)** viết lại để nói cả đồng bộ sau khi khép và co
giãn theo quy mô, giữ dưới giới hạn 1024 ký tự (1011).

## 8. Sửa sau hai lần chạy thử

8.1. **Cổng Bước 1: ghi tạm Hồ sơ quy mô theo đề xuất** (Ghi chú `Đề xuất — chờ chốt ở cổng Bước 1`),
rồi hỏi hạng và công tắc cùng câu duyệt. Có câu trả lời thì ghi giá trị chốt. Script báo WARN nếu Bước 1
đã duyệt mà còn chữ "chờ chốt". *Khác:* hỏi hai câu trước cổng. Vì: cách đó thêm một lượt hỏi; bản cũ
thì vòng vèo (script đòi hồ sơ trước khi hỏi).

8.2. **Tiếp tục phiên giữa cổng chung 3+4:** Bước 3 `Chờ duyệt` mà Bước 4 `Đang làm` thì làm tiếp Bước 4,
không hỏi duyệt Bước 3 riêng. Đây là ngoại lệ của luật "bước `Chờ duyệt` thì chỉ trình lại".

8.3. **Xác thực (đăng nhập) không thành vùng nghiệp vụ.** ADR 3.1 ghi cách xác thực một vế; Bước 4 ghi
header ở hợp đồng và hai mã chuẩn `TECH_UNAUTHENTICATED` (401) và `TECH_FORBIDDEN` (403). *Khác:* lập vùng
"Định danh". Vì: nguyên tắc 5 của Bước 2 cấm vùng theo tầng kỹ thuật; với dự án nhỏ, thêm một vùng chỉ vì
mật khẩu sẽ đẩy hạng lên vô cớ.

8.4. **Bất biến một trường mà tầng kiểm thực đầu vào chặn hết** (ví dụ số tiền `> 0`) không cần mã `DOM_*`
riêng; ô Quy tắc của dòng 6A ghi mã `INV-*` để giữ vết. *Khác:* bắt buộc thêm mã `DOM_*` không bao giờ xảy
ra. Vì: mã đó là mã chết.

8.5. **Hạng Gọn bớt câu hỏi:** 3.2 không hỏi lại kho dữ liệu đã có trong cấu hình người dùng đồng ý ở 3.1;
3.3 không hỏi khi ma trận "không áp dụng". `Idempotency-Key` chỉ phải ghi chú khi công tắc là `Có`.

8.6. **Danh sách bổ sung khi nâng hạng lấy từ bảng khung của hạng**, không lấy nguyên FAIL của
`check_all.py`, vì giữa một thay đổi thì FAIL trộn cả phần do thay đổi. Gọn → Chuẩn không bày lại bảng
đánh đổi cho quyết định 3.1 đã chốt. Lần duyệt chung 3+4 trước đó vẫn có hiệu lực; từ khi nâng, Bước 3 và
4 duyệt riêng.

8.7. **Dự án một vùng không vẽ bản đồ vùng ở mọi hạng** (trước chỉ hạng Gọn). Vì: chạy thử 2 lên Chuẩn mà
vẫn một vùng, phải vẽ 1A một khung, 1B một nút, và qua một điểm duyệt vô nghĩa.

8.8. **Đổi công tắc sau khi khép** làm như nâng hạng: ghi giá trị mới, thêm dòng vào cùng bảng "Lịch sử đổi
hạng" (cột Từ, Sang ghi `Công tắc Không` / `Công tắc Có`), sự kiện `Đổi công tắc`, báo người dùng kèm đầu
ra cần thêm. Khác với hạng, công tắc là sự thật nên vẫn hỏi lại (câu thu thập sự thật) ở cổng duyệt lại
Bước 1, chỉ khi thay đổi thêm hay bỏ việc ghi đồng thời. Hạng thì không hỏi lại khi duyệt lại Bước 1.
*Khác:* bảng lịch sử riêng cho công tắc. Vì: một bảng đủ dùng, ít chỗ phải nhìn.

8.9. **Nâng hạng ngay lúc script báo**, kể cả giữa thủ tục thay đổi; ý "đo lại quy mô" ở cuối thủ tục
thành lần xác nhận cuối. Vì: chạy thử 2 cho thấy vượt hạng lộ ra ngay ở nháp Bước 1.

8.10. **Khối luật đồng bộ trong `CLAUDE.md` có ba phương án mới:** `Cập nhật thiết kế trước — mở lại
Bước N` / `Hoãn` / `Làm theo hồ sơ hiện tại` (chỉ khi chỗ lệch là cách làm Claude định chọn). Chọn phương
án đầu là đã yêu cầu mở lại rõ ràng, skill không hỏi lại. Bỏ phương án `Bỏ thay đổi` (trùng nghĩa).

8.11. **Ghi vết khi thay đổi:** Bước 1 không có mục tiến độ nên ghi thay đổi ở dòng nhật ký `Mở lại`; bước
`Cần rà lại` mà phải sửa thì ghi `Mở lại`. Câu treo `Hoãn` được đưa lại vào phạm vi thì đổi thành `Đã giải
quyết — <ở đâu>`, không mở câu mới.

8.12. **Dữ liệu thật đã có** khi bảng đổi: hỏi một câu thu thập sự thật (đã có dữ liệu chưa, dòng cũ xử lý
thế nào), ghi vào "Việc phải có trước khi viết code". Migration là việc của phiên viết code.

8.13. **Chi tiết nhỏ của bước đã duyệt lộ ra ở bước sau** (ví dụ thêm một việc cho tác nhân đã có): hỏi
`Sửa chữ Bước N` (khuyến nghị) / `Mở lại Bước N`.

8.14. **Sửa script theo chạy thử:** câu treo hai chặng đóng bằng "phần còn lại: OQ-xx" được script Bước 3
nhận; script Bước 2 không báo "đã làm vùng khi bản đồ chưa duyệt" khi bản đồ đang được mở lại; dòng tổng
kết chỉ đếm điểm "đề xuất của Claude"; script Bước 3 im lặng về chỗ trống mẫu khi 3.1 đang chờ người dùng
chọn, và nhắc sớm câu treo chặng Bước 3 còn `Mở` khi 3.1–3.3 đã chốt; chỗ trống mẫu có chữ `FOR UPDATE`
không còn bị bắt nhầm là dùng SQLite sai.

8.15. **Không sửa:** hạng Gọn vẫn giữ 4 file `04-*.md` dù 3 file gần như chỉ có dòng `Không áp dụng`
(chạy thử 1 có nêu). Giữ theo 3.1.
