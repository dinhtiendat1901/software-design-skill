# Bước 4 — Dữ liệu vật lý (Mục 2)

> Hợp đồng: [04-contracts.md](04-contracts.md) · Luồng: [04-flows.md](04-flows.md) · Mã lỗi: [04-errors.md](04-errors.md) · Quyết định: [adr.md](adr.md) · Trạng thái: [README](README.md)

## Quy ước vật lý chung (4.1)

<!-- Dựng theo khuyến nghị ngay khi vào bước; quy ước chưa chốt gắn [Giả định] rồi hỏi một câu xác nhận.
Khóa chính khuyến nghị: PostgreSQL, SQL Server → UUIDv7; MySQL, MariaDB → bigint tự tăng.
Có yêu cầu giữ dữ liệu nghiệp vụ (chứng từ, nhật ký) thì thêm dòng "Hạn giữ dữ liệu nghiệp vụ". -->

| Quy ước | Giá trị đã chốt | ADR |
| :--- | :--- | :--- |
| Hệ quản trị | {{theo ADR của Bước 3}} | {{ADR-xx}} |
| Khóa chính | {{UUIDv7 sinh ở ứng dụng / bigint tự tăng}} | {{ADR-xx / —}} |
| Tiền | {{numeric(19,4) / bigint theo đơn vị nhỏ nhất}} | {{ADR-xx / —}} |
| Thời điểm | {{timestamptz (PostgreSQL) / datetime_3 (MySQL), lưu UTC}} | — |
| Múi giờ nghiệp vụ | {{Giờ Việt Nam (UTC+7): mốc ngày, đợt nhắc của luật Bước 2 tính theo múi này}} | — |
| Hạn dọn bảng Nhóm 3 mặc định | {{chống trùng 48 giờ; Outbox đã gửi 7 ngày}} | {{ADR-xx / —}} |

## Schema `{{schema}}` — erDiagram Chặng 3

```mermaid
erDiagram
    %% Mỗi schema của bảng Cư trú một khối như thế này. Thay parent_items, child_items… bằng tên thật.
    %% Bảng snake_case số nhiều; chú thích cột PK mở đầu "Nhóm 1: ENTITY", "Nhóm 2: ENTITY" hay "Nhóm 3: MẦM".
    %% Hộp _REF của Chặng 2 thành cột thường "Ref: schema.bảng (No FK)". Kiểu không ngoặc: numeric_19_4, varchar_32.
    %% Kiểu theo hệ quản trị (MySQL: bigint, decimal_19_4, datetime_3, json). Chú thích cột ngắn, khoảng 40 ký tự.
    parent_items ||--o{ child_items : "parent_id (FK)"

    parent_items {
        uuid parent_id PK "Nhóm 1: {{ENTITY_A}}"
        uuid other_id "NOT NULL, Ref: {{schema_khac}}.{{bang}} (No FK)"
        varchar_32 status "NOT NULL, CHECK IN ({{VALUE_A, VALUE_B}})"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    child_items {
        uuid child_id PK "Nhóm 2: {{ENTITY_B}}"
        uuid parent_id FK "NOT NULL"
        numeric_19_4 amount "NOT NULL, CHECK > 0"
        timestamptz created_at "NOT NULL"
    }
    outbox_events {
        uuid event_id PK "Nhóm 3: OUTBOX_EVENT"
        varchar_32 aggregate_type "NOT NULL"
        uuid aggregate_id "NOT NULL"
        varchar_64 event_type "NOT NULL"
        jsonb payload "NOT NULL"
        varchar_16 status "NOT NULL, CHECK IN (PENDING, PUBLISHED, FAILED)"
        int retry_count "NOT NULL, DEFAULT 0"
        timestamptz next_retry_at "NULL"
        timestamptz created_at "NOT NULL"
    }
```

## Bảo vệ bất biến (4.1 → 4.3)

<!-- Mỗi INV-* của Bước 2 một dòng. Ràng buộc một dòng / chống trùng: DDL ở 4.1.
Ràng buộc cộng gộp nhiều dòng hay đối chiếu hai bảng: chuyển sang 4.3, ghi luồng bảo vệ.
Chuyển trạng thái một dòng: UPDATE … WHERE status = … trong lệnh ghi, Ở đâu trỏ 04-contracts.md: C-xx.
Lúc 4.1 chưa có luồng thì ghi tên ngắn (04-flows.md: Luồng giữ chỗ); 4.3 đổi thành số.
Mỗi INV-* có một mã DOM_* ở 04-errors.md; vi phạm không làm lời gọi nào bị từ chối thì ghi thêm
"— không mã lỗi: <lý do>" (chỉ code sai mới vi phạm / hệ quả là thông báo / bản tin trùng bỏ qua êm). -->

| Mã luật | Cách bảo vệ | Ở đâu |
| :--- | :--- | :--- |
| `{{INV-VUNG-01}}` | {{CHECK amount > 0 / Khóa dòng FOR UPDATE trong giao dịch ngắn}} | {{04-data.md: schema.bảng / 04-flows.md: Luồng N}} |

## Chỉ mục vật lý (Mục 2B — chốt ở 4.3)

| Bảng | Chỉ mục & cột / điều kiện | Loại | Truy vấn nguồn |
| :--- | :--- | :--- | :--- |
| `{{schema.bảng}}` | {{idx_… (cột) WHERE …}} | {{Một phần / Tổ hợp / B-Tree}} | {{04-flows.md Luồng N: bước …}} |

## Bảng Nhóm 3: định nghĩa & vòng đời (Mục 2B)

| Bảng Nhóm 3 | Định nghĩa | Hạn dọn (Retention) | Cách dọn |
| :--- | :--- | :--- | :--- |
| `{{schema}}.outbox_events` | {{Hàng đợi Transactional Outbox của vùng …}} | {{Xóa bản ghi PUBLISHED sau 7 ngày}} | {{…CleanupPoller xóa theo lô}} |
