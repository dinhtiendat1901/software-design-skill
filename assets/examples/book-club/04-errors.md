# Bước 4 — Kiểm thực, mã lỗi & ngoại lệ (Mục 6)

> Hợp đồng: [04-contracts.md](04-contracts.md) · Luồng: [04-flows.md](04-flows.md) · Trạng thái: [README](README.md)

## Vỏ lỗi thống nhất

```json
{
  "error_code": "DOM_BOOK_ALREADY_ON_LOAN",
  "message": "Đầu sách này đang được mượn, chưa trả.",
  "retryable": false,
  "retry_after_ms": null,
  "trace_id": "tr_0193e4b2-8899-7000-a123-998877665544",
  "field_errors": []
}
```

Bộ lọc ngoại lệ toàn cục ghi log kèm `trace_id` và chỉ trả vỏ trên; không lộ thông báo thô của SQLite.

## Bảng 6A — Kiểm thực đầu vào (tầng 1)

Mọi mã `VAL_*` trả `400` kèm `field_errors` chỉ từng trường sai, `Retryable` `NO`; chúng không có dòng ở
Bảng 6B.

| Hợp đồng nguồn | Trường / header | Quy tắc (trước khi mở giao dịch) | Mã lỗi |
| :--- | :--- | :--- | :--- |
| `C-01` | `book_code`, `title`, `author` | Không trống; `book_code` tối đa 20, `title` 200, `author` 120 ký tự (khớp `CHECK` của `04-data.md`) | `VAL_INVALID_BOOK` |
| `C-02` | `book_code`, `borrower_name` | Không trống; `book_code` tối đa 20, `borrower_name` tối đa 100 ký tự | `VAL_INVALID_LOAN` |

## Bảng 6B — Mã lỗi nghiệp vụ & kỹ thuật (tầng 2, 3)

| Mã lỗi | Tầng & vết nguồn | Mã biên | Retryable | Trạng thái để lại dưới DB |
| :--- | :--- | :--- | :--- | :--- |
| `DOM_BOOK_ALREADY_ON_LOAN` | Tầng 2 — `INV-LENDING-01` | `409` | `NO` | Không ghi lượt mượn |
| `DOM_BOOK_CODE_TAKEN` | Tầng 2 — `INV-LENDING-02` | `409` | `NO` | Không ghi đầu sách |
| `DOM_LOAN_ALREADY_RETURNED` | Tầng 2 — `INV-LENDING-03` | `409` | `NO` | Không đổi |
| `DOM_LOAN_NOT_FOUND` | Tầng 2 — `loan_id` không có trong `loans` | `404` | `NO` | Không đổi |
| `DOM_BOOK_NOT_FOUND` | Tầng 2 — `book_code` không có trong `books` | `404` | `NO` | Không ghi lượt mượn |
