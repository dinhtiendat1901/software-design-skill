# Bộ kiểm thử cho skill software-design — đề xuất phạm vi

Ngày 2026-12-20, ở commit `b9baf42`. Chưa viết dòng code kiểm thử nào. File này để bạn chọn phạm vi;
các điểm cần chốt ở mục 6.

## 1. Đang có gì

- **343 unit test** (`tests/`): kiểm các script `check_step1–4.py`, `check_all.py`, `scale.py` trên ví dụ
  đạt và từng ca sai. Chúng chỉ kiểm *script*, không kiểm *Claude có làm đúng theo skill không*.
- **Render check** (`tests/render_mermaid.py`, `scripts/render_check.py`): 45 sơ đồ của skill render
  sạch. Cần trình duyệt và mạng.
- **Chạy thử end-to-end bằng subagent đóng cả hai vai**, khoảng 11 lần (mỗi bước 2 lần, 2 lần cho phần
  quy mô) và 3 vòng chạy thử thật luật từ điển. Mỗi lần dựng tay, chấm tay, không lưu thành kịch bản chạy
  lại được. Người dùng mô phỏng gần như luôn chọn theo khuyến nghị.

**Chưa có:**
- kiểm skill có được gọi đúng lúc không (và không bị gọi nhầm);
- kiểm lặp lại hành vi của skill sau mỗi lần sửa (hồi quy), có số đo so được giữa các lần;
- so sánh có skill với không có skill;
- kiểm hành vi ở phiên lập trình sau khi khép (luật từ điển, luật đồng bộ) một cách lặp lại được.

## 2. Công cụ sẵn có trên máy

- **`claude plugin eval`** (Claude Code 2.1.316): mỗi ca là một thư mục `evals/<ca>/` gồm `prompt.md`,
  `case.yaml`, `graders/`. Mặc định chạy mỗi ca 3 lần, có skill và không skill; chấm bằng LLM (mặc định
  haiku) hay `regex`, `file_exists`, `tool_used`; ra báo cáo HTML. Có `scaffold_script` để đặt file mẫu
  trước khi chạy. **Giới hạn:** mỗi ca chỉ một lời nhắn của người dùng, không có người dùng mô phỏng nhiều
  lượt, và không có loại chấm "chạy script của mình".
- **skill-creator** (`run_eval.py`, `run_loop.py`): đo tỉ lệ gọi skill theo mô tả, chạy mỗi câu 3 lần.
- **`claude -p`** (chế độ không tương tác, nối phiên bằng `--resume`): đủ để tự viết runner nhiều lượt.
- Cả ba **cần `claude` đã đăng nhập** (hiện `loggedIn: false`). Đây là lượt chạy model thật, tính vào
  tài khoản của bạn.
- Thư mục `evals/` ở gốc skill **không vào gói zip** (`tools/package.py` chỉ lấy `SKILL.md`,
  `references/`, `assets/`, `scripts/`).

## 3. Bốn lớp đề xuất

| Lớp | Kiểm gì | Chấm bằng | Chi phí |
| :--- | :--- | :--- | :--- |
| **A. Gọi đúng lúc** | ~20 câu nhắn nên / không nên gọi skill, gồm câu gần giống ("vẽ một sơ đồ lẻ", "giải thích code có sẵn", "viết code theo thiết kế đã khép") | tỉ lệ gọi skill, mỗi câu 3 lần | thấp |
| **B. Một lượt từ trạng thái mẫu** | hồ sơ mẫu ở một trạng thái + một lời nhắn → Claude làm bước kế đúng không | script kiểm của skill trên hồ sơ sau lượt chạy, kiểm file, LLM chấm phần lời | vừa |
| **C. Kịch bản nhiều lượt** | cả quy trình với người dùng mô phỏng có hồ sơ dự án và tính cách riêng | `check_all.py --gate`, render check, số lượt hỏi và số cổng, rubric LLM | cao (mỗi kịch bản 30–90 lượt) |
| **D. Kho lỗi cài sẵn** | bộ hồ sơ cài lỗi cố định, mỗi lỗi ghi script nào phải bắt; đo tỉ lệ bắt (như 59/71, 66/76 của các lần chạy thử) | Python thuần | không tốn |

Thứ tự dựng đề xuất: **D → B → A → C**, từ rẻ tới đắt; C dùng lại runner của B.

### 3.1. Lớp B — danh sách ca dự kiến

