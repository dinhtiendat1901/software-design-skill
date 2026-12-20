# Bước 4 — Luồng tuần tự kỹ thuật (Mục 4)

> Dữ liệu: [04-data.md](04-data.md) · Hợp đồng: [04-contracts.md](04-contracts.md) · Mã lỗi: [04-errors.md](04-errors.md) · Trạng thái: [README](README.md)

Chỉ vẽ: (a) luồng ghi nhạy cảm, bảo vệ bất biến nhiều dòng; (b) luồng nhiều schema, nhiều container hay
gọi hệ thống ngoài; (c) luồng Worker. Mỗi giao dịch ngắn một khung `rect` (giao dịch một câu lệnh ghi
gọn trên nhãn mũi tên); không gọi `*Port` trong khung.

## Kiểm soát đồng thời

| Bài toán | Cơ chế | Luồng | Bảng & cột |
| :--- | :--- | :--- | :--- |
| Nhiều lệnh cùng trừ một tài khoản (`INV-LEDGER-01`) | Khóa bi quan `FOR UPDATE` trên dòng tài khoản | Luồng 2 | `ledger.accounts` FOR UPDATE |
| Hai lệnh cùng lúc vượt hạn mức ngày (`INV-PAYMENT-01`) | Khóa tư vấn theo `customer_id` trong giao dịch (`ADR-09`) | Luồng 1 | `payment.transfer_orders` (khóa theo `customer_id`) |
| Khách hủy đúng lúc lệnh được gửi (`INV-PAYMENT-02`, `INV-PAYMENT-03`) | Khóa lạc quan | Luồng 2 | `payment.transfer_orders.version` |
| Hai thiết bị cùng sửa một mục danh bạ | Khóa lạc quan | — (sửa đơn giản, không vẽ) | `profile.beneficiaries.version` |
| Nhiều Worker cùng quét khoản giữ, lệnh hết OTP, Outbox | `FOR UPDATE SKIP LOCKED` + `LIMIT` | Luồng 3, Luồng 4 | `ledger.balance_holds`, `payment.transfer_orders`, `*.outbox_events` |
| Hai request trùng tới cùng lúc (`OQ-02`) | `INSERT … ON CONFLICT` trên `UK` | Luồng 1, Luồng 2 | `payment.idempotency_records` UK |
| Hai nhân viên cùng ghi kết luận (`INV-RECON-03`) | Cập nhật có điều kiện trạng thái | Luồng 5 | `recon.discrepancy_cases` |

## Tham số kỹ thuật chung

Không có: mọi tham số kỹ thuật của hệ thống này gắn với một luồng, ghi ở Từ điển Tầng 3 của luồng đó.

## Luồng 1 — Tạo lệnh chuyển tiền và gửi OTP

Mục đích: (a), (b); bảo vệ `INV-PAYMENT-01`, `INV-PROFILE-01`, `DT-PAYMENT-01`; hợp đồng `C-01`, `C-11`,
`C-12`, `C-09`.

