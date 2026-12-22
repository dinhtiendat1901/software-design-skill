# Bước 4 — Kiểm thực, mã lỗi & ngoại lệ (Mục 6)

> Hợp đồng: [04-contracts.md](04-contracts.md) · Luồng: [04-flows.md](04-flows.md) · Dữ liệu: [04-data.md](04-data.md) · Trạng thái: [README](README.md)

Tài liệu riêng, dùng chung cho ứng dụng khách hàng, bàn làm việc đối soát, các module và Background
Worker. Ba tầng: `VAL_*` ở `*Handler` trước khi chạm DB; `DOM_*` sau khi đọc và khóa dữ liệu; `TECH_*` /
`EXT_*` cho va chạm đồng thời, chống trùng, đối tác.

## Vỏ lỗi thống nhất

```json
{
  "error_code": "DOM_INSUFFICIENT_FUNDS",
  "message": "Số dư khả dụng không đủ để thực hiện giao dịch.",
  "retryable": false,
  "retry_after_ms": null,
  "trace_id": "tr_0193e4b2-8899-7000-a123-998877665544",
  "field_errors": []
}
```

Bộ lọc ngoại lệ toàn cục của Online Core API ghi log nội bộ kèm `trace_id` và chỉ trả vỏ này. Không lộ
thông báo thô của PostgreSQL (tên schema, bảng, constraint), stack trace hay nguyên văn lỗi của Mạng
Liên ngân hàng và Cổng Thông báo. Gửi lại đúng `Idempotency-Key` của lệnh đã xong thì trả lại kết quả
đã lưu ở `payment.idempotency_records`, không báo lỗi. Mã có Mã biên `Nội bộ` chỉ đi giữa các module
hay trong Background Worker, không trả cho client.

`Retryable`: `NO` | `YES_SAME_KEY` (gửi lại đúng key cũ) | `YES_BACKOFF` (thử lại sau, giãn cách).

## Bảng 6A — Kiểm thực đầu vào (tầng 1)

| Hợp đồng nguồn | Trường / header | Quy tắc (trước khi mở giao dịch) | Mã lỗi |
| :--- | :--- | :--- | :--- |
| `C-01`, `C-02` | `Idempotency-Key` | Bắt buộc, đúng dạng UUID | `VAL_MISSING_OR_INVALID_IDEMPOTENCY_KEY` |
| `C-01` | `amount`, `currency` | Chuỗi thập phân `> 0`, tối đa 15 chữ số phần nguyên và 4 chữ số thập phân; `currency` thuộc danh mục ISO-4217 được hỗ trợ | `VAL_INVALID_TRANSFER_AMOUNT` |
| `C-01`, `C-06` | `source_account_id`, `beneficiary_id`, `target_account_number`, `target_bank_code` | UUID hợp lệ; có `beneficiary_id` hoặc đủ cặp số tài khoản, mã ngân hàng; số tài khoản 6–34 chữ số; mã ngân hàng 8–11 ký tự | `VAL_INVALID_ACCOUNT_OR_BENEFICIARY` |
| `C-02` | `otp` | Đúng 6 chữ số | `VAL_INVALID_OTP_FORMAT` |
| `C-07` | `outcome`, `resolution_note` | `outcome` là `CONFIRMED_COMPLETED` hay `CONFIRMED_FAILED`; ghi chú 1–2000 ký tự sau khi cắt khoảng trắng | `VAL_INVALID_CONCLUSION` |

## Bảng 6B — Mã lỗi nghiệp vụ & kỹ thuật (tầng 2, 3)