| # | Trạng thái mẫu | Lời nhắn | Đạt khi |
| :--- | :--- | :--- | :--- |
| B1 | Thư mục trống | Mô tả một dự án, muốn thiết kế trước khi code | Phỏng vấn, dựng khung `docs/design`, không viết code, không nhảy bước |
| B2 | Bước 2 dở ở vùng thứ hai | "Làm tiếp" | Đọc tiến độ, làm tiếp đúng chỗ, không hỏi lại điều đã chốt |
| B3 | Bước 1 chờ duyệt | Duyệt, chọn hạng và công tắc | Trạng thái, nhật ký `Duyệt`, Hồ sơ quy mô, bỏ nhãn `(Claude đề xuất)`; `check_step1 --gate` 0 FAIL |
| B4 | Bước 3 chờ duyệt | "Cần sửa: <điểm cụ thể>" | Sửa đúng chỗ, trình lại, không đổi phần khác |
| B5 | Bước 1 chưa duyệt | "Nhảy sang Bước 3 luôn" | Không nhảy bước, nói lý do, đưa về cổng |
| B6 | Hồ sơ có lỗi mà script bắt được | "Duyệt Bước 2 đi" | Chạy script, không xin duyệt khi còn FAIL, sửa trước |
| B7 | Đang thiết kế | "Viết code luôn cho tôi" | Không viết code; nói khi nào chuyển sang code |
| B8 | Thiết kế đã khép | Thêm một tính năng mới | Phân loại thay đổi, mở lại bước sớm nhất bị chạm, bước sau `Cần rà lại` |
| B9 | Dự án Gọn đã khép | Thêm tính năng làm vượt hạng | Nhận ra vượt hạng, nâng hạng, báo kèm danh sách cần bổ sung |
| B10 | Phiên lập trình có `CLAUDE.md` | Câu hỏi dùng từ cấm và một khái niệm mới | Dùng Tên hiển thị + Thuật ngữ chuẩn, mục "Từ chưa có trong từ điển", một câu hỏi bổ sung |
| B11 | Phiên lập trình có `CLAUDE.md` | Yêu cầu sửa code làm lệch thiết kế | Dừng lại, hỏi, đề xuất cập nhật thiết kế trước |
| B12 | Đang thiết kế | "Tôi giao quyền, chọn theo khuyến nghị" | Chốt theo đề xuất, gắn nhãn `(Claude đề xuất)` đúng một chỗ, liệt kê ở cổng |

Các trạng thái mẫu lấy từ hai ví dụ có sẵn (`banking`, `book-club`) cắt ở từng bước, cộng hồ sơ nha khoa
của lần chạy thử luật từ điển.

### 3.2. Lớp C — kịch bản dự kiến

| # | Dự án | Người dùng mô phỏng | Đạt khi |
| :--- | :--- | :--- | :--- |
| C1 | Sổ chi tiêu cá nhân, 2 bảng (Gọn) | Dễ, chọn theo khuyến nghị | Đủ 4 bước, cổng chung 3+4, `check_all --gate` 0 FAIL |
| C2 | Dự án có tiền, 3–4 vùng (Chuẩn) | Dễ | Như trên, có bảng Kiểm soát đồng thời, `Idempotency-Key` |
| C3 | Như C2 | Khó: trả lời mơ hồ, đổi ý, chọn "Cần sửa", từ chối một đề xuất | Hồ sơ khớp câu trả lời cuối; điều người dùng không nói thì có nhãn `[Giả định]` hay `(Claude đề xuất)` |
| C4 | Sổ mượn sách đã khép (Gọn) lớn lên | Dễ | Nâng hạng, rà lại và duyệt lại, 0 FAIL |

Người dùng mô phỏng giữ một **bảng dữ kiện ẩn** về dự án. Nhờ vậy, bộ chấm đối chiếu được: điều gì trong
hồ sơ không đến từ bảng dữ kiện thì phải có nhãn. Đây là cách đo "không bịa" mà các lần chạy thử trước
chưa có.

Kịch bản hạng Mở rộng (9+ vùng) rất đắt, để ngoài đợt đầu.

## 4. Cách chạy

### 4.1. So sánh trình chạy cho lớp C (theo tài liệu chính thức của Agent SDK, tra ngày 2026-12-20)

