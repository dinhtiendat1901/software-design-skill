# Bước 4 — Dữ liệu vật lý (Mục 2)

> Hợp đồng: [04-contracts.md](04-contracts.md) · Luồng: [04-flows.md](04-flows.md) · Mã lỗi: [04-errors.md](04-errors.md) · Quyết định: [adr.md](adr.md) · Trạng thái: [README](README.md)

## Quy ước vật lý chung (4.1)

| Quy ước | Giá trị đã chốt | ADR |
| :--- | :--- | :--- |
| Hệ quản trị | PostgreSQL, một cụm, mỗi vùng một schema | `ADR-02` |
| Khóa chính | UUIDv7 sinh ở tầng ứng dụng | `ADR-06` |
| Tiền | `numeric(19,4)` kèm `currency` | `ADR-07` |
| Thời điểm | `timestamptz`, lưu UTC | — |
| Múi giờ nghiệp vụ | Giờ Việt Nam (UTC+7): ngày nghiệp vụ, hạn mức ngày, mốc `CUTOFF_WINDOW` tính theo múi này | — |
| Hạn dọn bảng Nhóm 3 mặc định | Chống trùng 48 giờ sau hết hạn; Outbox đã gửi 7 ngày; nhật ký gọi ngoài 180 ngày | — |

## Schema `payment` — erDiagram Chặng 3

```mermaid
erDiagram
    transfer_orders ||--o{ external_call_logs : "transfer_order_id (FK)"

    transfer_orders {
        uuid transfer_order_id PK "Nhóm 1: TRANSFER_ORDER"
        varchar_20 order_ref UK "NOT NULL, mã lệnh hiển thị cho khách"
        uuid customer_id "NOT NULL, Ref: profile.customers (No FK)"
        uuid source_account_id "NOT NULL, Ref: ledger.accounts (No FK)"
        uuid beneficiary_id "NULL, Ref: profile.beneficiaries (No FK)"
        varchar_34 target_account_number "NOT NULL"
        varchar_11 target_bank_code "NOT NULL"
        numeric_19_4 transfer_amount "NOT NULL, CHECK > 0"
        varchar_3 currency "NOT NULL"
        varchar_16 status "NOT NULL, CHECK IN (AWAITING_OTP, FUNDS_HELD, SENT, COMPLETED, FAILED, CANCELLED)"
        varchar_64 otp_hash "NOT NULL, băm mã OTP, không lưu mã gốc"
        timestamptz otp_expires_at "NOT NULL, requested_at + OTP_WINDOW"
        uuid hold_id "NULL, Ref: ledger.balance_holds (No FK)"
        varchar_64 partner_ref "NULL, mã tham chiếu của Mạng Liên ngân hàng"
        timestamptz requested_at "NOT NULL"
        int version "NOT NULL, DEFAULT 1"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    external_call_logs {
        uuid call_id PK "Nhóm 3: EXTERNAL_CALL_LOG, chỉ ghi thêm"
        uuid transfer_order_id FK "NOT NULL"
        varchar_16 partner "NOT NULL, CHECK IN (INTERBANK, NOTIFY)"
        varchar_32 operation "NOT NULL"
        varchar_16 outcome "NOT NULL, CHECK IN (ACK, NACK, TIMEOUT)"
        varchar_64 partner_ref "NULL"
        int elapsed_ms "NOT NULL"
        timestamptz called_at "NOT NULL"
    }
```

## Schema `payment` — bảng Nhóm 3

Tách khỏi sơ đồ trên cho dễ đọc; khóa ngoại ghi ở chú thích cột.

```mermaid
erDiagram
    idempotency_records {
        uuid record_id PK "Nhóm 3: IDEMPOTENCY_RECORD"
        uuid customer_id "NOT NULL"
        varchar_64 idempotency_key UK "NOT NULL, UK (customer_id, idempotency_key)"
        varchar_64 request_hash "NOT NULL, băm nội dung request"
        uuid transfer_order_id FK "NULL, FK → transfer_orders, lệnh đang xác nhận"
        varchar_16 status "NOT NULL, CHECK IN (IN_PROGRESS, COMPLETED, FAILED)"
        int response_code "NULL"
        jsonb response_body "NULL, kết quả trả lại khi gửi trùng"
        timestamptz expires_at "NOT NULL"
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
        timestamptz next_retry_at "NULL, hạn thuê lô và lần thử sau"
        timestamptz created_at "NOT NULL"
    }
```

