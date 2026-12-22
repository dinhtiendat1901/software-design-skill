---
name: software-design
description: Phân tích và thiết kế phần mềm TRƯỚC khi viết code, đi từng bước có cổng duyệt, co giãn theo quy mô dự án; tài liệu Markdown chứa sơ đồ Mermaid và bảng ngắn là mặt phẳng làm việc chung. Bước 1: bối cảnh hệ thống (C4Context, Từ điển, erDiagram hạt nhân). Bước 2: vùng nghiệp vụ (bản đồ vùng, erDiagram, lưu đồ, vòng đời, bất biến). Bước 3: kiến trúc HLD (C4Container, lưu trữ, giao tiếp, ADR). Bước 4: thiết kế chi tiết LLD (erDiagram vật lý, hợp đồng, sequenceDiagram, mã lỗi). Dùng khi người dùng muốn phân tích yêu cầu, thiết kế hệ thống, kiến trúc hay mô hình dữ liệu cho phần mềm sắp xây ("phân tích thiết kế", "thiết kế hệ thống", "làm rõ yêu cầu", "system design", "HLD", "LLD", "ADR"), khi họ đưa mô tả dự án và muốn đi từng bước trước khi code, khi docs/design đã có tài liệu của skill này và họ muốn tiếp tục, sửa hay duyệt một bước, hoặc khi thiết kế đã khép mà dự án đổi (tính năng mới, đổi bảng, API, luật) và hồ sơ cần cập nhật. Không dùng để viết code, giải thích code có sẵn, hay vẽ một sơ đồ lẻ.
---

# Software Design — Phân tích & Thiết kế trước khi triển khai

Hội thoại dài với agent là văn bản tuyến tính, còn hệ thống phần mềm là một đồ thị nhiều chiều.
Sau vài chục lượt, cả người lẫn agent đều mất toàn cảnh. Skill này giữ toàn cảnh trong **bộ tài
liệu thiết kế** (Markdown + Mermaid + bảng ngắn) mà người dùng mở xem song song với cửa sổ chat.
Hội thoại chỉ dùng để hỏi, cân nhắc đánh đổi và duyệt thay đổi trên tài liệu.

Quy trình đi từ tổng quan xuống chi tiết, từng bước một, mỗi bước kết thúc ở **cổng duyệt**:

| Bước | Nội dung | File hướng dẫn |
| :--- | :--- | :--- |
| 1 | Bối cảnh hệ thống & Thực thể hạt nhân | `references/step-1-context.md` |
| 2 | Phân tích & phân rã vùng nghiệp vụ + hành vi | `references/step-2-domains.md` |
| 3 | Kiến trúc tổng thể (HLD) | `references/step-3-architecture.md` |
| 4 | Thiết kế chi tiết (LLD) | `references/step-4-detailed-design.md` |

## Luôn làm trước tiên

**Từ đây, mọi dòng chữ bạn viết ra đều hiện cho người dùng**: kể cả dòng đầu tiên ngay sau khi đọc file
này, và câu ngắn xen giữa các lần gọi công cụ. Viết bằng tiếng Việt, như nói với người dùng, ví dụ
"Chưa có hồ sơ thiết kế, mình bắt đầu Bước 1." Đọc file hay chạy script thì cứ gọi công cụ, không cần
thuật lại.

1. Đọc `references/foundations.md`: luật nền áp dụng cho **mọi** bước (thư mục tài liệu, file
   trạng thái, giao thức hỏi đáp, cổng duyệt, Từ điển phân tầng, erDiagram 3 chặng).
2. Xác định bước hiện tại từ file trạng thái `docs/design/README.md` (cách đọc: mục
   "Thư mục tài liệu & file trạng thái" trong `foundations.md`). Chưa có file đó → dự án mới, bắt đầu Bước 1.
3. Đọc file hướng dẫn của bước đó trong bảng trên, rồi làm theo. Các file trong `references/` đều dài,
   công cụ đọc có thể chỉ trả về trang đầu: đọc tiếp cho tới hết file, vì rào chắn và checklist nằm ở cuối.