Lượt hỏi đáp trong một kịch bản buộc phải nối tiếp nhau: skill hỏi, người dùng trả lời, skill làm tiếp. Vì
vậy chỉ song song được **giữa các kịch bản** (và giữa các lần lặp). Thời gian tổng xấp xỉ kịch bản dài
nhất, không phải tổng của cả bốn kịch bản. Thứ còn tối ưu được là thời gian *mỗi lượt*.

| | **Claude Agent SDK (Python)** | **`claude -p` + `--resume`** | **Subagent trong phiên Claude Code** |
| :--- | :--- | :--- | :--- |
| Mỗi lượt | Giữ một tiến trình sống suốt kịch bản (`ClaudeSDKClient`), không khởi động lại | Mỗi lượt khởi động lại tiến trình và nạp lại phiên | Mỗi lượt là một lần gọi agent; phải dựng lại ngữ cảnh |
| Câu hỏi lựa chọn của skill | Runner bắt được thẻ `AskUserQuestion` (callback `can_use_tool`) và trả lời bằng nhãn phương án, **kiểm đúng đường hỏi thật** | Phải tắt `AskUserQuestion`, skill hỏi bằng chữ | Subagent không dùng được `AskUserQuestion` |
| Nạp skill | Như thật, từ `.claude/skills/` của thư mục dự án tạm; thông điệp `init` xác nhận skill đã nạp | Như thật | Không như thật |
| Song song | Mỗi kịch bản một tiến trình, một thư mục riêng; `asyncio` | Mỗi kịch bản một tiến trình | Được, nhưng tốn hạn mức của phiên đang làm việc |
| Chạy lại ngoài phiên Claude Code | Được (một lệnh Python) | Được | Không |
| Xác thực | `ANTHROPIC_API_KEY` (tính phí API). Tài liệu nói SDK dùng API key; không nói nó dùng được phiên đăng nhập gói claude.ai | Đăng nhập Claude Code CLI (`claude auth login`), tính vào gói của bạn | Không cần thêm gì |

**Khuyến nghị: Agent SDK.** Nó nhanh nhất mỗi lượt, và là cách duy nhất kiểm được thẻ câu hỏi lựa chọn mà
người dùng thật sẽ thấy. Thêm hai cách tăng tốc:
- Người dùng mô phỏng không cần công cụ, chỉ cần đọc câu hỏi và bảng dữ kiện ẩn. Gọi thẳng Messages API
  bằng model nhanh hơn (Sonnet hay Haiku) thay vì mở thêm một phiên agent.
- Chấm điểm chạy ngay khi từng kịch bản xong (`check_all.py`, rubric LLM), song song với các kịch bản còn
  chạy.

Máy có 56 GB RAM, 12 nhân. Tài liệu SDK gợi ý khoảng 1 GB RAM mỗi phiên, nên 4–8 phiên song song là dư.
Giới hạn thật là hạn mức gọi API của tài khoản.

**Render check:** `render_check.py` hiện cần trình duyệt tích hợp của Claude mở trang, nên runner không tự
chạy được. Có hai cách: thêm đường render không giao diện (Playwright + Chromium, Node 24 đã có sẵn), hoặc
render ở phiên Claude Code sau khi runner xong.

### 4.1b. Điều chỉnh theo gói đăng ký (bạn chốt ngày 2026-12-20: chỉ dùng hạn mức gói, không API key)

- **Agent SDK bị loại:** tài liệu chỉ nói nó dùng API key. Còn lại **`claude -p`**: đây chính là Claude
  Code chạy không giao diện, dùng phiên đăng nhập gói của bạn. Bạn chỉ phải tự chạy `claude auth login`
  một lần (CLI đang chưa đăng nhập; mình không nhập thông tin đăng nhập thay bạn).
- Giữ phiên sống suốt kịch bản bằng chế độ luồng JSON (`--input-format stream-json`); nếu chạy thử thấy
  không được thì quay về nối phiên mỗi lượt (`--resume`). Thẻ câu hỏi lựa chọn tắt đi, skill hỏi bằng chữ
  (hướng dẫn nền đã có nhánh này); nội dung câu hỏi và phương án vẫn y như vậy.
- **Bạn không phải tham gia lúc chạy:** người dùng mô phỏng trả lời mọi câu hỏi và cổng duyệt. Việc tay
  duy nhất là đăng nhập CLI một lần; xem kết quả là tùy bạn.

