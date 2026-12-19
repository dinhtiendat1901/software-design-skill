# (nháp, đang làm) Lựa chọn tự quyết khi triển khai Bước 3

Ghi chép thô trong lúc làm; bản cuối viết lại ở cùng file.

## Trước lần chạy thử 1
1. Script render: coi nhãn Rel + chữ giao thức "[HTTPS]" là một khối; dùng g.c4-shape làm hộp (bắt được mũi tên xuyên hình trụ CSDL).

## Sau lần chạy thử 1 (nha khoa)
2. Lỗi tải lại tab (R1): gốc là Mermaid C4 lấy screen.availWidth làm giới hạn bề ngang; khung trình duyệt ẩn báo 0 → sơ đồ sụp một cột. Sửa: trang render ghi đè Screen.width/availWidth, vẽ mỗi sơ đồ C4 ở 1280 và 3840 px, phải sạch ở cả hai. Loại: mở tab mới mỗi lần (không chữa gốc), iframe bề ngang cố định (Mermaid vẫn đọc screen).
3. Bề ngang kiểm: 1280 (laptop nhỏ phổ biến) và 3840 (màn lớn). Mỗi hàng ≤ 4 khối thì bố cục không đổi từ 1280 trở lên. Loại 1920 làm mốc nhỏ (bỏ sót laptop 1280–1536).
4. Bố cục C4Container mới, cùng khung với Bước 1: Person → System_Boundary (hàng trên: kho dữ liệu rồi giao diện; hàng dưới: tiến trình nền rồi API) → Boundary "Hệ thống bên ngoài" (hệ thống nhận nhiều mũi tên nhất trước) → Rel → UpdateRelStyle → UpdateLayoutConfig(N, 1). N = số khối hàng trên, ≥ số Person và số System_Ext, trong 2–4. Mọi Rel từ Person và tới System_Ext dời $offsetY="-40". Thay bố cục cũ (bx trước, $c4BoundaryInRow="2") vì bố cục cũ đổi theo bề ngang màn. Tìm bằng thử 240 thứ tự container × 2 thứ tự hệ thống ngoài; phát hiện Mermaid đếm tiếp số khối từ khung hệ thống sang khung hệ thống ngoài (ghi vào hướng dẫn).
5. Cổng render (F13): `--serve 0` tự chọn cổng trống; cổng bận thì báo lỗi và thoát (tắt SO_REUSEADDR, bật SO_EXCLUSIVEADDRUSE trên Windows). Hướng dẫn dặn mở đúng địa chỉ trên dòng "Mở http://…". Loại: giữ 8765 cố định.
6. F1 chỗ trống mẫu: script áp luật chặt dần theo tiến độ cho chỗ trống, tính theo mục chứa nó (Phương án, sơ đồ: 3.1; Cư trú: 3.2; Ma trận: 3.3); mẫu adr.md chỉ còn dòng tiêu đề. Loại: mẫu chỉ có tiêu đề cho mọi bảng (mất gợi ý định dạng).
7. F2 ngưỡng dựng nháp: trước khi chọn ở 3.1 chỉ nháp bảng đánh đổi; C4Container chỉ chép Person, System_Ext; container điền sau khi chọn.
8. F3 trục neo: trục 1 thành "Khối lượng và nhịp chạy" (sự thật); thiếu cả 4 trục thì hỏi 3, trục còn lại gắn [Giả định].
9. F4 giao quyền ở 3.1: người dùng xác nhận = người dùng chọn, không gắn nhãn, ghi việc giao quyền vào ô Lý do.
10. F5 đổi hệ quản trị: kiểm mức cô lập và bất biến; lý do dựa trên hiểu nhầm thì nêu đánh đổi một lần. MySQL: schema = database; script nhận `Database:`.
11. F6 quy tắc Bước 2 cần đổi: mục 3f mới (ghi câu treo chặng Bước 2, viết trung lập, hỏi ở cổng). Script `--gate` liệt kê câu treo mở của bước đã duyệt ở mức INFO (không WARN, vì người dùng được quyền để treo; ví dụ banking có OQ-05 như vậy).
12. F7 câu treo về phong cách, lưu trữ: đóng bằng ADR, không cần dòng ma trận; đóng ngay ở bước con giải nó; script kiểm chỗ trỏ tới có thật (S2).
13. F8 tách thêm khối giữa chừng: thủ tục 4 bước; thêm tiến trình cùng CSDL = bổ sung ngược 3.1, ADR mới "Bổ sung ADR-xx:", không thay; tách dịch vụ có CSDL riêng = quay về 3.1, thay ADR, xác nhận lại 3.2. Định nghĩa "lai". Sửa lưu đồ cho khớp.
14. F9 nhãn ở Bước 3: ô Quyết định của ADR → ô ma trận → nhãn Rel (thêm vào foundations 3.6).
15. F10 tên: phong cách gọi "API + Worker nền"; container mẫu "Tiến trình nền"; đổi tên container được sửa chữ trong ADR.
16. F11 định nghĩa 3.4 (4 việc); 3.4 Đã chốt trước khi Chờ duyệt; `--gate` FAIL nếu chưa.
17. F12 ví dụ: bỏ số timeout/thử lại; hướng dẫn: không ghi con số trừ khi người dùng nêu. Thêm dòng "tích hợp ngược chiều vào mạng nội bộ → ghi ràng buộc ADR, bàn giao Bước 4".
18. S1–S10 script: công nghệ phụ trợ phải nằm ở ô Quyết định (chỉ ở ô Phương án đã loại → FAIL); câu đóng phải trỏ ADR/kênh có thật; hai cột mỏ neo không được "—"/"Không"; hai vùng chung schema → FAIL; kiểm mọi tên container trong ô; dòng tới hệ thống ngoài phải External, cấp lạ FAIL khi 3.3 đã chốt; độ phủ hệ thống ngoài phải qua cột Kênh; `--gate` FAIL khi thiếu dòng bàn giao Bước 4 (kể cả không có mầm); (Claude đề xuất) còn sau khi duyệt → WARN; WARN của Bước 2 hiện thành INFO; `--help`, tùy chọn lạ; bỏ thông điệp trùng.
19. Lời thường: số Mục chỉ để đối chiếu; nói với người dùng bằng lời thường.