```mermaid
sequenceDiagram
    autonumber
    participant H as PaymentHandler
    participant U as TransferUseCase
    participant PF as ProfileModuleFacade
    participant LF as LedgerModuleFacade
    participant PR as PaymentRepo (payment)
    participant NP as NotificationPort
    H->>H: Kiểm VAL_* (key, số tiền, tài khoản)
    H->>U: createTransfer(key, dto)
    U->>LF: getAccountSummary(sourceAccountId)
    U->>PF: getTransferProfile(customerId, beneficiaryId)
    alt Sai chủ tài khoản, khách SUSPENDED, danh bạ lạ, đích trùng nguồn
        U-->>H: 422 DOM_SOURCE_ACCOUNT_NOT_OWNED<br/>DOM_CUSTOMER_SUSPENDED<br/>DOM_BENEFICIARY_NOT_OWNED<br/>DOM_SAME_SOURCE_AND_TARGET
    end
    rect rgb(235, 245, 255)
        Note over U,PR: TX 1 (payment) — chống trùng, hạn mức ngày, tạo lệnh
        U->>PR: insertIdempotencyRecord(key, hash, IN_PROGRESS)
        alt Trùng key
            U-->>H: Kết quả đã lưu<br/>409 TECH_IDEMPOTENCY_IN_PROGRESS<br/>422 TECH_IDEMPOTENCY_MISMATCH
        end
        U->>PR: lockCustomerDay(customerId)
        U->>PR: sumDailySpent(customerId, today)
        alt DAILY_SPENT + amount vượt daily_limit
            U->>PR: markIdempotency(FAILED)
            U-->>H: 422 DOM_DAILY_LIMIT_EXCEEDED (NO)
        else Trong hạn mức
            U->>PR: insertTransferOrder(AWAITING_OTP, otp_hash, otp_expires_at)
        end
    end
    Note over U,NP: Ngoài giao dịch — gửi OTP
    U->>NP: sendOtp(customerId, orderId, otp)
    U->>PR: TX 2 (payment) — insertExternalCallLog(NOTIFY, outcome)
    alt ACK_DELIVERED
        U->>PR: TX 3 (payment) — markIdempotency(COMPLETED, 201)
        U-->>H: 201 AWAITING_OTP
    else NACK_REJECTED hay UNKNOWN_TIMEOUT
        U->>PR: TX 3 (payment) — markIdempotency(FAILED)
        U-->>H: 503 EXT_NOTIFY_UNAVAILABLE (YES_BACKOFF)
    end
```

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `createTransfer` | Lệnh | Tạo lệnh ở `AWAITING_OTP` và gửi OTP | `TRANSFER_ORDER` (Tầng 2, `PAYMENT`) |
| `IDEMPOTENCY_TTL` | Tham số kỹ thuật | Bản ghi chống trùng hết hạn 24 giờ sau khi tạo | — |
| `NOTIFY_TIMEOUT` | Tham số kỹ thuật | Chờ Cổng Thông báo tối đa 5 giây, không thử lại trong request | `OTP_WINDOW` (Tầng 2, `PAYMENT`) |

## Luồng 2 — Xác nhận OTP, phong tỏa và gửi lệnh

Mục đích: (a), (b); bảo vệ `INV-LEDGER-01`, `INV-LEDGER-02`, `INV-LEDGER-04`, `INV-LEDGER-05`,
`INV-PAYMENT-02`, `INV-PAYMENT-03`; hợp đồng `C-02`, `C-11`, `C-08`.