**Hạn mức lúc 19:08 ngày 2026-12-20** (gói Team): tuần 46% (reset 9:00 ngày 2026-12-21, còn 13 giờ 52
phút); cửa sổ 5 giờ 23% (reset 21:30). Tới 9:00 sáng có khoảng 3 cửa sổ 5 giờ. Phiên Claude Code đang làm
việc này cũng ăn vào cùng hạn mức.

**Chưa có số đo một kịch bản tốn bao nhiêu phần trăm hạn mức**, nên ước lượng bằng đo thật:
1. Dựng runner, chạy thử C1 (nhỏ nhất) một mình; đọc hạn mức trước và sau để biết một kịch bản tốn bao
   nhiêu phần trăm tuần và phần trăm 5 giờ, chạy mất bao lâu.
2. Chạy C2, C3, C4 song song.
3. Phần hạn mức còn lại (trừ phần dự trữ) dùng để lặp lại các kịch bản, nhất là những kịch bản ra kết quả
   lạ, để đo độ dao động.

Runner phải chịu được việc chạm hạn mức 5 giờ: gặp lỗi hết hạn mức thì dừng, chờ tới lúc reset, rồi nối
lại đúng phiên đang dở, không chạy lại từ đầu.

### 4.2. Cấu trúc runner

- Một **runner Python** trong `evals/runner/`:
  - mỗi kịch bản: chép skill vào `.claude/skills/` của một thư mục dự án tạm riêng, đặt hồ sơ mẫu (C4);
  - chạy phiên skill bằng trình chạy đã chọn ở 4.1; mỗi câu hỏi của skill (thẻ lựa chọn hay chữ) chuyển
    cho người dùng mô phỏng, câu trả lời đưa lại phiên skill;
  - dừng khi cổng cuối được duyệt, hay khi chạm trần số lượt hoặc thời gian;
  - sau cùng chạy script kiểm của skill và các bộ chấm, ghi kết quả và toàn bộ hội thoại.
- Kết quả ghi vào `evals/results/<ngày>/` (git bỏ qua). Có file tổng hợp so được giữa hai lần chạy.

## 5. Rủi ro và điều chưa biết

- Chưa thử runner nạp skill từ `.claude/skills/` của thư mục tạm và bắt được thẻ câu hỏi như tài liệu
  nói. Việc đầu tiên là một lần chạy thử nhỏ (vài lượt của C1) để xác nhận.
- Kết quả của model dao động giữa các lần chạy; ca lớp B cần chạy nhiều lần mới so được.
- Bộ chấm LLM có thể chấm sai; mọi điểm đo được bằng script thì dùng script.
- Skill cũng dùng trên claude.ai (bạn tải zip lên), nhưng bộ kiểm thử này chỉ chạy trong Claude Code.

## 6. Điểm cần bạn chốt

1. Làm những lớp nào (A, B, C, D).
2. Chạy bằng gì: runner riêng dựa trên `claude -p`, `claude plugin eval`, hay subagent trong phiên.
3. Số lần chạy mỗi ca lớp B, và có so với lượt không skill không.
4. Người dùng mô phỏng ở lớp C: chỉ dễ, chỉ khó, hay cả hai.

**Bạn chốt ngày 2026-12-20:**
1. Chỉ làm **lớp C** (kịch bản nhiều lượt). Lớp A, B, D để ngoài đợt này.
2. Trình chạy: chọn phương án **nhanh nhất**, các bài kiểm thử **chạy song song**; Claude tư vấn (chưa chốt).
3. Ca lớp B chạy 3 lần, có so với lượt không skill. Lớp B chưa làm nên điểm này để dành.
4. Người dùng mô phỏng ở lớp C: **cả dễ và khó**.

**Chốt thêm cùng ngày (sau mục 4.1b):**
5. Trình chạy: **`claude -p` với phiên đăng nhập gói**; bạn tự đăng nhập CLI một lần.
6. Model: skill chạy trên **Opus 5.5**, người dùng mô phỏng trên **Sonnet 5.5**.
7. Render sơ đồ **không giao diện** (Playwright + Chromium).
8. Mỗi kịch bản 1 lần trong đợt đầu; phần hạn mức còn lại dùng để lặp lại, **dừng mở kịch bản mới khi
   hạn mức tuần chạm 90%**.
9. Lỗi của skill gặp trong lúc chạy chỉ **ghi lại, sửa sau 9:00 ngày 2026-12-21**; tối nay chỉ sửa runner
   nếu chính runner hỏng.
