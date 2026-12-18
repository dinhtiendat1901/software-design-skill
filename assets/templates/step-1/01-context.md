# Bước 1 — Bối cảnh hệ thống & Thực thể hạt nhân

> Thuật ngữ: [Từ điển](glossary.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

## 1. Sơ đồ bối cảnh hệ thống

```mermaid
C4Context
    title Sơ đồ bối cảnh — {{Tên hệ thống}}

    Person(actor1, "{{Tên vai trò}}", "{{Mục đích dùng hệ thống, 1 câu}}")

    System_Boundary(b0, "Ranh giới hệ thống (In-scope)") {
        System(sys, "{{Tên hệ thống}}", "{{Trách nhiệm cốt lõi, 1 câu}}")
    }

    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(ext1, "{{Tên hệ thống ngoài}}", "{{Vai trò của nó, 1 câu}}")
    }

    Rel(actor1, sys, "{{Động từ + thông tin trao đổi}}")
    Rel(sys, ext1, "{{Động từ + thông tin trao đổi}}")

    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="2")
```

### Phạm vi

| Trong phạm vi (hệ thống tự động hóa / quản lý) | Ngoài phạm vi (ai / hệ thống nào làm thay) |
| :--- | :--- |
| {{Trách nhiệm}} | {{Trách nhiệm}} — {{bên làm thay}} |

## 2. Thực thể hạt nhân — `erDiagram` Chặng 1

Bản nháp khái niệm, chỉ gồm thực thể kinh doanh cốt lõi. Sẽ được tái cấu trúc ở Chặng 2, sau khi
phân rã vùng nghiệp vụ.

```mermaid
erDiagram
    %% Tên thực thể trùng cột "Thuật ngữ chuẩn" trong glossary.md
    ENTITY_A ||--o{ ENTITY_B : "{{động từ}}"

    ENTITY_A {
        string business_code "{{Mã định danh nghiệp vụ}}"
    }
```
