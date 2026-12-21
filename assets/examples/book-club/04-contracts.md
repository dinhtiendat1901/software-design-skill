# Bước 4 — Hợp đồng giao diện (Mục 3)

> Dữ liệu: [04-data.md](04-data.md) · Luồng: [04-flows.md](04-flows.md) · Mã lỗi: [04-errors.md](04-errors.md) · Trạng thái: [README](README.md)

## Bảng chỉ mục hợp đồng

| Mã | Biên | Hợp đồng | Loại | Nơi cài | Kênh Bước 3 | Error Hooks |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `C-01` | 1A | `POST /api/books` | Lệnh ghi | Ứng dụng sổ mượn (`LENDING`) | — | `VAL_INVALID_BOOK`, `DOM_BOOK_CODE_TAKEN` |
| `C-02` | 1A | `POST /api/loans` | Lệnh ghi | Ứng dụng sổ mượn (`LENDING`) | — | `VAL_INVALID_LOAN`, `DOM_BOOK_NOT_FOUND`, `DOM_BOOK_ALREADY_ON_LOAN` |
| `C-03` | 1A | `POST /api/loans/{loan_id}/return` | Lệnh ghi | Ứng dụng sổ mượn (`LENDING`) | — | `DOM_LOAN_NOT_FOUND`, `DOM_LOAN_ALREADY_RETURNED` |
| `C-04` | 1A | `GET /api/books` — kèm cờ đang cho mượn | Đọc | Ứng dụng sổ mượn (`LENDING`) | — | Không |

## Biên 1A — API vào

```typescript
// [C-01] POST /api/books — ghi đầu sách mới
interface CreateBookRequest {
  book_code: string;   // 1–20 ký tự
  title: string;       // 1–200 ký tự
  author: string;      // 1–120 ký tự
}
interface CreateBookResponse {
  book_id: string;
}

// [C-02] POST /api/loans — ghi mượn
interface CreateLoanRequest {
  book_code: string;
  borrower_name: string;  // 1–100 ký tự
}
interface CreateLoanResponse {
  loan_id: string;
  borrowed_at: string;    // ISO-8601 UTC
}

// [C-03] POST /api/loans/{loan_id}/return — ghi trả
interface ReturnLoanResponse {
  loan_id: string;
  returned_at: string;    // ISO-8601 UTC
}

// [C-04] GET /api/books — danh sách đầu sách kèm cờ đang cho mượn
interface BookListItem {
  book_id: string;
  book_code: string;
  title: string;
  author: string;
  on_loan: boolean;          // có lượt mượn chưa trả
  open_loan_id: string | null;
}
interface ListBooksResponse {
  items: BookListItem[];     // sắp theo book_code; câu lạc bộ dưới 2.000 cuốn nên không phân trang
}
```
