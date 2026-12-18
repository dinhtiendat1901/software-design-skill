# (nháp, đang làm) Lựa chọn tự quyết khi triển khai Bước 2

Ghi dần trong lúc làm; bản cuối viết lại khi xong.

1. Mã vùng ASCII UPPER_SNAKE, dùng cho tên file, id sơ đồ, mã luật INV-<MÃ>-NN (đặc tả ví dụ INV-LED-01 viết tắt).
2. Bảng Hồ sơ Vùng thêm cột "Mã vùng".
3. Từ điển Tầng 2 thêm cột "Tên hiển thị" (đặc tả 4 cột).
4. 1A không bọc khung hệ thống ngoài cùng; chỉ ghi thực thể Nhóm 1.
5. Chiều mũi tên 1B = vùng chủ động (như Rel C4); phản hồi không vẽ ngược.
6. Ghi nhận vòng phụ thuộc: dòng "Vòng phụ thuộc đã xác nhận: A ↔ B (↔ C) — lý do".
7. Công thức/chính sách dùng UPPER_SNAKE (AVAILABLE_BALANCE, HOLD_TTL) thay PascalCase của ví dụ đặc tả.
8. Kiểu logic thêm date, text.
9. Thuộc tính đầu = định danh kiểu id + "Nhóm 1:/Nhóm 2:"; _REF trùng tên định danh của vùng chủ.
10. Thực thể Tầng 1 giữ nguyên nghĩa không cần dòng Tầng 2.
11. Dòng ghi nhận "không vẽ": Không có quy trình qua bộ lọc / Không vẽ vòng đời: `X` / Không lập Bảng Bất biến (vùng Generic).
12. Gắn sơ đồ bằng tiêu đề: "### Quy trình: …", "### Vòng đời `X`", "### `DT-<MÃ>-NN` — …".
13. Lưu đồ tối đa 4 làn; làn vùng khác không hình thoi, ≤2 hộp (WARN).
14. Tiến độ Bước 2 trong README (dòng Bản đồ vùng + bảng 6 cột, trạng thái "Chờ xác nhận khóa").
15. Tạo mọi file vùng khi dựng nháp Mục 1.
16. Điểm duyệt Mục 1 theo đúng thủ tục cổng duyệt, cờ --map-gate, nhật ký "2 (Mục 1)", bỏ nhãn Claude đề xuất khi duyệt.
17. Cùng vai trò: vùng được nhiều vùng gọi tới làm trước.
18. Gợi ý phiên mới sau duyệt Mục 1 và sau khóa vùng khi phiên dài (~30 lượt).
19. Tác nhân/hệ thống ngoài mới ở Bước 2: hỏi mở lại Bước 1, không tự sửa 01-context.md.
20. Cầu dao 3 vòng: câu hỏi lựa chọn Tách vùng (khuyến nghị) / Khóa phạm vi; mục dời ghi chặng "Sau phiên bản đầu".
21. Script kiểm chặt dần theo tiến độ vùng.
22. Script render dò chồng cho flowchart/state/ER; luật nền: nhãn mũi tên 2–8 từ.
23. Sửa mẫu Gemini: nút bỏ lửng; nhãn state dài gây chồng thật; ví dụ dùng PROFILE thay KYC (Bước 1 để định danh ngoài phạm vi).
24. Ví dụ: kết luận đối soát đi RECON → PAYMENT → LEDGER (LEDGER không nghe trực tiếp liên ngân hàng).
25. Luật nền: Tầng 2 gồm công thức, chính sách của vùng; Tầng 3 cho Bước 3–4; ví dụ Nhóm 3 đổi sang DEAD_LETTER_MESSAGE.
26. Lưu đồ ngoài 7–15 nút: WARN.
27. Ghi chú trỏ tới: cuối ô Định nghĩa, dạng "→ Bước N: …".