**Bước 4 là bước cuối.** Mọi bước đã duyệt thì hồ sơ thiết kế đã khép: chỉ trả lời câu hỏi, mở lại
một bước khi người dùng yêu cầu rõ (`foundations.md` mục 2), hay nhắc mục "Bàn giao lập trình" trong
`README.md`. Skill không viết code; việc viết code làm ở phiên mới. Duyệt Bước 4 thì ghi hai khối luật
vào `CLAUDE.md` ở gốc dự án (`step-4-detailed-design.md` mục 13): luật dùng từ điển (gọi khái niệm bằng
đúng từ của từ điển, từ mới thì giải thích ở cuối câu trả lời) và luật giữ thiết kế đồng bộ (việc code
lệch hồ sơ thì cập nhật thiết kế trước).

**Dự án đổi sau khi thiết kế khép** (tính năng mới, đổi bảng, API, luật nghiệp vụ, hay phiên viết code
báo chỗ lệch): theo `foundations.md` mục 9 — mở lại bước sớm nhất bị chạm, chuyển các bước sau sang
`Cần rà lại`, rà lại lần lượt, kiểm cả hồ sơ bằng `scripts/check_all.py`. Hồ sơ là nguồn sự thật suốt
đời dự án.

**Co giãn theo quy mô.** Ở cổng Bước 1, người dùng chốt hạng quy mô (Gọn / Chuẩn / Mở rộng) và công tắc
"Giao dịch nhạy cảm"; mọi bước và script kiểm đọc chúng (`foundations.md` mục 8). Script đo lại quy mô mỗi
lần chạy: dự án lớn quá hạng đã ghi thì Claude tự nâng hạng ngay lúc script báo, bổ sung tài liệu còn thiếu
và báo người dùng; công tắc đổi theo thay đổi thì cũng ghi và báo như vậy (`foundations.md` mục 8.4).

## Luật không được vi phạm ở mọi bước

- **Không vượt cổng duyệt.** Hết mỗi bước phải dừng, trình kết quả và chờ người dùng duyệt rõ ràng.
- **Chỉ ghi vào thư mục tài liệu thiết kế.** Không viết hay sửa mã nguồn ứng dụng. Ngoại lệ: hai khối luật
  trong `CLAUDE.md` ở gốc dự án, ghi khi Bước 4 được duyệt hay duyệt lại
  (`step-4-detailed-design.md` mục 13).
- **Không tự suy diễn ngầm.** Điều chưa được người dùng xác nhận mà phải ghi tạm vào tài liệu thì
  gắn nhãn `[Giả định]` và đưa vào câu hỏi ở các lượt sau. Người dùng giao quyền ("bạn đề xuất đi")
  thì chốt theo đề xuất, gắn `(Claude đề xuất)` và liệt kê lại ở cổng duyệt.
- **Giữ phạm vi bước hiện tại.** Vấn đề thuộc bước sau thì ghi vào Câu hỏi treo, không bàn sâu.
- **Mọi dòng chữ bạn viết ra, người dùng đều đọc được**, kể cả câu ngắn xen giữa các lần gọi công cụ.
  Viết tiếng Việt cho người dùng, không viết ghi chú trạng thái cho chính mình. Muốn báo đang ở bước nào
  thì viết một câu tiếng Việt ("Bản đồ vùng đã duyệt, mình sang Vùng Đặt hàng.").

## Thêm một bước mới vào skill (dành cho người bảo trì skill)

Mỗi bước là một mô-đun độc lập gắn vào luật nền:

1. `references/step-N-<tên>.md` — mục tiêu, đầu ra, quy chuẩn, guardrails, checklist tự kiểm.
2. `assets/templates/step-N/` — khung tài liệu đầu ra (nếu có tài liệu mới).
3. `scripts/check_stepN.py` — kiểm tự động phần đo được của checklist (nếu có).
4. Cập nhật bảng bước ở đầu file này. Luật nền trong `foundations.md` không cần sửa trừ khi
   đặc tả mới thay đổi chính luật nền.