## Schema `ledger` — erDiagram Chặng 3

```mermaid
erDiagram
    accounts ||--o{ balance_holds : "account_id (FK)"
    accounts ||--o{ ledger_entries : "account_id (FK)"
    balance_holds |o--o| ledger_entries : "hold_id (FK)"

    accounts {
        uuid account_id PK "Nhóm 1: ACCOUNT"
        varchar_20 account_number UK "NOT NULL"
        uuid customer_id "NOT NULL, Ref: profile.customers (No FK)"
        varchar_3 currency "NOT NULL"
        numeric_19_4 posted_balance "NOT NULL, DEFAULT 0, CHECK >= 0"
        varchar_16 status "NOT NULL, CHECK IN (ACTIVE, FROZEN, CLOSED)"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    balance_holds {
        uuid hold_id PK "Nhóm 2: BALANCE_HOLD"
        uuid account_id FK "NOT NULL"
        uuid transfer_order_id UK "NOT NULL, Ref: payment.transfer_orders (No FK)"
        numeric_19_4 held_amount "NOT NULL, CHECK > 0"
        varchar_24 status "NOT NULL, CHECK IN (HELD, SETTLED, RELEASED, EXPIRED_PENDING_RECON)"
        timestamptz expires_at "NOT NULL, created_at + HOLD_TTL"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    ledger_entries {
        uuid entry_id PK "Nhóm 1: LEDGER_ENTRY, chỉ ghi thêm"
        uuid account_id FK "NOT NULL"
        uuid hold_id FK "NULL, UK"
        varchar_8 direction "NOT NULL, CHECK IN (DEBIT, CREDIT)"
        numeric_19_4 amount "NOT NULL, CHECK > 0"
        timestamptz posted_at "NOT NULL"
    }
    outbox_events {
        uuid event_id PK "Nhóm 3: OUTBOX_EVENT"
        varchar_32 aggregate_type "NOT NULL"
        uuid aggregate_id "NOT NULL"
        varchar_64 event_type "NOT NULL"
        jsonb payload "NOT NULL"
        varchar_16 status "NOT NULL, CHECK IN (PENDING, PUBLISHED, FAILED)"
        int retry_count "NOT NULL, DEFAULT 0"
        timestamptz next_retry_at "NULL, hạn thuê lô và lần thử sau"
        timestamptz created_at "NOT NULL"
    }
```

## Schema `profile` — erDiagram Chặng 3

```mermaid
erDiagram
    customers ||--o{ beneficiaries : "customer_id (FK)"

    customers {
        uuid customer_id PK "Nhóm 1: CUSTOMER"
        varchar_20 customer_code UK "NOT NULL, mã khách hàng nghiệp vụ"
        varchar_120 full_name "NOT NULL"
        numeric_19_4 daily_limit "NOT NULL, CHECK >= 0, DAILY_LIMIT đang áp dụng"
        varchar_16 status "NOT NULL, CHECK IN (ACTIVE, SUSPENDED)"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    beneficiaries {
        uuid beneficiary_id PK "Nhóm 1: BENEFICIARY"
        uuid customer_id FK "NOT NULL"
        varchar_34 target_account_number UK "NOT NULL, UK (customer_id, target_account_number, target_bank_code)"
        varchar_11 target_bank_code "NOT NULL"
        varchar_60 display_alias "NULL"
        int version "NOT NULL, DEFAULT 1"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
```

## Schema `recon` — erDiagram Chặng 3

```mermaid
erDiagram
    recon_batches ||--o{ discrepancy_cases : "batch_id (FK)"
    recon_batches ||--o{ settlement_lines : "batch_id (FK)"

    recon_batches {
        uuid batch_id PK "Nhóm 1: RECON_BATCH"
        date business_date UK "NOT NULL"
        timestamptz cutoff_at "NOT NULL, mốc CUTOFF_WINDOW của ngày"
        varchar_16 status "NOT NULL, CHECK IN (OPEN, MATCHING, CLOSED)"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    discrepancy_cases {
        uuid case_id PK "Nhóm 2: DISCREPANCY_CASE"
        uuid batch_id FK "NOT NULL"
        uuid transfer_order_id "NOT NULL, Ref: payment.transfer_orders (No FK)"
        varchar_24 discrepancy_type "NOT NULL, CHECK IN (MISSING_AT_PARTNER, MISSING_IN_LEDGER, AMOUNT_MISMATCH, NO_RESULT)"
        text resolution_note "NULL, ghi một lần"
        varchar_64 resolved_by "NULL"
        timestamptz applied_at "NULL, lúc xử lý xong lệnh, khoản giữ"
        varchar_24 status "NOT NULL, CHECK IN (OPEN, ESCALATED, CONFIRMED_COMPLETED, CONFIRMED_FAILED)"
        timestamptz created_at "NOT NULL"
        timestamptz updated_at "NOT NULL"
    }
    settlement_lines {
        uuid line_id PK "Nhóm 3: SETTLEMENT_LINE, chỉ ghi thêm"
        uuid batch_id FK "NOT NULL"
        varchar_64 partner_ref "NOT NULL"
        uuid transfer_order_id "NULL, Ref: payment.transfer_orders (No FK)"
        numeric_19_4 amount "NOT NULL"
        varchar_16 partner_status "NOT NULL, CHECK IN (SETTLED, REJECTED)"
        timestamptz loaded_at "NOT NULL"
    }
```