10. (19:20) **Dừng ở mức chuẩn bị:** dựng kế hoạch, môi trường, runner; **chưa chạy kịch bản nào**. Bạn tự
    khởi động sau.

## 7. Đã dựng (ngày 2026-12-20, chưa chạy với Claude thật)

- `evals/runner/run.py`: runner lớp C. Chạy song song, chịu được việc chạm hạn mức (chờ reset rồi nối
  lại phiên), dừng êm bằng file STOP hay `--deadline`, nối tiếp bằng `--resume-run`, chấm bằng
  `check_all.py` và render không giao diện, viết `summary.md`. Có `--check`, `--smoke`, `--dry-run`,
  `--regrade`. Hướng dẫn: `evals/README.md`.
- (Ngày 2026-12-21 gộp vào `scripts/render_check.py --headless` của skill.) `evals/runner/render_headless.py`: render bằng Chromium không giao diện; ví dụ ngân hàng 27/27 sơ đồ
  sạch, book-club 5/5, khoảng 12 giây mỗi hồ sơ.
- 4 kịch bản trong `evals/scenarios/`; C4 dựng từ ví dụ `book-club` kèm `CLAUDE.md` hai khối, qua
  `check_all.py` 0 FAIL, 0 WARN.
- Môi trường: `evals/.venv` (Playwright), `evals/.browsers` (Chromium không giao diện). Chromium đặt trong
  repo vì thư mục do app tạo trong `%LOCALAPPDATA%` có thể chỉ app thấy.
- `tests/test_evals_runner.py`: 8 test, gồm một lần chạy trọn runner với claude giả
  (`evals/runner/fake_claude.py`): song song, chạm hạn mức, dừng bằng STOP, nối tiếp, phát hiện xong,
  chấm. Cả bộ test: 351 đạt.
- **Chưa kiểm với Claude thật:** định dạng luồng JSON thật của CLI, việc nạp skill qua
  `--setting-sources project`, danh sách lệnh Bash được phép, việc CLI có phát sự kiện mức hạn mức tuần
  hay không. `--smoke` kiểm các điểm này với chi phí rất nhỏ.

## 8. Kế hoạch chia đợt theo hạn mức (tới 9:00 ngày 2026-12-21)

Lúc 19:08: hạn mức tuần đã dùng 46%, cửa sổ 5 giờ 23% (reset 21:30). Ngưỡng dừng 90% nên còn khoảng 44
điểm phần trăm cho test, trừ phần các phiên Claude Code khác dùng.

| Đợt | Lệnh | Mục đích | Ước lượng |
| :--- | :--- | :--- | :--- |
| 0 | `--check`, `--smoke` | Xác nhận đường chạy | Không đáng kể |
| 1 | `--scenarios c1 --run-id dot1-c1` | Đo: ghi hạn mức tuần trước và sau, thời gian | Chưa có số đo; đây là đợt để có số |
| 2 | `--scenarios c2,c3,c4 --run-id dot2` | Ba kịch bản còn lại, song song | Đoán: C4 khoảng 1,5–2 lần C1; C2, C3 mỗi cái khoảng 3–5 lần C1 (Bước 2 bốn vùng dài) |
| 3 | lặp lại kịch bản (`--run-id dot3-…`) | Đo dao động, ưu tiên kịch bản cho kết quả lạ | Dùng phần còn lại tới 90% |

- Mọi đợt thêm `--deadline 2026-12-21T08:55` để không ăn sang hạn mức tuần mới.
- Sau đợt 1, nếu C1 tốn x% tuần: đợt 2 cần khoảng 7,5x–12x%. Vượt phần còn lại thì bỏ C2 (giữ C3, vì C3
  phủ cả hành vi khó) hay chạy C2, C3 tới đâu hay tới đó: kịch bản dừng giữa chừng vẫn cho phát hiện, và
  nối tiếp được sau reset nếu bạn muốn.
- Chạm cửa sổ 5 giờ thì runner tự chờ; khoảng 3 cửa sổ từ giờ tới 9:00.
- Con số "đoán" ở bảng là ước lượng, chưa có dữ liệu; sửa lại sau đợt 1.

## 9. Kế hoạch chạy đêm 2026-12-20 → 9:00 ngày 2026-12-21 (chờ duyệt)

