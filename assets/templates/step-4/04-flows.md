# Bước 4 — Luồng tuần tự kỹ thuật (Mục 4)

> Dữ liệu: [04-data.md](04-data.md) · Hợp đồng: [04-contracts.md](04-contracts.md) · Mã lỗi: [04-errors.md](04-errors.md) · Trạng thái: [README](README.md)

Chỉ vẽ: (a) luồng ghi nhạy cảm, bảo vệ bất biến nhiều dòng; (b) luồng nhiều schema, nhiều container hay
gọi hệ thống ngoài; (c) luồng Worker. Mỗi giao dịch ngắn một khung `rect`; không gọi `*Port` trong khung.

## Kiểm soát đồng thời

| Bài toán | Cơ chế | Luồng | Bảng & cột |
| :--- | :--- | :--- | :--- |
| {{Nhiều luồng cùng trừ trên một chủ thể (INV-…)}} | {{Khóa bi quan FOR UPDATE / Khóa lạc quan version / SKIP LOCKED / UK / Bảng chiếm chỗ}} | {{Luồng N}} | {{`schema.bảng` FOR UPDATE / `schema.bảng.version`}} |

## Tham số kỹ thuật chung

<!-- Tham số không thuộc luồng nào (nhịp làm mới màn hình, giới hạn tần suất). Không có thì thay bảng
bằng một dòng "Không có." -->

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `{{SCREEN_REFRESH_INTERVAL}}` | Tham số kỹ thuật | {{Màn … tự làm mới mỗi … giây}} | {{ADR-xx / —}} |

## Luồng 1 — {{Tên luồng}}

Mục đích: {{(a) / (b) / (c)}}; bảo vệ {{INV-…}}; hợp đồng {{C-01, C-02}}.

```mermaid
sequenceDiagram
    autonumber
    %% Thay OrderHandler, OrderUseCase… bằng tên thật; hậu tố: Handler, UseCase, Facade, Repo, Port, Poller.
    %% Nên 4–6 cột. Mọi Repo trong một khung rect thuộc schema ghi ở dòng TX.
    participant H as OrderHandler
    participant U as OrderUseCase
    participant R as OrderRepo (schema_a)
    participant P as PartnerPort
    H->>U: {{command(key, dto)}}
    rect rgb(235, 245, 255)
        Note over U,R: TX 1 (schema_a) — {{chống trùng, giữ chỗ}}
        U->>R: {{insertIdempotencyRecord(IN_PROGRESS)}}
        U->>R: {{insert…(HELD)}}
    end
    Note over U,P: Ngoài giao dịch — không giữ khóa khi gọi mạng
    U->>P: {{dispatch(…)}}
    alt {{ACK_…}}
        U-->>H: {{200 COMPLETED}}
    else {{UNKNOWN_TIMEOUT}}
        U-->>H: {{202 EXT_…_TIMEOUT_PENDING (YES_SAME_KEY)}}
    end
```

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `{{PARTNER_TIMEOUT}}` | {{Tham số kỹ thuật / Lệnh / Sự kiện}} | {{Chờ phản hồi đối tác tối đa … giây}} | {{TÊN_TẦNG_2 / —}} |