## Schema `recon` — bảng Nhóm 3

Bảng Nhóm 3 không có quan hệ, tách khỏi sơ đồ trên cho dễ đọc.

```mermaid
erDiagram
    received_events {
        uuid event_id PK "Nhóm 3: RECEIVED_EVENT, trùng event_id của bên phát"
        varchar_64 event_type "NOT NULL"
        date business_date "NOT NULL"
        jsonb payload "NOT NULL"
        timestamptz received_at "NOT NULL"
    }
```

## Bảo vệ bất biến (4.1 → 4.3)

| Mã luật | Cách bảo vệ | Ở đâu |
| :--- | :--- | :--- |
| `INV-LEDGER-01` | `CHECK posted_balance >= 0`; khóa dòng `accounts` `FOR UPDATE`, cộng khoản giữ hiệu lực trong giao dịch ngắn | 04-flows.md: Luồng 2 |
| `INV-LEDGER-02` | Tổng khoản giữ tính cả `EXPIRED_PENDING_RECON`; Worker quét hết hạn và bộ quét lệnh dở dang không giải tỏa | 04-flows.md: Luồng 2, Luồng 3, Luồng 7 |
| `INV-LEDGER-03` | Bảng chỉ ghi thêm: không `updated_at`; quyền DB của ứng dụng trên bảng chỉ `INSERT`, `SELECT` | 04-data.md: ledger.ledger_entries |
| `INV-LEDGER-04` | `UK ledger_entries.hold_id`; chốt khoản giữ và ghi bút toán trong một giao dịch | 04-flows.md: Luồng 2, Luồng 5, Luồng 7, Luồng 8 |
| `INV-LEDGER-05` | Kiểm `accounts.status = ACTIVE` sau khi khóa dòng | 04-flows.md: Luồng 2 |
| `INV-PAYMENT-01` | Khóa tư vấn theo `customer_id` trong giao dịch tạo lệnh, cộng `DAILY_SPENT` rồi so `daily_limit` | 04-flows.md: Luồng 1 |
| `INV-PAYMENT-02` | Cập nhật có điều kiện `status = FUNDS_HELD` và `version` trước khi gửi | 04-flows.md: Luồng 2 |
| `INV-PAYMENT-03` | Hủy chỉ khi `status IN (AWAITING_OTP, FUNDS_HELD)`, cập nhật có điều kiện theo `version` | 04-flows.md: Luồng 2 |
| `INV-PAYMENT-04` | Đóng lệnh bằng cập nhật có điều kiện `status = SENT`; lệnh đã đóng không đổi | 04-flows.md: Luồng 5, Luồng 7, Luồng 8 |
| `INV-PROFILE-01` | `FK beneficiaries.customer_id`; mọi truy vấn danh bạ lọc theo khách đang gọi | 04-data.md: profile.beneficiaries |
| `INV-PROFILE-02` | `UK (customer_id, target_account_number, target_bank_code)` | 04-data.md: profile.beneficiaries |
| `INV-RECON-01` | Gom sự kiện lệnh theo `business_date`; không đóng phiên khi còn lệnh chưa gom | 04-flows.md: Luồng 6 |
| `INV-RECON-02` | Khóa dòng phiên, đếm hồ sơ còn mở rồi mới đóng, trong một giao dịch | 04-flows.md: Luồng 6 |
| `INV-RECON-03` | Ghi kết luận bằng cập nhật có điều kiện `status IN (OPEN, ESCALATED)` | 04-flows.md: Luồng 5 |