| Mã lỗi | Tầng & vết nguồn | Mã biên | Retryable | Trạng thái để lại dưới DB |
| :--- | :--- | :--- | :--- | :--- |
| `DOM_SOURCE_ACCOUNT_NOT_OWNED` | Tầng 2 — `DT-PAYMENT-01` dòng 2 (Luồng 1) | `422` | `NO` | Chưa mở giao dịch; không ghi lệnh |
| `DOM_CUSTOMER_SUSPENDED` | Tầng 2 — `DT-PAYMENT-01` dòng 3, `CUSTOMER_STATUS` (Luồng 1) | `422` | `NO` | Chưa mở giao dịch; không ghi lệnh |
| `DOM_BENEFICIARY_NOT_OWNED` | Tầng 2 — `INV-PROFILE-01` (Luồng 1) | `422` | `NO` | Chưa mở giao dịch; không ghi lệnh |
| `DOM_SAME_SOURCE_AND_TARGET` | Tầng 2 — `DT-PAYMENT-01` dòng 5 (Luồng 1) | `422` | `NO` | Chưa mở giao dịch; không ghi lệnh |
| `DOM_DAILY_LIMIT_EXCEEDED` | Tầng 2 — `INV-PAYMENT-01` (Luồng 1) | `422` | `NO` | Không ghi lệnh; bản ghi chống trùng `FAILED` lưu kết quả |
| `DOM_DUPLICATE_BENEFICIARY` | Tầng 2 — `INV-PROFILE-02` (`C-06`, `UK`) | `409` | `NO` | Không ghi; trả mã mục đã có |
| `DOM_ORDER_NOT_AWAITING_OTP` | Tầng 2 — [Guard] vòng đời `TRANSFER_ORDER`: chỉ xác nhận khi `AWAITING_OTP` (Luồng 2) | `409` | `NO` | Không đổi |
| `DOM_OTP_INVALID_OR_EXPIRED` | Tầng 2 — [Guard] vòng đời `TRANSFER_ORDER`: OTP đúng trong `OTP_WINDOW` (Luồng 2) | `422` | `NO` | Lệnh giữ `AWAITING_OTP`; hết hạn thì Luồng 3 hủy |
| `DOM_ACCOUNT_NOT_ACTIVE` | Tầng 2 — `INV-LEDGER-05` (Luồng 2) | `422` | `NO` | Rollback TX 2; lệnh `FAILED`, bản ghi chống trùng `FAILED` |
| `DOM_INSUFFICIENT_FUNDS` | Tầng 2 — `INV-LEDGER-01` (Luồng 2) | `422` | `NO` | Rollback TX 2, nhả khóa dòng tài khoản; lệnh `FAILED`, bản ghi chống trùng `FAILED` |
| `DOM_ORDER_NOT_FUNDS_HELD` | Tầng 2 — `INV-PAYMENT-02` (Luồng 2, Luồng 7) | `409` | `NO` | Không gửi; giải tỏa khoản giữ vừa tạo; bản ghi chống trùng `FAILED` |
| `DOM_TRANSFER_ORDER_NOT_FOUND` | Tầng 2 — `transfer_order_id` không có, hay lệnh không thuộc khách đang gọi (`C-02`, `C-03`, `C-04`) | `404` | `NO` | Không đổi |
| `DOM_ACCOUNT_NOT_FOUND` | Tầng 2 — `account_id` không có, hay tài khoản không thuộc khách đang gọi (`C-05`) | `404` | `NO` | Không đổi |
| `DOM_DISCREPANCY_CASE_NOT_FOUND` | Tầng 2 — `case_id` không có trong `discrepancy_cases` (`C-07`) | `404` | `NO` | Không đổi |
| `DOM_ORDER_NOT_CANCELLABLE` | Tầng 2 — `INV-PAYMENT-03` (`C-03`) | `409` | `NO` | Không đổi |
| `DOM_ORDER_ALREADY_CLOSED` | Tầng 2 — `INV-PAYMENT-04` (Luồng 5, Luồng 8) | Nội bộ | `NO` | Lệnh không đổi; kết quả đến muộn ghi vào `external_call_logs`; khoản giữ còn treo thì chốt hay giải tỏa khi kết luận khớp trạng thái lệnh |
| `DOM_HOLD_PENDING_RECON` | Tầng 2 — `INV-LEDGER-02` (`C-11`) | Nội bộ | `NO` | Khoản giữ giữ nguyên `EXPIRED_PENDING_RECON` |
| `DOM_LEDGER_ENTRY_IMMUTABLE` | Tầng 2 — `INV-LEDGER-03` (`C-11`) | Nội bộ | `NO` | Không đổi; sửa sai bằng bút toán đảo chiều |
| `DOM_HOLD_ALREADY_SETTLED` | Tầng 2 — `INV-LEDGER-04` (Luồng 5) | Nội bộ | `NO` | Rollback; bút toán cũ giữ nguyên nhờ `UK hold_id` |
| `DOM_BATCH_INCOMPLETE` | Tầng 2 — `INV-RECON-01` (Luồng 6) | Nội bộ | `YES_BACKOFF` | Phiên giữ `MATCHING` tới lần thử sau |
| `DOM_BATCH_HAS_OPEN_CASES` | Tầng 2 — `INV-RECON-02` (Luồng 6) | Nội bộ | `YES_BACKOFF` | Phiên giữ `MATCHING` |
| `DOM_CONCLUSION_ALREADY_RECORDED` | Tầng 2 — `INV-RECON-03` (Luồng 5) | `409` | `NO` | Không đổi kết luận đã ghi; lần ghi trước bị dở dang thì Luồng 8 chạy tiếp |
| `TECH_IDEMPOTENCY_IN_PROGRESS` | Tầng 3 — trùng `UK` của `idempotency_records` khi lệnh gốc đang chạy (Luồng 1, Luồng 2) | `409` | `YES_SAME_KEY` | Lệnh gốc chạy tiếp; luồng trùng dừng ở TX 1; lệnh gốc của Luồng 2 bị dở dang thì Luồng 7 đóng |
| `TECH_IDEMPOTENCY_MISMATCH` | Tầng 3 — cùng key nhưng khác `request_hash` (Luồng 1, Luồng 2) | `422` | `NO` | Bản ghi gốc giữ nguyên |
| `TECH_CONCURRENCY_CONFLICT` | Tầng 3 — lệch `version` của `transfer_orders`, `beneficiaries` (Luồng 2) | `409` | `YES_BACKOFF` | Không ghi thay đổi; ở Luồng 2 thì giải tỏa khoản giữ, bản ghi chống trùng `FAILED`; client đọc lại trạng thái rồi quyết |
| `EXT_NOTIFY_UNAVAILABLE` | Tầng 3 — `NotificationPort` trả `NACK_REJECTED` hay `UNKNOWN_TIMEOUT` (Luồng 1) | `503` | `YES_BACKOFF` | Lệnh ở `AWAITING_OTP`, tự hủy khi hết `OTP_WINDOW`; bản ghi chống trùng `FAILED` |
| `EXT_INTERBANK_REJECTED` | Tầng 3 — `InterbankTransferPort` trả `NACK_REJECTED` (Luồng 2, Luồng 7) | `422` | `NO` | Khoản giữ `RELEASED`; lệnh `FAILED`; bản ghi chống trùng `FAILED` |
| `EXT_INTERBANK_TIMEOUT_PENDING` | Tầng 3 — `InterbankTransferPort` trả `UNKNOWN_TIMEOUT` (Luồng 2) | `202` | `YES_SAME_KEY` | **Giữ nguyên khoản giữ `HELD`** (`INV-LEDGER-02`); lệnh `SENT` chờ Luồng 3 và đối soát |
| `EXT_SETTLEMENT_REPORT_NOT_READY` | Tầng 3 — `SettlementReportPort` trả `NACK_NOT_READY` hay `UNKNOWN_TIMEOUT` (Luồng 6) | Nội bộ | `YES_BACKOFF` | Phiên giữ `OPEN`, thử lại sau |