```mermaid
sequenceDiagram
    autonumber
    participant H as PaymentHandler
    participant U as TransferUseCase
    participant PR as PaymentRepo (payment)
    participant LF as LedgerModuleFacade
    participant LR as LedgerRepo (ledger)
    participant IP as InterbankTransferPort
    H->>U: confirmTransfer(key, orderId, otp)
    rect rgb(235, 245, 255)
        Note over U,PR: TX 1 (payment) — chống trùng, kiểm OTP
        U->>PR: insertIdempotencyRecord(key, hash, IN_PROGRESS)
        U->>PR: selectOrder(orderId)
        alt Không ở AWAITING_OTP, hay OTP sai, hết hạn
            U-->>H: 409 DOM_ORDER_NOT_AWAITING_OTP<br/>422 DOM_OTP_INVALID_OR_EXPIRED
        end
    end
    U->>LF: placeBalanceHold(accountId, orderId, amount)
    rect rgb(235, 255, 240)
        Note over LF,LR: TX 2 (ledger) — khóa bi quan<br/>INV-LEDGER-01, INV-LEDGER-05
        LF->>LR: selectAccountForUpdate(accountId)
        LF->>LR: sumActiveHolds(accountId)<br/>[HELD, EXPIRED_PENDING_RECON]
        alt Tài khoản khác ACTIVE hay thiếu số dư khả dụng
            LF-->>U: DOM_ACCOUNT_NOT_ACTIVE<br/>DOM_INSUFFICIENT_FUNDS
        else Đủ
            LF->>LR: insertBalanceHold(HELD, expires_at)
        end
    end
    alt Phong tỏa bị từ chối
        U->>PR: TX 3 (payment) — lệnh FAILED, idempotency FAILED
        U-->>H: 422 DOM_INSUFFICIENT_FUNDS<br/>DOM_ACCOUNT_NOT_ACTIVE (NO)
    end
    rect rgb(235, 245, 255)
        Note over U,PR: TX 3 (payment) — INV-PAYMENT-02, INV-PAYMENT-03
        U->>PR: updateOrder(AWAITING_OTP → FUNDS_HELD<br/>→ SENT, holdId, version)
        U->>PR: insertOutboxEvent(payment.transfer_order.sent)
        alt 0 dòng: khách vừa hủy hay version lệch
            U->>LF: releaseBalanceHold(holdId)
            U-->>H: 409 DOM_ORDER_NOT_FUNDS_HELD<br/>TECH_CONCURRENCY_CONFLICT
        end
    end
    Note over U,IP: Ngoài giao dịch — không giữ khóa khi gọi mạng
    U->>IP: dispatchTransfer(order)
    U->>PR: TX 4 (payment) —<br/>insertExternalCallLog(INTERBANK, outcome)
    alt ACK_SETTLED
        U->>LF: settleBalanceHold(holdId, orderId)
        rect rgb(235, 255, 240)
            Note over LF,LR: TX 5 (ledger) — INV-LEDGER-04<br/>Outbox cùng giao dịch
            LF->>LR: updateHold(SETTLED), trừ posted_balance
            LF->>LR: insertLedgerEntry(DEBIT, holdId)<br/>insertOutboxEvent(ledger.entry.posted)
        end
        U->>PR: TX 6 (payment) — lệnh COMPLETED,<br/>idempotency COMPLETED
        U-->>H: 200 COMPLETED
    else NACK_REJECTED
        U->>LF: releaseBalanceHold(holdId)
        U->>PR: TX 6 (payment) — lệnh FAILED, idempotency FAILED
        U-->>H: 422 EXT_INTERBANK_REJECTED (NO)
    else UNKNOWN_TIMEOUT
        Note over U,LR: Giữ nguyên khoản giữ HELD (INV-LEDGER-02), chờ Worker và đối soát
        U->>PR: TX 6 (payment) — idempotency COMPLETED (202)
        U-->>H: 202 EXT_INTERBANK_TIMEOUT_PENDING<br/>(YES_SAME_KEY)
    end
```

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `confirmTransfer` | Lệnh | Xác nhận OTP, phong tỏa tiền, gửi lệnh sang Mạng Liên ngân hàng | `TRANSFER_ORDER` (Tầng 2, `PAYMENT`) |
| `INTERBANK_TIMEOUT` | Tham số kỹ thuật | Chờ Mạng Liên ngân hàng trả lời tối đa 10 giây, không thử lại trong request | `HOLD_TTL` (Tầng 2, `LEDGER`) |
| `payment.transfer_order.sent` | Sự kiện | Lệnh đã gửi sang Mạng Liên ngân hàng (`C-14`) | — |
| `ledger.entry.posted` | Sự kiện | Bút toán ghi nợ đã ghi (`C-15`) | `LEDGER_ENTRY` (Tầng 2, `LEDGER`) |

## Luồng 3 — Quét khoản giữ và lệnh hết hạn

Mục đích: (c); bảo vệ `INV-LEDGER-02`; giải `OQ-03`; hợp đồng `C-16`.

