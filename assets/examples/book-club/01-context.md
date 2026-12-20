# Bước 1 — Bối cảnh hệ thống & Thực thể hạt nhân

> Thuật ngữ: [Từ điển](glossary.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

## 1. Sơ đồ bối cảnh hệ thống

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Context
    title Sơ đồ bối cảnh — Sổ mượn sách câu lạc bộ

    Person(librarian, "Thủ thư", "Thành viên ban điều hành ghi đầu sách và ghi mượn, trả cho hội viên")

    System_Boundary(b0, "Ranh giới hệ thống (In-scope)") {
        System(loanBook, "Sổ mượn sách", "Quản lý đầu sách của câu lạc bộ và các lượt mượn, trả")
    }

    Rel(librarian, loanBook, "Ghi sách mới, ghi mượn, ghi trả, tra sách đang cho mượn")

    UpdateRelStyle(librarian, loanBook, $offsetY="-15")
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### Phạm vi

| Trong phạm vi (hệ thống tự động hóa / quản lý) | Ngoài phạm vi (ai / hệ thống nào làm thay) |
| :--- | :--- |
| Danh mục đầu sách của câu lạc bộ | Kết nạp và quản lý hội viên — ban điều hành ghi sổ giấy |
| Ghi lượt mượn, ghi trả, tra sách đang cho mượn | Nhắc hội viên trả sách quá hạn — thủ thư gọi điện |

## 2. Thực thể hạt nhân — `erDiagram` Chặng 1

Bản nháp khái niệm, chỉ gồm thực thể kinh doanh cốt lõi.

```mermaid
erDiagram
    BOOK ||--o{ LOAN : "được mượn qua"

    BOOK {
        string book_code "Mã sách dán trên gáy"
        string title "Tên sách"
    }
    LOAN {
        string borrower_name "Tên hội viên mượn"
        date borrowed_on "Ngày mượn"
    }
```
