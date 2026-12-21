# Bước 4 — Dữ liệu vật lý (Mục 2)

> Hợp đồng: [04-contracts.md](04-contracts.md) · Luồng: [04-flows.md](04-flows.md) · Mã lỗi: [04-errors.md](04-errors.md) · Quyết định: [adr.md](adr.md) · Trạng thái: [README](README.md)

## Quy ước vật lý chung (4.1)

| Quy ước | Giá trị đã chốt | ADR |
| :--- | :--- | :--- |
| Hệ quản trị | SQLite một file, schema `main` | `ADR-02` |
| Khóa chính | `integer` tự tăng | — |
| Tiền | Không có dữ liệu tiền | — |
| Thời điểm | `text` ISO-8601, lưu UTC | — |
| Múi giờ nghiệp vụ | Giờ Việt Nam (UTC+7): ngày mượn, ngày trả tính theo múi này | — |
| Hạn dọn bảng Nhóm 3 mặc định | Không có bảng Nhóm 3 | — |

## Schema `main` — erDiagram Chặng 3

```mermaid
erDiagram
    books ||--o{ loans : "book_id (FK)"

    books {
        integer book_id PK "Nhóm 1: BOOK"
        text book_code UK "NOT NULL, CHECK length <= 20"
        text title "NOT NULL, CHECK length <= 200"
        text author "NOT NULL, CHECK length <= 120"
        text created_at "NOT NULL"
    }
    loans {
        integer loan_id PK "Nhóm 1: LOAN"
        integer book_id FK "NOT NULL"
        text borrower_name "NOT NULL, CHECK length <= 100"
        text borrowed_at "NOT NULL"
        text returned_at "NULL, CHECK >= borrowed_at"
    }
```

## Bảo vệ bất biến (4.1 → 4.3)

| Mã luật | Cách bảo vệ | Ở đâu |
| :--- | :--- | :--- |
| `INV-LENDING-01` | Chỉ mục duy nhất một phần `uq_open_loan_per_book (book_id) WHERE returned_at IS NULL` | 04-data.md: main.loans |
| `INV-LENDING-02` | `UK book_code` | 04-data.md: main.books |
| `INV-LENDING-03` | Đọc lượt mượn theo `loan_id` (không có → `DOM_LOAN_NOT_FOUND`), rồi `UPDATE loans SET returned_at = ? WHERE loan_id = ? AND returned_at IS NULL`; 0 dòng là đã trả | 04-contracts.md: C-03 |

## Chỉ mục vật lý (Mục 2B — chốt ở 4.3)

| Bảng | Chỉ mục & cột / điều kiện | Loại | Truy vấn nguồn |
| :--- | :--- | :--- | :--- |
| `main.loans` | `uq_open_loan_per_book (book_id) WHERE returned_at IS NULL` | Một phần | `C-02`: chặn mượn trùng; `C-04`: tra đầu sách đang cho mượn |

## Bảng Nhóm 3: định nghĩa & vòng đời (Mục 2B)

Không áp dụng: không có bảng Nhóm 3 (không Outbox, không sổ chống trùng).