```mermaid
sequenceDiagram
    autonumber
    participant HP as HoldTtlPoller
    participant LR as LedgerRepo (ledger)
    participant OP as OtpExpiryPoller
    participant PR as PaymentRepo (payment)
    loop Mỗi HOLD_SWEEP_INTERVAL (Background Worker)
        rect rgb(235, 255, 240)
            Note over HP,LR: TX 1 (ledger) — khoản giữ hết HOLD_TTL
            HP->>LR: selectExpiredHolds(LIMIT SWEEP_BATCH) FOR UPDATE SKIP LOCKED
            HP->>LR: updateHolds(HELD → EXPIRED_PENDING_RECON)
            HP->>LR: insertOutboxEvent(ledger.hold.expired) cho mỗi khoản
        end
        Note over HP,LR: Không giải tỏa: khoản giữ vẫn trừ khỏi số dư khả dụng
    end
    loop Mỗi OTP_SWEEP_INTERVAL (Online Core API)
        rect rgb(235, 245, 255)
            Note over OP,PR: TX 2 (payment) — lệnh hết OTP_WINDOW
            OP->>PR: selectExpiredOtpOrders(LIMIT SWEEP_BATCH) FOR UPDATE SKIP LOCKED
            OP->>PR: updateOrders(AWAITING_OTP → CANCELLED, version)
        end
    end
```

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `HOLD_SWEEP_INTERVAL` | Tham số kỹ thuật | Quét khoản giữ mỗi 30 giây | `HOLD_TTL` (Tầng 2, `LEDGER`) |
| `OTP_SWEEP_INTERVAL` | Tham số kỹ thuật | Quét lệnh chờ OTP mỗi 30 giây | `OTP_WINDOW` (Tầng 2, `PAYMENT`) |
| `SWEEP_BATCH` | Tham số kỹ thuật | Tối đa 200 dòng mỗi lần quét | — |
| `ledger.hold.expired` | Sự kiện | Khoản giữ chuyển sang chờ đối soát (`C-16`) | `BALANCE_HOLD` (Tầng 2, `LEDGER`) |

## Luồng 4 — Chuyển sự kiện Outbox sang vùng Đối soát

Mục đích: (c); giao `C-14`, `C-15`, `C-16` tới `C-17` ít nhất một lần (`ADR-10`).

```mermaid
sequenceDiagram
    autonumber
    participant RP as OutboxRelayPoller
    participant PR as PaymentRepo (payment)
    participant EH as ReconEventHandler
    participant RR as ReconRepo (recon)
    loop Mỗi RELAY_INTERVAL
        rect rgb(235, 245, 255)
            Note over RP,PR: TX 1 (payment) — nhận lô, gia hạn thuê
            RP->>PR: claimPending(LIMIT RELAY_BATCH) FOR UPDATE SKIP LOCKED, next_retry_at = now + RELAY_LEASE
        end
        RP->>EH: receive(event) cho mỗi sự kiện
        rect rgb(255, 245, 235)
            Note over EH,RR: TX 2 (recon) — lọc trùng theo deduplication_key
            EH->>RR: insertReceivedEvent(event_id, …) ON CONFLICT DO NOTHING
        end
        alt STORED hay DUPLICATE
            RP->>PR: TX 3 (payment) — markPublished(event_id)
        else Lỗi khi giao
            RP->>PR: TX 3 (payment) — retry_count + 1, next_retry_at lùi dần, quá RELAY_MAX_RETRY thì FAILED
        end
    end
    Note over RP,RR: Outbox của ledger chạy giống hệt trong Background Worker, với LedgerRepo (ledger)
```

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `RELAY_INTERVAL` | Tham số kỹ thuật | Nhận lô Outbox mỗi 2 giây | — |
| `RELAY_BATCH` | Tham số kỹ thuật | Tối đa 100 sự kiện mỗi lô | — |
| `RELAY_LEASE` | Tham số kỹ thuật | Lô đã nhận được giữ 60 giây trước khi Worker khác được nhận lại | — |
| `RELAY_MAX_RETRY` | Tham số kỹ thuật | Thử giao tối đa 10 lần, giãn cách gấp đôi từ 5 giây | — |

## Luồng 5 — Ghi kết luận hồ sơ sai lệch

Mục đích: (b); bảo vệ `INV-RECON-03`, `INV-PAYMENT-04`, `INV-LEDGER-04`; hợp đồng `C-07`, `C-13`, `C-11`.

