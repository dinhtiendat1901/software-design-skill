# Bước 4 — Hợp đồng giao diện (Mục 3)

> Dữ liệu: [04-data.md](04-data.md) · Luồng: [04-flows.md](04-flows.md) · Mã lỗi: [04-errors.md](04-errors.md) · Kiến trúc: [03-architecture.md](03-architecture.md) · Trạng thái: [README](README.md)

Ký pháp kiểu TypeScript trung lập, không phải code thật. Tiền là chuỗi thập phân (JSON) hay `Decimal`
(cổng module); định danh là chuỗi UUID; thời điểm là chuỗi ISO-8601 UTC; trạng thái là chuỗi in hoa
khớp `CHECK` của `04-data.md`. Luật kiểm thực và mã HTTP nằm ở `04-errors.md`.

## Bảng chỉ mục hợp đồng

| Mã | Biên | Hợp đồng | Loại | Nơi cài | Kênh Bước 3 | Error Hooks |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `C-01` | 1A | `POST /api/v1/transfers` | Lệnh ghi | Online Core API (`PAYMENT`) | `OQ-02` | `VAL_MISSING_OR_INVALID_IDEMPOTENCY_KEY`, `VAL_INVALID_TRANSFER_AMOUNT`, `VAL_INVALID_ACCOUNT_OR_BENEFICIARY`, `DOM_SOURCE_ACCOUNT_NOT_OWNED`, `DOM_CUSTOMER_SUSPENDED`, `DOM_BENEFICIARY_NOT_OWNED`, `DOM_SAME_SOURCE_AND_TARGET`, `DOM_DAILY_LIMIT_EXCEEDED`, `TECH_IDEMPOTENCY_IN_PROGRESS`, `TECH_IDEMPOTENCY_MISMATCH`, `EXT_NOTIFY_UNAVAILABLE` |
| `C-02` | 1A | `POST /api/v1/transfers/{transfer_order_id}/confirm` | Lệnh ghi | Online Core API (`PAYMENT`) | `PAYMENT → LEDGER` | `VAL_MISSING_OR_INVALID_IDEMPOTENCY_KEY`, `VAL_INVALID_OTP_FORMAT`, `DOM_TRANSFER_ORDER_NOT_FOUND`, `DOM_ORDER_NOT_AWAITING_OTP`, `DOM_OTP_INVALID_OR_EXPIRED`, `DOM_ACCOUNT_NOT_ACTIVE`, `DOM_INSUFFICIENT_FUNDS`, `DOM_ORDER_NOT_FUNDS_HELD`, `TECH_IDEMPOTENCY_IN_PROGRESS`, `TECH_IDEMPOTENCY_MISMATCH`, `TECH_CONCURRENCY_CONFLICT`, `EXT_INTERBANK_REJECTED`, `EXT_INTERBANK_TIMEOUT_PENDING` |
| `C-03` | 1A | `POST /api/v1/transfers/{transfer_order_id}/cancel` | Lệnh ghi | Online Core API (`PAYMENT`) | `PAYMENT → LEDGER` | `DOM_TRANSFER_ORDER_NOT_FOUND`, `DOM_ORDER_NOT_CANCELLABLE`, `TECH_CONCURRENCY_CONFLICT` |
| `C-04` | 1A | `GET /api/v1/transfers/{transfer_order_id}` | Đọc | Online Core API (`PAYMENT`) | — | `DOM_TRANSFER_ORDER_NOT_FOUND` |
| `C-05` | 1A | `GET /api/v1/accounts/{account_id}/balance` — trả `posted_balance`, `available_balance` | Đọc | Online Core API (`LEDGER`) | — | `DOM_ACCOUNT_NOT_FOUND` |
| `C-06` | 1A | `POST /api/v1/beneficiaries` | Lệnh ghi | Online Core API (`PROFILE`) | — | `VAL_INVALID_ACCOUNT_OR_BENEFICIARY`, `DOM_DUPLICATE_BENEFICIARY` |
| `C-07` | 1A | `POST /api/v1/discrepancy-cases/{case_id}/conclusion` | Lệnh ghi | Online Core API (`RECON`) | `RECON → PAYMENT` | `VAL_INVALID_CONCLUSION`, `DOM_DISCREPANCY_CASE_NOT_FOUND`, `DOM_CONCLUSION_ALREADY_RECORDED`, `DOM_ORDER_ALREADY_CLOSED`, `DOM_HOLD_ALREADY_SETTLED` |
| `C-08` | 1B | `InterbankTransferPort` | Cổng đối tác | Online Core API (`PAYMENT`) | `PAYMENT → Mạng Liên ngân hàng` | `EXT_INTERBANK_REJECTED`, `EXT_INTERBANK_TIMEOUT_PENDING` |
| `C-09` | 1B | `NotificationPort` | Cổng đối tác | Online Core API (`PAYMENT`) | `PAYMENT → Cổng Thông báo (SMS/Push)` | `EXT_NOTIFY_UNAVAILABLE` |
| `C-10` | 1B | `SettlementReportPort` | Cổng đối tác | Background Worker (`RECON`) | `RECON → Mạng Liên ngân hàng` | `EXT_SETTLEMENT_REPORT_NOT_READY` |
| `C-11` | 2 | `LedgerModuleFacade` | Cổng module | Online Core API (`LEDGER`) | `PAYMENT → LEDGER` | `DOM_ACCOUNT_NOT_ACTIVE`, `DOM_INSUFFICIENT_FUNDS`, `DOM_HOLD_PENDING_RECON`, `DOM_HOLD_ALREADY_SETTLED`, `DOM_LEDGER_ENTRY_IMMUTABLE` |
| `C-12` | 2 | `ProfileModuleFacade` | Cổng module | Online Core API (`PROFILE`) | `PAYMENT → PROFILE` | `DOM_CUSTOMER_SUSPENDED`, `DOM_BENEFICIARY_NOT_OWNED` |
| `C-13` | 2 | `PaymentModuleFacade` | Cổng module | Online Core API (`PAYMENT`) | `RECON → PAYMENT` | `DOM_ORDER_ALREADY_CLOSED` |
| `C-14` | 3 | `payment.transfer_order.sent` | Sự kiện | `PAYMENT` → `RECON` | `RECON → PAYMENT` | Không |
| `C-15` | 3 | `ledger.entry.posted` | Sự kiện | `LEDGER` → `RECON` | `RECON → LEDGER` | Không |
| `C-16` | 3 | `ledger.hold.expired` | Sự kiện | `LEDGER` → `RECON` | `RECON → LEDGER` | Không |
| `C-17` | 2 | `ReconEventHandler.receive` — bộ nhận sự kiện của `RECON`, đăng ký với bộ chuyển Outbox | Cổng module | Online Core API, Background Worker (`RECON`) | `RECON → PAYMENT`, `RECON → LEDGER` | Không |