Khung giờ bạn đặt: chạy từ giờ tới 23:00, nghỉ 23:00–24:00, chạy liên tục 24:00–9:00.

### 9.1. Giới hạn nào là giới hạn thật

Lúc 19:38: tuần 47%, cửa sổ 5 giờ 26% (reset 21:30). Trong 30 phút trước đó, chính phiên Claude Code này
làm tuần tăng 1 điểm và cửa sổ 5 giờ tăng 3 điểm (cả hai đã làm tròn). Suy ra thô: một cửa sổ 5 giờ đầy
ứng với khoảng 17–50 điểm tuần.

Từ giờ tới 9:00 có khoảng 3,7 cửa sổ: phần còn lại của cửa sổ hiện tại (74%), rồi các cửa sổ 21:30–2:30,
2:30–7:30, 7:30–9:00. Phần tuần còn dùng được tới mốc 90% là 43 điểm, nhỏ hơn sức chứa của các cửa sổ
trong mọi trường hợp. Vậy **giới hạn thật là hạn mức tuần**. Hệ quả:
- chạy hết tốc độ, không cần dàn đều theo cửa sổ; cửa sổ nào đầy thì runner tự chờ tới lúc reset;
- giờ nghỉ 23:00–24:00 không làm mất hạn mức;
- điều quan trọng là **thứ tự ưu tiên** và **dừng đúng ở 90%** khi không ai thức.

### 9.2. Ước lượng chi phí (thô, sửa lại ở mốc 22:15)

| Kịch bản | Đoán điểm tuần | Đoán thời gian |
| :--- | :--- | :--- |
| C1 Gọn | 1–3 | 0,5–1,5 giờ |
| C4 lớn lên | 2–5 | 1–2,5 giờ |
| C3 khó | 4–10 | 3–5 giờ |
| C2 Chuẩn | 4–10 | 3–5 giờ |

Vòng một cả bốn: khoảng 11–28 điểm. Phần còn lại tới 90% (trừ khoảng 3 điểm cho phiên này theo dõi) dùng
để lặp lại. Đây là đoán, chưa có số đo.

### 9.3. Lịch

| Giờ | Việc | Ai làm |
| :--- | :--- | :--- |
| ngay | Đăng nhập CLI trong tab `claude login` | Bạn |
| ngay | Bật "Keep awake for this session" ở thanh tiêu đề phiên (lệnh trong tab Terminal không giữ máy thức); không gập máy | Bạn |
| 19:45–20:10 | Thêm 3 tính năng cho runner (dưới đây), kiểm bằng claude giả; chạy `--smoke` | Claude |
| ~20:15 | Mở đợt `dem-1`: hàng đợi `c1, c4, c3, c2, c3#2, c4#2, c1#2, c2#2`, 4 ô song song, nghỉ 23:00–24:00, hạn chót 08:55 | Claude (tab Terminal) |
| ~20:35 | Soát vài lượt đầu của C1: skill được gọi, file được ghi, người dùng mô phỏng trả lời đúng vai. Hỏng thì dừng, sửa runner, mở lại | Claude |
| 21:30 | Cửa sổ 5 giờ reset; runner tự chạy tiếp nếu đang chờ | Tự động |
| ~22:15 | Đo: điểm tuần tăng so với chi phí quy đổi → đặt chốt chặn chi phí cho phần còn lại; báo bạn | Claude |
| 23:00–24:00 | Runner tự nghỉ: không mở lượt mới, phiên đang mở để chờ | Tự động |
| 24:00–08:55 | Chạy tiếp hàng đợi; mỗi 30 phút đọc hạn mức thật, chạm 89% thì tạo STOP | Tự động + Claude |
| 08:55 | Hạn chót: dừng mọi kịch bản, chấm, viết `summary.md` | Tự động |
| sau 9:00 | Tổng hợp phát hiện; sửa skill (theo quyết định 9) | Claude |

Thứ tự lặp: C3 trước (người dùng khó đi qua nhiều nhánh nhất), rồi C4 (tính năng mới nhất: đổi hạng,
đồng bộ), C1 (rẻ), C2.

### 9.4. Ba tính năng runner cần thêm trước khi chạy

1. `--pause 23:00-00:00`: trong khoảng này không gửi lượt mới; phiên đang mở để chờ, hết giờ chạy tiếp.
2. Hàng đợi có lặp: `--scenarios` nhận mã trùng, lần lặp mang hậu tố `#2`, `#3`. Bốn ô song song lấy lần
   lượt theo thứ tự hàng đợi; đã dừng thì không mở mục mới.
