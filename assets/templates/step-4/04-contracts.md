# Bước 4 — Hợp đồng giao diện (Mục 3)

> Dữ liệu: [04-data.md](04-data.md) · Luồng: [04-flows.md](04-flows.md) · Mã lỗi: [04-errors.md](04-errors.md) · Kiến trúc: [03-architecture.md](03-architecture.md) · Trạng thái: [README](README.md)

Ký pháp kiểu TypeScript trung lập, không phải code thật. Tiền là chuỗi thập phân (JSON) hay `Decimal`
(cổng module); định danh là chuỗi; thời điểm là chuỗi ISO-8601 UTC; trạng thái là chuỗi in hoa khớp
`CHECK` của `04-data.md`. Luật kiểm thực và mã HTTP nằm ở `04-errors.md`.

## Bảng chỉ mục hợp đồng

| Mã | Biên | Hợp đồng | Loại | Nơi cài | Kênh Bước 3 | Error Hooks |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `C-01` | 1A | `{{POST /api/v1/…}}` | Lệnh ghi | {{Container (module MÃ_VÙNG)}} | {{`OQ-xx` / `NGUỒN → ĐÍCH`}} | {{VAL_…, DOM_…}} |
| `C-02` | 1B | `{{Partner}}Port` | Cổng đối tác | {{Container}} | {{`MÃ_VÙNG → Hệ thống ngoài`}} | {{EXT_…}} |
| `C-03` | 2 | `{{Vung}}ModuleFacade` | Cổng module | {{Container (module MÃ_VÙNG)}} | {{`NGUỒN → ĐÍCH`}} | {{DOM_…}} |
| `C-04` | 3 | `{{module.entity.verb}}` | Sự kiện | {{Container (module MÃ_VÙNG)}} | {{`NGUỒN → ĐÍCH`}} | Không |

## Biên 1A — API vào

```typescript
// [C-01] POST /api/v1/{{…}}
// Header bắt buộc: Authorization, Idempotency-Key, X-Trace-Id (nếu có)
interface {{Command}}Request {
  {{field}}: string;            // {{uuid / chuỗi thập phân → numeric(19,4)}}
}
interface {{Command}}Response {
  {{id_field}}: string;         // uuid
  status: "{{COMPLETED}}" | "{{PROCESSING_PENDING_RECON}}";  // 200 đã chốt / 202 đang chờ đối soát
}
// Error Hooks: {{VAL_…, DOM_…, TECH_…, EXT_…}}
```

## Biên 1B — Cổng gọi đối tác

```typescript
// [C-02] {{Partner}}Port — bọc {{Hệ thống ngoài}}; Adapter lo định dạng của đối tác
interface {{Partner}}Port {
  {{dispatch}}(cmd: { {{field}}: string; amount: Decimal }): {{Partner}}Outcome;
}
type {{Partner}}Outcome =
  | { kind: "ACK_{{…}}"; partner_ref: string }
  | { kind: "NACK_{{…}}"; partner_error_code: string; reason: string }
  | { kind: "UNKNOWN_TIMEOUT"; elapsed_ms: number };
```

## Biên 2 — Cổng module

```typescript
// [C-03] {{Vung}}ModuleFacade — chỉ Value DTO; mỗi lần gọi tự mở và đóng một giao dịch ngắn trong schema {{schema}}
interface {{Vung}}ModuleFacade {
  {{action}}(cmd: { {{field}}: UUID; amount: Decimal }): { {{result}}: UUID };
}
```

## Biên 3 — Sự kiện Outbox

```json
{
  "_comment": "[C-04] {{module.entity.verb}} — phía nhận lọc trùng theo deduplication_key",
  "event_id": "{{uuid}}",
  "event_type": "{{module.entity.verb}}",
  "schema_version": "v1",
  "occurred_at": "{{2026-01-01T00:00:00Z}}",
  "producer_module": "{{module}}",
  "partition_key": "{{id của chủ thể}}",
  "deduplication_key": "{{event_id}}",
  "payload": {}
}
```
