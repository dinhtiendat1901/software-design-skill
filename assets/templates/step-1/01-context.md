# Bước 1 — Bối cảnh hệ thống & Thực thể hạt nhân

> Thuật ngữ: [Từ điển](glossary.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

## 1. Sơ đồ bối cảnh hệ thống

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Context
    title Sơ đồ bối cảnh — {{Tên hệ thống}}

    Person(actor1, "{{Tên vai trò}}", "{{Mục đích dùng hệ thống, 1 câu}}")

    System_Boundary(b0, "Ranh giới hệ thống (In-scope)") {
        System(sys, "{{Tên hệ thống}}", "{{Trách nhiệm cốt lõi, 1 câu}}")
    }

    %% Không có hệ thống ngoài nào thì xóa cả khối Boundary(bx…) này.
    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(ext1, "{{Tên hệ thống ngoài}}", "{{Vai trò của nó, 1 câu}}")
    }

    Rel(actor1, sys, "{{Động từ + thông tin trao đổi}}")
    Rel(sys, ext1, "{{Động từ + thông tin trao đổi}}")

    %% Nhãn so le: Person thứ 1,2,3,4 → -15, -45, -75, 0 (lặp lại); System_Ext thứ 1,3… -40, thứ 2,4… 0
    UpdateRelStyle(actor1, sys, $offsetY="-15")
    UpdateRelStyle(sys, ext1, $offsetY="-40")
    %% N = max(3, số Person, số System_Ext), tối đa 4
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### Phạm vi

| Trong phạm vi (hệ thống tự động hóa / quản lý) | Ngoài phạm vi (ai / hệ thống nào làm thay) |
| :--- | :--- |
| {{Trách nhiệm}} | {{Trách nhiệm}} — {{ai / hệ thống nào làm thay, hoặc: chưa xác định}} |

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