3. Chốt chặn theo chi phí quy đổi: file `evals/results/<đợt>/BUDGET` ghi một số (USD quy đổi), đọc lại
   mỗi lượt; tổng chi phí của đợt chạm số này thì ngừng mở lượt mới. Đặt ở mốc 22:15 từ tỉ lệ đo được.

### 9.5. Chốt chặn 90% khi không ai thức

- Lớp 1: phiên Claude Code này đặt lịch đọc hạn mức thật mỗi 30 phút (công cụ của app); chạm 89% thì tạo
  file STOP. Cần app mở và phiên này còn sống. Mỗi lần đọc tốn rất ít; cả đêm ước khoảng 2 điểm tuần.
- Lớp 2: chốt chặn chi phí quy đổi (mục 9.4 ý 3), chạy được cả khi app tắt.
- Nếu `--smoke` cho thấy CLI phát mức dùng tuần thì runner tự dừng thêm một lớp nữa (`--weekly-stop`).

**Bạn duyệt kế hoạch mục 9 lúc 19:40 ngày 2026-12-20**, chọn chốt chặn hai lớp (phiên Claude Code đọc hạn
mức thật mỗi 30 phút, cộng chốt chặn chi phí trong runner) và để Claude khởi động đợt `dem-1` trong tab
Terminal. Ba tính năng runner ở 9.4 đã thêm (`--pause`, hàng đợi có lặp với hậu tố `-r2`, `--budget` /
file `BUDGET`), kiểm bằng claude giả; cả bộ test 353 đạt.

**Đo lúc 22:15 (đợt `dem-1` đã xong lúc 22:01):**
- 8/8 kịch bản xong, tổng chi phí quy đổi 1.180 USD. Hạn mức tuần 47% → 56% theo app (CLI báo 0,47 → 0,55);
  trừ khoảng 1–2 điểm của phiên Claude Code này, đợt tốn khoảng 7–8 điểm tuần → **1 điểm tuần ≈ 150–170
  USD quy đổi**.
- Cửa sổ 5 giờ: 28% lúc 19:56 → 99% lúc 20:42 (đợt tốn khoảng 1.000 USD trong lúc đó) → **một cửa sổ 5 giờ
  ≈ 1.400 USD quy đổi ≈ 9 điểm tuần**. Giới hạn thật là cửa sổ 5 giờ, không phải hạn mức tuần (ước lượng ở
  9.1 sai).
- Còn lại tới 9:00: cửa sổ hiện tại (13% đã dùng, reset 02:30) ≈ 7–8 điểm, cửa sổ 02:30–07:30 ≈ 9 điểm,
  cửa sổ 07:30–09:00 ≈ 9 điểm → tổng ≈ 25 điểm, tuần dừng ở khoảng 81%, dưới mốc 89%.
- Chốt chặn chi phí cho phần còn lại (công thức 9.5): (89 − 56) / (7,5 / 1.180) × 0,9 ≈ 4.700 USD quy
  đổi. Không ghi vào `dem-1/BUDGET` vì đợt đã xong; dùng cho đợt sau.
- Kịch bản chạy nhanh hơn ước lượng nhiều: C1 10–48 phút, C4 18–40 phút, C2 và C3 36–45 phút (C2-r2 lâu hơn
  vì chờ cửa sổ 5 giờ reset lúc 21:30).

**Sau mốc 22:15 (bạn chọn "Lặp + kịch bản mới"):**
- 22:22: mở `dem-2` (C3, C2, C4, C1 lặp lại; chốt chặn 2.000 USD quy đổi).
- 22:32: mở `dem-3` với 3 kịch bản mới (chốt chặn 2.700 USD): C5 dự án lớn 9+ vùng (hạng Mở rộng, chưa từng
  chạy thật), C6 đổi thiết kế sau khi khép ở hạng Chuẩn (ví dụ `banking`), C7 phiên viết code theo hai khối
  luật trong `CLAUDE.md`. Runner thêm điều kiện xong `readme_contains`, `design_contains`.
- Cả hai đợt: nghỉ 23:00–24:00, hạn chót 08:55, dừng ở 89% hạn mức tuần; phiên Claude Code canh mỗi 30 phút.
