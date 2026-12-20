# Vùng Mượn trả sách (`LENDING`) — Core

> Bản đồ vùng: [02-domains.md](../02-domains.md) · Từ điển Tầng 1: [glossary.md](../glossary.md) · Câu hỏi treo: [open-questions.md](../open-questions.md) · Trạng thái: [README](../README.md)

## Thực thể logic — `erDiagram` Chặng 2 (Mục 5)

```mermaid
erDiagram
    BOOK ||--o{ LOAN : "được mượn qua"

    BOOK {
        id book_code "Nhóm 1: Mã sách dán trên gáy"
        string title "Tên sách"
        string author "Tác giả"
    }
    LOAN {
        id loan_ref "Nhóm 1: Mã lượt mượn"
        string borrower_name "Tên hội viên mượn"
        date borrowed_on "Ngày mượn"
        date returned_on "Ngày trả, trống khi chưa trả"
    }
```

## Quy trình nghiệp vụ (Mục 3)

Không có quy trình qua bộ lọc: ghi đầu sách, ghi mượn, ghi trả đều là thao tác một bước của thủ thư.

## Vòng đời trạng thái (Mục 4)

Không có thực thể nào qua bộ lọc: `LOAN` chỉ có hai tình trạng, suy ra từ `returned_on` (xem
`OPEN_LOAN`).

## Từ điển Vùng — Tầng 2 (Mục 6)

Kế thừa [Tầng 1](../glossary.md), không chép lại khái niệm không đổi (`BOOK`, `LOAN` giữ nghĩa Tầng 1).

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại tại Vùng | Định nghĩa / Công thức logic trong Vùng | Nguồn gốc / Vết kế thừa |
| :--- | :--- | :--- | :--- | :--- |
| `OPEN_LOAN` | Lượt mượn chưa trả | Derived Formula | `LOAN` có `returned_on` trống; đầu sách có lượt mượn chưa trả là đang cho mượn. | Mới ở Bước 2. |

## Bất biến (Mục 6)

| Mã luật | Phát biểu (biểu thức hoặc ràng buộc) | Thực thể chịu chi phối | Hệ quả khi vi phạm |
| :--- | :--- | :--- | :--- |
| `INV-LENDING-01` | Mỗi `BOOK` có tối đa một `OPEN_LOAN`. | `BOOK`, `LOAN` | Từ chối ghi mượn đầu sách đang cho mượn. |
| `INV-LENDING-02` | Hai `BOOK` không trùng `book_code`. | `BOOK` | Từ chối ghi đầu sách trùng mã. |
| `INV-LENDING-03` | Một `LOAN` đã trả thì không ghi trả lần nữa. | `LOAN` | Từ chối, báo lượt mượn đã trả. |

## Bảng Quyết định (Mục 6)

Không có.