## Chỉ mục vật lý (Mục 2B — chốt ở 4.3)

| Bảng | Chỉ mục & cột / điều kiện | Loại | Truy vấn nguồn |
| :--- | :--- | :--- | :--- |
| `payment.transfer_orders` | `idx_orders_daily_spent (customer_id, requested_at) WHERE status NOT IN ('CANCELLED', 'FAILED')` | Một phần tổ hợp | Luồng 1: cộng `DAILY_SPENT` |
| `payment.transfer_orders` | `idx_orders_otp_expiry (otp_expires_at) WHERE status = 'AWAITING_OTP'` | Một phần | Luồng 3: quét lệnh hết `OTP_WINDOW` |
| `payment.outbox_events` | `idx_pay_outbox_pending (next_retry_at, created_at) WHERE status = 'PENDING'` | Một phần tổ hợp | Luồng 4: nhận lô Outbox |
| `payment.idempotency_records` | `idx_idem_expires (expires_at)` | B-Tree | Dọn rác bảng Nhóm 3 |
| `payment.idempotency_records` | `idx_idem_stuck_confirms (created_at) WHERE status = 'IN_PROGRESS' AND transfer_order_id IS NOT NULL` | Một phần | Luồng 7: quét lệnh xác nhận dở dang |
| `payment.external_call_logs` | `idx_calls_by_order (transfer_order_id, called_at)` | Tổ hợp | Luồng 7: lần gọi đối tác cuối của lệnh |
| `ledger.balance_holds` | `idx_holds_active_by_acc (account_id) WHERE status IN ('HELD', 'EXPIRED_PENDING_RECON')` | Một phần | Luồng 2: tổng khoản giữ hiệu lực |
| `ledger.balance_holds` | `idx_holds_ttl_sweep (expires_at) WHERE status = 'HELD'` | Một phần | Luồng 3: quét khoản giữ hết `HOLD_TTL` |
| `ledger.outbox_events` | `idx_led_outbox_pending (next_retry_at, created_at) WHERE status = 'PENDING'` | Một phần tổ hợp | Luồng 4: nhận lô Outbox |
| `recon.received_events` | `idx_received_by_date (business_date, event_type)` | Tổ hợp | Luồng 6: gom sự kiện của ngày |
| `recon.discrepancy_cases` | `idx_cases_open_by_batch (batch_id) WHERE status IN ('OPEN', 'ESCALATED')` | Một phần | Luồng 6: đếm hồ sơ còn mở |
| `recon.discrepancy_cases` | `idx_cases_unapplied (updated_at) WHERE status IN ('CONFIRMED_COMPLETED', 'CONFIRMED_FAILED') AND applied_at IS NULL` | Một phần | Luồng 8: quét kết luận dở dang |

## Bảng Nhóm 3: định nghĩa & vòng đời (Mục 2B)

| Bảng Nhóm 3 | Định nghĩa | Hạn dọn (Retention) | Cách dọn |
| :--- | :--- | :--- | :--- |
| `payment.idempotency_records` | Sổ chống trùng lệnh ghi theo `Idempotency-Key` của từng khách, giữ kết quả để trả lại khi gửi trùng | Xóa 48 giờ sau `expires_at` | Bộ dọn trong Online Core API xóa theo lô |
| `payment.outbox_events` | Hàng đợi Transactional Outbox của vùng `PAYMENT` | Xóa bản ghi `PUBLISHED` sau 7 ngày; `FAILED` giữ tới khi xử lý tay | Bộ dọn xóa theo lô |
| `payment.external_call_logs` | Nhật ký mỗi lần gọi Mạng Liên ngân hàng và Cổng Thông báo, phục vụ tra soát | Giữ 180 ngày | Cắt phân vùng theo tháng |
| `ledger.outbox_events` | Hàng đợi Transactional Outbox của vùng `LEDGER` | Như `payment.outbox_events` | Bộ dọn xóa theo lô |
| `recon.received_events` | Sổ nhận sự kiện từ `PAYMENT`, `LEDGER`: lọc trùng theo `event_id`, giữ dữ liệu kỳ để đối soát (`ADR-08`) | Xóa khi phiên của ngày đã `CLOSED` quá 35 ngày | Bộ dọn của Background Worker |
| `recon.settlement_lines` | Dòng báo cáo quyết toán ngày của Mạng Liên ngân hàng đã nạp (`ADR-05`, `ADR-08`) | Giữ 180 ngày | Cắt phân vùng theo tháng |
