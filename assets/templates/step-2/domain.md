# {{Vùng …}} (`DOMAIN_CODE`) — {{Core / Supporting / Generic}}

> Bản đồ vùng: [02-domains.md](../02-domains.md) · Từ điển Tầng 1: [glossary.md](../glossary.md) · Câu hỏi treo: [open-questions.md](../open-questions.md) · Trạng thái: [README](../README.md)

## Thực thể logic — `erDiagram` Chặng 2 (Mục 5)

```mermaid
erDiagram
    %% Thay DOMAIN_CODE, ENTITY_A, OTHER_ENTITY_REF, VALUE_A… bằng tên thật.
    %% Thực thể vùng khác: hậu tố _REF, đúng 1 thuộc tính định danh.
    %% Thuộc tính đầu tiên của thực thể trong vùng: kiểu id, chú thích bắt đầu "Nhóm 1:" hoặc "Nhóm 2:".
    OTHER_ENTITY_REF ||--o{ ENTITY_A : "{{động từ}}"

    OTHER_ENTITY_REF {
        id other_code "Tham chiếu chỉ đọc từ vùng {{MA_VUNG_KHAC}}"
    }
    ENTITY_A {
        id entity_code "Nhóm 1: {{Định danh nghiệp vụ}}"
        enum status "VALUE_A, VALUE_B, VALUE_C"
    }
```

## Quy trình nghiệp vụ (Mục 3)

<!-- Một mục con cho mỗi quy trình qua bộ lọc. Không có quy trình nào qua bộ lọc thì thay cả mục
bằng một dòng: Không có quy trình qua bộ lọc: <lý do>
Chưa tới Nhịp 2 thì để một dòng "Chưa làm (tới Nhịp 2)." thay cho khối mẫu bên dưới. -->

### Quy trình: {{Tên quy trình}}

```mermaid
flowchart TD
    subgraph LANE_1["{{Tên tác nhân / hệ thống ngoài / vùng}}"]
        S1(["{{Kích hoạt}}"])
        E1(["{{Kết cục}}"])
    end
    subgraph LANE_2["{{Vùng …}}"]
        A1{"{{Điều kiện kinh doanh?}}"}
        A2["{{Động từ + danh từ chuẩn}}"]
    end
    S1 --> A1
    A1 -- "{{Có}}" --> A2 --> E1
    A1 -- "{{Không}}" --> E1
```

## Vòng đời trạng thái (Mục 4)

<!-- Một mục con cho mỗi thực thể qua bộ lọc. Thực thể có enum status từ 3 giá trị mà không vẽ thì
ghi: Không vẽ vòng đời: `ENTITY` — <lý do>. Không thực thể nào qua bộ lọc thì thay cả mục bằng một dòng:
Không có thực thể nào qua bộ lọc: <lý do> -->

### Vòng đời `ENTITY_A`

```mermaid
stateDiagram-v2
    [*] --> VALUE_A : {{Sự kiện [Điều kiện chắn]}}
    VALUE_A --> VALUE_B : {{Sự kiện}}
    VALUE_A --> VALUE_C : {{Sự kiện}}
    VALUE_B --> [*]
    VALUE_C --> [*]
```

## Từ điển Vùng — Tầng 2 (Mục 6)

Kế thừa [Tầng 1](../glossary.md), không chép lại khái niệm không đổi.

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại tại Vùng | Định nghĩa / Công thức logic trong Vùng | Nguồn gốc / Vết kế thừa |
| :--- | :--- | :--- | :--- | :--- |
| `{{TERM}}` | {{Tên hiển thị}} | {{Entity (Nhóm 1) / Entity (Nhóm 2) / Derived Formula / Domain Policy / Domain Concept}} | {{1–2 câu hoặc công thức}} | {{Tách từ / Đổi tên từ / Hạ cấp từ … (Bước 1); hoặc Mới ở Bước 2 …}} |

## Bất biến (Mục 6)

<!-- Vùng Generic không lập thì thay bảng bằng: Không lập Bảng Bất biến (vùng Generic). -->

| Mã luật | Phát biểu (biểu thức hoặc ràng buộc) | Thực thể chịu chi phối | Hệ quả khi vi phạm |
| :--- | :--- | :--- | :--- |
| `INV-DOMAIN_CODE-01` | {{Phát biểu kiểm được đúng/sai}} | `ENTITY_A` | {{Hệ thống làm gì khi vi phạm}} |

## Bảng Quyết định (Mục 6)

<!-- Chỉ khi một hình thoi trên lưu đồ gộp nhiều biến số. Không có thì ghi: Không có. -->

### `DT-DOMAIN_CODE-01` — {{Câu hỏi của hình thoi}}

| {{Điều kiện 1}} | {{Điều kiện 2}} | Kết quả |
| :--- | :--- | :--- |
| {{Có}} | {{Có}} | {{…}} |
| {{Không}} | — | {{…}} |
