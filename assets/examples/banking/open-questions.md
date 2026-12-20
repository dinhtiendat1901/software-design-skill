# Câu hỏi treo (Parking Lot)

Vấn đề quan trọng nhưng thuộc bước sau. Ghi lại để không bỏ quên, không bàn sâu ở bước hiện tại.
Mã tăng dần, không dùng lại. Cột Chặng ghi bước theo bảng bước của skill, thêm chặng Entity nếu
liên quan thực thể, ví dụ `Bước 2 — Phân rã vùng nghiệp vụ (Chặng 2 Entity)`; thuộc hai bước thì
ghi cả hai: `Bước 2 (…); Bước 4 (…)`. Cột Trạng thái: `Mở`; `Đã giải quyết — <ở đâu>` khi một
bước sau đã giải quyết; `Hoãn — <lý do>` khi người dùng chọn để phiên bản sau. Không xóa dòng nào.

| Mã | Vấn đề / Câu hỏi | Phát sinh từ đâu | Chặng giải quyết dự kiến | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| `OQ-01` | Cơ chế phong tỏa số dư tạm thời khi lệnh liên ngân hàng đang chờ kết quả quyết toán, tránh chi tiêu đúp. | Thảo luận thực thể `BALANCE` và `TRANSFER_ORDER` | Bước 2 — Phân rã vùng nghiệp vụ (Chặng 2 Entity) | Đã giải quyết — domains/LEDGER.md: `BALANCE_HOLD`, `INV-LEDGER-02` |
| `OQ-02` | Chống tạo trùng lệnh chuyển tiền khi ứng dụng của khách hàng mất mạng rồi gửi lại yêu cầu. | Thảo luận luồng Khách hàng → Hệ thống | Bước 4 — Thiết kế chi tiết (Chặng 3 Entity) | Đã giải quyết — 04-flows.md: Luồng 1 |
| `OQ-03` | Cách kỹ thuật phát hiện `BALANCE_HOLD` đã hết `HOLD_TTL` để chuyển sang chờ đối soát. | Bước 2 — vùng `LEDGER`, vòng đời `BALANCE_HOLD` | Bước 4 — Thiết kế chi tiết | Đã giải quyết — 04-flows.md: Luồng 3 |
| `OQ-04` | Kênh nhận báo cáo quyết toán hằng ngày từ Mạng Liên ngân hàng (tệp hay gọi trực tuyến). | Bước 2 — vùng `RECON`, quy trình đối soát cuối ngày | Bước 3 — Kiến trúc tổng thể | Đã giải quyết — adr.md: ADR-05 |
| `OQ-05` | Cách hồ sơ khách hàng do quầy giao dịch lập được đưa vào hệ thống. Bước 3 thấy cần thêm một hệ thống ngoài (hệ thống quầy) hay một tác nhân mới, nên dời về Bước 1. | Bước 2 — Hồ sơ Vùng `PROFILE` | Bước 1 — cập nhật sơ đồ bối cảnh (mở lại khi người dùng đồng ý) | Hoãn — phiên bản đầu, hồ sơ khách lập tại quầy được nạp bằng tệp do quầy xuất hằng ngày (thao tác vận hành); tích hợp hệ thống quầy để phiên bản sau |
| `OQ-06` | Vật lý hóa các mầm Nhóm 3 theo ma trận Giao tiếp: `OUTBOX_EVENT` (`payment`, `ledger`), `IDEMPOTENCY_RECORD`, `EXTERNAL_CALL_LOG` (`payment`). | Bước 3 — `03-architecture.md`, ma trận Giao tiếp | Bước 4 — Thiết kế chi tiết (Chặng 3 Entity) | Đã giải quyết — 04-data.md: Bảng Nhóm 3 |
| `OQ-07` | Chữ ký cổng module `LEDGER` cho `PAYMENT`, cơ chế khóa dòng `ACCOUNT`, và `sequenceDiagram` tra soát lệnh treo. | Bước 3 — `adr.md`: ADR-01, ADR-04 | Bước 4 — Thiết kế chi tiết | Đã giải quyết — 04-contracts.md: C-11; 04-flows.md: Luồng 2 |