## Biên 1A — API vào

```typescript
// [C-01] POST /api/v1/transfers — tạo lệnh, gửi OTP
// Header bắt buộc: Authorization: Bearer <token>, Idempotency-Key: <uuid>; X-Trace-Id nếu có
interface CreateTransferRequest {
  source_account_id: string;      // uuid, phải thuộc khách đang gọi
  beneficiary_id?: string;        // uuid; có thì lấy số tài khoản đích từ danh bạ
  target_account_number?: string; // bắt buộc khi không có beneficiary_id, varchar(34)
  target_bank_code?: string;      // bắt buộc khi không có beneficiary_id, varchar(11)
  amount: string;                 // chuỗi thập phân -> numeric(19,4)
  currency: string;               // ISO-4217, 3 ký tự
}
interface CreateTransferResponse {  // 201
  transfer_order_id: string;
  order_ref: string;
  status: "AWAITING_OTP";
  otp_expires_at: string;         // ISO-8601 UTC
}

// [C-02] POST /api/v1/transfers/{transfer_order_id}/confirm — xác nhận OTP, phong tỏa, gửi lệnh
// Header bắt buộc: Authorization, Idempotency-Key
interface ConfirmTransferRequest {
  otp: string;                    // 6 chữ số
}
interface ConfirmTransferResponse {
  transfer_order_id: string;
  status: "COMPLETED" | "SENT";   // 200 COMPLETED: đã chốt; 202 SENT: đối tác chưa trả lời, chờ đối soát
  posted_at?: string;             // khi COMPLETED
}

// [C-03] POST /api/v1/transfers/{transfer_order_id}/cancel — chỉ khi AWAITING_OTP hay FUNDS_HELD
// Không Idempotency-Key: hủy lần hai gặp trạng thái CANCELLED, trả DOM_ORDER_NOT_CANCELLABLE, không ghi gì thêm
interface CancelTransferResponse {
  transfer_order_id: string;
  status: "CANCELLED";
}

// [C-04] GET /api/v1/transfers/{transfer_order_id} — xem một lệnh; lệnh của khách khác trả như không có
interface TransferOrderView {
  transfer_order_id: string;
  order_ref: string;
  source_account_id: string;
  target_account_number: string;
  target_bank_code: string;
  amount: string;                 // chuỗi thập phân
  currency: string;
  status: "AWAITING_OTP" | "FUNDS_HELD" | "SENT" | "COMPLETED" | "FAILED" | "CANCELLED";
  created_at: string;             // ISO-8601 UTC
}

// [C-05] GET /api/v1/accounts/{account_id}/balance — tài khoản của khách khác trả như không có
interface AccountBalanceView {
  account_id: string;
  currency: string;
  posted_balance: string;         // chuỗi thập phân
  available_balance: string;      // AVAILABLE_BALANCE, chuỗi thập phân
  as_of: string;                  // ISO-8601 UTC
}

// [C-06] POST /api/v1/beneficiaries — thêm mục danh bạ
// Không Idempotency-Key: UK (customer_id, target_account_number, target_bank_code) chặn bản ghi trùng
interface CreateBeneficiaryRequest {
  target_account_number: string;  // varchar(34)
  target_bank_code: string;       // varchar(11)
  display_alias?: string;         // varchar(60)
}
interface CreateBeneficiaryResponse {
  beneficiary_id: string;
}

// [C-07] POST /api/v1/discrepancy-cases/{case_id}/conclusion — chỉ RECONCILIATION_OFFICER
// Không Idempotency-Key: kết luận chỉ ghi một lần, lần sau trả DOM_CONCLUSION_ALREADY_RECORDED
interface RecordConclusionRequest {
  outcome: "CONFIRMED_COMPLETED" | "CONFIRMED_FAILED";
  resolution_note: string;        // 1–2000 ký tự
}
interface RecordConclusionResponse {
  case_id: string;
  status: "CONFIRMED_COMPLETED" | "CONFIRMED_FAILED";
}
```

