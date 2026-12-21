# Bước 4 — Kiểm thực, mã lỗi & ngoại lệ (Mục 6)

> Hợp đồng: [04-contracts.md](04-contracts.md) · Luồng: [04-flows.md](04-flows.md) · Dữ liệu: [04-data.md](04-data.md) · Trạng thái: [README](README.md)

Tài liệu riêng, dùng chung cho client, module nội bộ và Worker. Ba tầng: `VAL_*` ở `*Handler` trước khi
chạm DB; `DOM_*` sau khi đọc và khóa dữ liệu; `TECH_*` / `EXT_*` cho va chạm đồng thời, chống trùng,
đối tác.

## Vỏ lỗi thống nhất

```json
{
  "error_code": "{{DOM_…}}",
  "message": "{{Thông điệp cho người dùng, không lộ chi tiết nội bộ}}",
  "retryable": false,
  "retry_after_ms": null,
  "trace_id": "{{tr_…}}",
  "field_errors": []
}
```

Bộ lọc ngoại lệ toàn cục ghi log nội bộ kèm `trace_id` và chỉ trả vỏ này. Không lộ thông báo thô của
driver SQL (schema, bảng, constraint), stack trace hay nguyên văn lỗi của đối tác. Gửi lại đúng
`Idempotency-Key` của lệnh đã xong thì trả lại kết quả đã lưu, không báo lỗi.

`Retryable`: `NO` | `YES_SAME_KEY` (gửi lại đúng key cũ) | `YES_BACKOFF` (thử lại sau, giãn cách).

## Bảng 6A — Kiểm thực đầu vào (tầng 1)

Mọi mã `VAL_*` trả `400` kèm `field_errors` chỉ từng trường sai, `Retryable` `NO`; chúng không có dòng ở
Bảng 6B.

| Hợp đồng nguồn | Trường / header | Quy tắc (trước khi mở giao dịch) | Mã lỗi |
| :--- | :--- | :--- | :--- |
| `{{C-01}}` | `{{Idempotency-Key}}` | {{Bắt buộc, đúng dạng UUID}} | `{{VAL_…}}` |

## Bảng 6B — Mã lỗi nghiệp vụ & kỹ thuật (tầng 2, 3)

| Mã lỗi | Tầng & vết nguồn | Mã biên | Retryable | Trạng thái để lại dưới DB |
| :--- | :--- | :--- | :--- | :--- |
| `{{DOM_…}}` | {{Tầng 2 — INV-… (Luồng N)}} | {{422}} | {{NO}} | {{Rollback TX n; …}} |