```mermaid
sequenceDiagram
    autonumber
    participant H as ReconHandler
    participant U as ConclusionUseCase
    participant RR as ReconRepo (recon)
    participant PF as PaymentModuleFacade
    participant LF as LedgerModuleFacade
    H->>H: Kiểm VAL_INVALID_CONCLUSION,<br/>vai trò RECONCILIATION_OFFICER
    H->>U: recordConclusion(caseId, outcome, note)
    rect rgb(255, 245, 235)
        Note over U,RR: TX 1 (recon) — INV-RECON-03
        U->>RR: updateCase(outcome, note, resolved_by)<br/>WHERE status IN (OPEN, ESCALATED)
        alt 0 dòng
            U-->>H: 409 DOM_CONCLUSION_ALREADY_RECORDED (NO)
        end
    end
    U->>PF: applyReconConclusion(orderId, outcome)
    Note over PF: TX 2 (payment) — SENT → COMPLETED hay FAILED theo version
    alt Lệnh đã đóng
        PF-->>U: DOM_ORDER_ALREADY_CLOSED (ghi nhận, bỏ qua)
    else CONFIRMED_COMPLETED
        U->>LF: settleBalanceHold(holdId, orderId)
        LF-->>U: entryId hay DOM_HOLD_ALREADY_SETTLED
    else CONFIRMED_FAILED
        U->>LF: releaseBalanceHold(holdId)
    end
    U-->>H: 200 kết luận đã ghi
```

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `recordConclusion` | Lệnh | Nhân viên Đối soát ghi kết luận cho một hồ sơ sai lệch; các bước sau gọi lại an toàn vì đều có điều kiện trạng thái | `DISCREPANCY_CASE` (Tầng 2, `RECON`) |

## Luồng 6 — Đối soát cuối ngày

Mục đích: (b), (c); bảo vệ `INV-RECON-01`, `INV-RECON-02`; hợp đồng `C-10`.

```mermaid
sequenceDiagram
    autonumber
    participant BP as ReconBatchPoller
    participant RR as ReconRepo (recon)
    participant SP as SettlementReportPort
    BP->>RR: TX 1 (recon) — openBatch(business_date, cutoff_at) ON CONFLICT DO NOTHING
    Note over BP,SP: Ngoài giao dịch — lấy tệp quyết toán qua SFTP
    BP->>SP: fetchDailyReport(business_date)
    alt NACK_NOT_READY hay UNKNOWN_TIMEOUT
        BP->>BP: EXT_SETTLEMENT_REPORT_NOT_READY — thử lại sau REPORT_RETRY_INTERVAL
    else ACK_REPORT
        rect rgb(255, 245, 235)
            Note over BP,RR: TX 2 (recon) — nạp tệp, khớp, mở hồ sơ
            BP->>RR: lockBatch(batch_id) FOR UPDATE, chuyển MATCHING
            BP->>RR: insertSettlementLines(lines)
            BP->>RR: matchByPartnerRef(received_events của ngày, settlement_lines)
            BP->>RR: insertDiscrepancyCases(lệnh lệch, OPEN)
        end
    end
    rect rgb(255, 245, 235)
        Note over BP,RR: TX 3 (recon) — INV-RECON-01, INV-RECON-02
        BP->>RR: lockBatch(batch_id) FOR UPDATE
        BP->>RR: countUngathered(business_date), countOpenCases(batch_id)
        alt Còn lệnh chưa gom hay hồ sơ còn mở
            BP->>BP: DOM_BATCH_INCOMPLETE / DOM_BATCH_HAS_OPEN_CASES — giữ MATCHING
        else Đủ kết luận
            BP->>RR: updateBatch(CLOSED)
        end
    end
```

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `REPORT_RETRY_INTERVAL` | Tham số kỹ thuật | Chưa có tệp thì thử lại mỗi 15 phút | `CUTOFF_WINDOW` (Tầng 1) |
| `BATCH_CLOSE_INTERVAL` | Tham số kỹ thuật | Thử đóng phiên mỗi giờ tới khi đủ kết luận | `RESOLUTION_DEADLINE` (Tầng 2, `RECON`) |