## Biên 1B — Cổng gọi đối tác

```typescript
// [C-08] InterbankTransferPort — bọc Mạng Liên ngân hàng (HTTPS/mTLS); Adapter lo định dạng của đối tác
interface InterbankTransferPort {
  dispatchTransfer(cmd: {
    transfer_order_id: string;    // dùng làm khóa chống trùng phía đối tác
    amount: Decimal;
    currency: string;
    target_bank_code: string;
    target_account_number: string;
  }): InterbankDispatchOutcome;
}
type InterbankDispatchOutcome =
  | { kind: "ACK_SETTLED"; partner_ref: string; settled_at: Instant }
  | { kind: "NACK_REJECTED"; partner_error_code: string; reason: string }
  | { kind: "UNKNOWN_TIMEOUT"; elapsed_ms: number };

// [C-09] NotificationPort — bọc Cổng Thông báo (SMS/Push)
interface NotificationPort {
  sendOtp(cmd: { customer_id: string; transfer_order_id: string; otp: string }): NotifyOutcome;
}
type NotifyOutcome =
  | { kind: "ACK_DELIVERED"; partner_ref: string }
  | { kind: "NACK_REJECTED"; reason: string }
  | { kind: "UNKNOWN_TIMEOUT"; elapsed_ms: number };

// [C-10] SettlementReportPort — tệp quyết toán ngày qua SFTP (ADR-05); Adapter đọc tệp CSV
interface SettlementReportPort {
  fetchDailyReport(business_date: string): SettlementReportOutcome;   // YYYY-MM-DD
}
type SettlementReportOutcome =
  | { kind: "ACK_REPORT"; lines: { partner_ref: string; transfer_order_id?: string; amount: Decimal; partner_status: "SETTLED" | "REJECTED" }[] }
  | { kind: "NACK_NOT_READY" }
  | { kind: "UNKNOWN_TIMEOUT"; elapsed_ms: number };
```

## Biên 2 — Cổng module

