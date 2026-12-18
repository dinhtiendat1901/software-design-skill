# Câu hỏi treo (Parking Lot)

Vấn đề quan trọng nhưng thuộc bước sau. Ghi lại để không bỏ quên, không bàn sâu ở bước hiện tại.
Mã tăng dần, không dùng lại. Cột Chặng ghi bước theo bảng bước của skill, thêm chặng Entity nếu
liên quan thực thể, ví dụ `Bước 2 — Phân rã vùng nghiệp vụ (Chặng 2 Entity)`; thuộc hai bước thì
ghi cả hai: `Bước 2 (…); Bước 4 (…)`. Cột Trạng thái: `Mở`, hoặc `Đã giải quyết — <ở đâu>` khi một
bước sau đã giải quyết. Không xóa dòng đã giải quyết.

| Mã | Vấn đề / Câu hỏi | Phát sinh từ đâu | Chặng giải quyết dự kiến | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| `OQ-01` | Cơ chế phong tỏa số dư tạm thời khi lệnh liên ngân hàng đang chờ kết quả quyết toán, tránh chi tiêu đúp. | Thảo luận thực thể `BALANCE` và `TRANSFER_ORDER` | Bước 2 — Phân rã vùng nghiệp vụ (Chặng 2 Entity) | Đã giải quyết — domains/LEDGER.md: `BALANCE_HOLD`, `INV-LEDGER-02` |
| `OQ-02` | Chống tạo trùng lệnh chuyển tiền khi ứng dụng của khách hàng mất mạng rồi gửi lại yêu cầu. | Thảo luận luồng Khách hàng → Hệ thống | Bước 4 — Thiết kế chi tiết (Chặng 3 Entity) | Mở |
| `OQ-03` | Cách kỹ thuật phát hiện `BALANCE_HOLD` đã hết `HOLD_TTL` để chuyển sang chờ đối soát. | Bước 2 — vùng `LEDGER`, vòng đời `BALANCE_HOLD` | Bước 4 — Thiết kế chi tiết | Mở |
| `OQ-04` | Kênh nhận báo cáo quyết toán hằng ngày từ Mạng Liên ngân hàng (tệp hay gọi trực tuyến). | Bước 2 — vùng `RECON`, quy trình đối soát cuối ngày | Bước 3 — Kiến trúc tổng thể | Mở |
| `OQ-05` | Cách hồ sơ khách hàng do quầy giao dịch lập được đưa vào hệ thống. | Bước 2 — Hồ sơ Vùng `PROFILE` | Bước 3 — Kiến trúc tổng thể | Mở |
