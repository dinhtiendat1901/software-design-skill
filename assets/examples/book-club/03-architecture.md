# Bước 3 — Kiến trúc tổng thể (HLD)

> Quyết định kiến trúc: [adr.md](adr.md) · Bản đồ vùng: [02-domains.md](02-domains.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

Cấu hình người dùng xác nhận ở 3.1 (hạng Gọn): một ứng dụng web chạy module `LENDING`, dữ liệu trong một
file SQLite (`ADR-01`, `ADR-02`).

## Sơ đồ khối thực thi — `C4Container` (Mục 2, 3, 4)

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Container
    title Sơ đồ khối thực thi — Sổ mượn sách câu lạc bộ

    Person(librarian, "Thủ thư", "Thành viên ban điều hành ghi đầu sách và ghi mượn, trả cho hội viên")

    System_Boundary(b0, "Sổ mượn sách") {
        ContainerDb(db, "CSDL sổ mượn", "SQLite", "Schema: main")
        Container(app, "Ứng dụng sổ mượn", "Python, FastAPI, trang HTML", "Module: LENDING")
    }

    Rel(librarian, app, "Ghi sách, mượn, trả", "HTTPS")
    Rel(app, db, "Đọc ghi", "SQLite, một file")

    UpdateRelStyle(librarian, app, $offsetY="-40")
    UpdateRelStyle(app, db, $offsetY="-70")
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

## Cư trú & cô lập dữ liệu theo vùng (Mục 2, 3)

| Mã vùng | Vai trò | Container thực thi | Lưu trữ gốc & vách ngăn | Kho phụ trợ & ràng buộc biên |
| :--- | :--- | :--- | :--- | :--- |
| `LENDING` | Core | Ứng dụng sổ mượn (module `LENDING`) | CSDL sổ mượn → Schema `main` | Không. |

## Ma trận giao tiếp, chịu lỗi & mầm Nhóm 3 (Mục 4)

Không áp dụng: một vùng, không có hệ thống ngoài, không có việc nền.