## Sau chạy thử 1
28. Vòng phụ thuộc: mỗi vòng đơn một dòng xác nhận, tập vùng phải khớp đúng (bỏ cách gộp thành phần liên thông).
29. Mỗi tác nhân/hệ thống ngoài Bước 1 phải có vùng nhận (WARN; FAIL ở --gate).
30. Làn vùng khác trên lưu đồ ⇒ 1B phải có kênh giữa hai vùng.
31. "Còn chỗ cần sửa" khi khóa vùng: ghi Delta Queue, Vòng +1, về Nhịp chứa phần sửa.
32. Gợn sóng: Vòng +1, tính vào cầu dao 3 vòng; vùng bị mở lại lần 2 → hỏi có gộp vùng không.
33. Phép "Nâng cấp": khái niệm Tầng 1 thành thực thể, giữ nguyên tên, Nguồn gốc "Nâng từ khái niệm".
34. Câu hỏi treo thuộc hai bước: đóng phần Bước 2, phần còn lại thành dòng mới.
35. Tác nhân/hệ thống ngoài đã có nhận việc mới: Câu hỏi treo "Bước 1 — cập nhật sơ đồ bối cảnh", hỏi mở lại Bước 1 ở cổng cuối.
36. Mẹo bố cục: mũi tên ngược chiều đặt xa nhau; ER chữ X thì đảo chiều một quan hệ.
37. Tiêu đề file vùng bỏ số thứ tự, ghi "(Mục n)" theo đặc tả; thêm mẫu domain-stub.md.
38. Script: mức chặt theo Nhịp; --map-gate in [ — ]; ghi rõ "Claude tự xét" không tính vào PASS.
39. Danh mục được vùng khác tham chiếu không bị báo "không có quan hệ".
40. Kiểm thuật ngữ trong phát biểu bất biến (WARN).
41. Tín hiệu Nhóm 2 thứ năm: vùng tự ghi sự kiện của vùng khác.
42. Ràng buộc với dữ liệu vùng khác: "Tại lúc ghi:" + quy trình bù.
43. Chuyển trạng thái theo thời gian: nhãn "Hết/Quá <CHÍNH_SÁCH>", giá trị là Domain Policy, cơ chế sang Bước 4.
44. Lưu đồ tối đa 5 làn (thay 4).
45. Người dùng chọn trái nguyên tắc: ghi "Đánh đổi đã chọn: …".
46. Báo cáo chỉ đọc là Derived Formula ở vùng giữ dữ liệu, không lập vùng báo cáo.
47. Tách phiên sau mỗi vùng Core và mỗi 2 vùng; dòng "Đang chờ người dùng".
48. Câu xác nhận gộp tối đa 4 mục, đánh số.
49. [Giả định] cho giá trị enum đặt trong chú thích, ngay trước giá trị.
50. Render: đợi tab hiện, cờ hidden, --only cho Bước 2 (lỗi tải lại không tái hiện được).
51. Thực thể kết hợp mang dữ liệu nghiệp vụ là Nhóm 1; thêm Nhóm 1 mới sau duyệt Mục 1 không cần duyệt lại.
52. Ví dụ ngân hàng: thêm Cổng Thông báo vào trách nhiệm LEDGER, PAYMENT.

## Sau chạy thử 2
53. Render: thêm trường clean (ok chỉ nói cú pháp), mô tả các trường trong hướng dẫn.
54. `direction LR` cho stateDiagram có hai mũi tên ngược chiều, và cho khung 1A từ 5 thực thể.
55. Mẹo sửa mũi tên xuyên hộp trên lưu đồ.
56. Khi khóa vùng rà trạng thái chờ và việc mới của tác nhân; script liệt kê trạng thái chờ (INFO).
57. Giá trị đã có ở Tầng 1 không chép xuống Tầng 2; quy tắc toàn cục mới → Tầng 2 + Câu hỏi treo cập nhật Tầng 1.
58. Phép "Đổi quan hệ/chủ, giữ tên" với ghi chú trỏ tới; script không còn WARN ghi chú trên thực thể giữ tên.
59. Quy tắc mới của người dùng làm đổi vùng đã khóa = gợn sóng; cầu dao = cần mở vòng 4; cột "Gợn sóng" trong bảng tiến độ.
60. Gộp câu khóa vùng vào câu xác nhận cuối Nhịp 3; gợi ý tách phiên chỉ là một dòng, không sau khóa lại do gợn sóng.
61. Phá hòa thứ tự vùng: mũi tên vào trên 1B → số tham chiếu _REF → số thực thể Nhóm 1.
62. Thực thể phải có quan hệ; danh mục áp theo giá trị ghi "Không có quan hệ: `X` — lý do".
63. Biến trong hình thoi chỉ là dữ liệu của vùng mình hoặc kết quả hộp ủy thác.
64. Tiếp tục ở phiên mới: tin nhắn đầu 1–2 câu nói đang ở đâu.
65. Câu hỏi kỹ thuật trùng dòng Câu hỏi treo cũ: sửa dòng cũ.
66. Script: nhãn theo thời gian phải gọi tên chính sách; thuật ngữ lạ trong nhãn trạng thái; thiếu dòng "Đang chờ người dùng" (WARN); nhắc vòng đời chỉ từ Nhịp 2.
