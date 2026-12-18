# Câu hỏi treo (Parking Lot)

Vấn đề quan trọng nhưng thuộc bước sau. Ghi lại để không bỏ quên, không bàn sâu ở bước hiện tại.
Mã tăng dần, không dùng lại. Cột cuối ghi bước theo bảng bước của skill, thêm chặng Entity nếu
liên quan thực thể, ví dụ `Bước 2 — Phân rã vùng nghiệp vụ (Chặng 2 Entity)`; thuộc hai bước thì
ghi cả hai: `Bước 2 (…); Bước 4 (…)`.

| Mã | Vấn đề / Câu hỏi | Phát sinh từ đâu | Chặng giải quyết dự kiến |
| :--- | :--- | :--- | :--- |
| `OQ-01` | Cơ chế phong tỏa số dư tạm thời khi lệnh liên ngân hàng đang chờ kết quả quyết toán, tránh chi tiêu đúp. | Thảo luận thực thể `BALANCE` và `TRANSFER_ORDER` | Bước 2 — Phân rã vùng nghiệp vụ (Chặng 2 Entity) |
| `OQ-02` | Chống tạo trùng lệnh chuyển tiền khi ứng dụng của khách hàng mất mạng rồi gửi lại yêu cầu. | Thảo luận luồng Khách hàng → Hệ thống | Bước 4 — Thiết kế chi tiết (Chặng 3 Entity) |