```typescript
// [C-11] LedgerModuleFacade — Value DTO; mỗi lần gọi tự mở và đóng một giao dịch ngắn trong schema ledger
// Không có hàm sửa hay xóa bút toán: sai sót sửa bằng bút toán đảo chiều (DOM_LEDGER_ENTRY_IMMUTABLE)
interface LedgerModuleFacade {
  getAccountSummary(account_id: UUID): { customer_id: UUID; currency: string; status: "ACTIVE" | "FROZEN" | "CLOSED" };
  placeBalanceHold(cmd: { account_id: UUID; transfer_order_id: UUID; amount: Decimal; currency: string }): { hold_id: UUID; expires_at: Instant };
  settleBalanceHold(cmd: { hold_id: UUID; transfer_order_id: UUID }): { entry_id: UUID; posted_at: Instant };
  releaseBalanceHold(cmd: { hold_id: UUID; reason: string }): void;   // từ chối nếu EXPIRED_PENDING_RECON mà chưa có kết luận; đã RELEASED thì không làm gì
  findHoldByOrder(transfer_order_id: UUID): { hold_id: UUID; status: "HELD" | "SETTLED" | "RELEASED" | "EXPIRED_PENDING_RECON" } | null;   // chỉ đọc, cho Luồng 5, 7, 8
}

// [C-12] ProfileModuleFacade — chỉ đọc, giao dịch ngắn trong schema profile
interface ProfileModuleFacade {
  getTransferProfile(cmd: { customer_id: UUID; beneficiary_id?: UUID }): {
    status: "ACTIVE" | "SUSPENDED";
    daily_limit: Decimal;
    beneficiary?: { target_account_number: string; target_bank_code: string };
  };
}

// [C-13] PaymentModuleFacade — vùng RECON gửi kết luận đối soát; giao dịch ngắn trong schema payment
interface PaymentModuleFacade {
  applyReconConclusion(cmd: { transfer_order_id: UUID; outcome: "CONFIRMED_COMPLETED" | "CONFIRMED_FAILED" }): { hold_id: UUID };   // lệnh đã đóng: DOM_ORDER_ALREADY_CLOSED kèm order_status
}

// [C-17] ReconEventHandler — bộ chuyển Outbox giao sự kiện trong tiến trình; lọc trùng theo deduplication_key
interface ReconEventHandler {
  receive(event: OutboxEnvelope): "STORED" | "DUPLICATE";
}
```

## Biên 3 — Sự kiện Outbox

```json
{
  "_comment": "[C-14] payment.transfer_order.sent — RECON lọc trùng theo deduplication_key",
  "event_id": "0193e4a0-7b2c-7110-8a1f-4c9b0d12e345",
  "event_type": "payment.transfer_order.sent",
  "schema_version": "v1",
  "occurred_at": "2026-12-20T04:05:12Z",
  "producer_module": "payment",
  "partition_key": "0193e49f-9988-7000-8111-665544332211",
  "deduplication_key": "0193e4a0-7b2c-7110-8a1f-4c9b0d12e345",
  "payload": {
    "transfer_order_id": "0193e49f-9988-7000-8111-665544332211",
    "business_date": "2026-12-20",
    "amount": "1500000.0000",
    "currency": "VND",
    "target_bank_code": "VCBVVNVX",
    "sent_at": "2026-12-20T04:05:12Z"
  }
}
```

```json
{
  "_comment": "[C-15] ledger.entry.posted — RECON lọc trùng theo deduplication_key",
  "event_id": "0193e4a1-0000-7000-8000-000000000001",
  "event_type": "ledger.entry.posted",
  "schema_version": "v1",
  "occurred_at": "2026-12-20T04:05:13Z",
  "producer_module": "ledger",
  "partition_key": "0193e490-1122-7000-9000-abcdef123456",
  "deduplication_key": "0193e4a1-0000-7000-8000-000000000001",
  "payload": {
    "entry_id": "0193e4a0-7b10-7000-8000-112233445566",
    "account_id": "0193e490-1122-7000-9000-abcdef123456",
    "transfer_order_id": "0193e49f-9988-7000-8111-665544332211",
    "direction": "DEBIT",
    "amount": "1500000.0000",
    "currency": "VND",
    "posted_at": "2026-12-20T04:05:13Z"
  }
}
```

```json
{
  "_comment": "[C-16] ledger.hold.expired — RECON mở hồ sơ NO_RESULT nếu lệnh chưa có kết quả",
  "event_id": "0193e4b0-0000-7000-8000-000000000002",
  "event_type": "ledger.hold.expired",
  "schema_version": "v1",
  "occurred_at": "2026-12-20T04:35:12Z",
  "producer_module": "ledger",
  "partition_key": "0193e490-1122-7000-9000-abcdef123456",
  "deduplication_key": "0193e4b0-0000-7000-8000-000000000002",
  "payload": {
    "hold_id": "0193e4a0-7b11-7000-8000-223344556677",
    "transfer_order_id": "0193e49f-9988-7000-8111-665544332211",
    "held_amount": "1500000.0000",
    "currency": "VND",
    "expired_at": "2026-12-20T04:35:12Z"
  }
}
```
