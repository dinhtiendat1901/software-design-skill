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
