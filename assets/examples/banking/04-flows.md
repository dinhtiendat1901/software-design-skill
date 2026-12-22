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
| Bộ quét lệnh dở dang chạy cùng lúc với request còn sống hay với bản quét khác | Khóa lạc quan; chốt, giải tỏa khoản giữ có điều kiện trạng thái nên gọi lại an toàn | Luồng 7 | `payment.transfer_orders.version` |
| Bộ quét kết luận dở dang chạy cùng lúc với request còn sống hay với bản quét khác | Cập nhật có điều kiện trạng thái: đóng lệnh, chốt hay giải tỏa khoản giữ lần hai không đổi gì | Luồng 8 | `recon.discrepancy_cases` |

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
        U->>PR: linkIdempotencyToOrder(key, orderId)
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
        alt 0 dòng: khách vừa hủy hay version lệch
            U->>LF: releaseBalanceHold(holdId)
            U->>PR: markIdempotency(FAILED)
            U-->>H: 409 DOM_ORDER_NOT_FUNDS_HELD<br/>TECH_CONCURRENCY_CONFLICT
        else 1 dòng
            U->>PR: insertOutboxEvent(payment.transfer_order.sent)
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

Mọi nhánh kết thúc đều xử lý khoản giữ trước, đóng bản ghi chống trùng sau cùng. Hệ thống sập sau
TX 1 mà chưa tới bước đóng thì bản ghi còn `IN_PROGRESS` kèm mã lệnh, và Luồng 7 chạy tiếp từ đó (`ADR-11`).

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
        PF-->>U: DOM_ORDER_ALREADY_CLOSED, orderStatus<br/>(lệnh giữ nguyên)
        U->>LF: findHoldByOrder(orderId)
        opt Khoản giữ còn treo, kết luận khớp orderStatus
            U->>LF: settleBalanceHold hay releaseBalanceHold<br/>theo kết luận
        end
    else CONFIRMED_COMPLETED
        U->>LF: settleBalanceHold(holdId, orderId)
        LF-->>U: entryId hay DOM_HOLD_ALREADY_SETTLED
    else CONFIRMED_FAILED
        U->>LF: releaseBalanceHold(holdId)
    end
    U->>RR: TX 3 (recon) — markCaseApplied(caseId)
    U-->>H: 200 kết luận đã ghi
```

Khoản giữ **còn treo** là `HELD` hay `EXPIRED_PENDING_RECON`. Kết luận **khớp** trạng thái lệnh khi
`CONFIRMED_COMPLETED` gặp lệnh `COMPLETED`, hay `CONFIRMED_FAILED` gặp lệnh `FAILED`, `CANCELLED`; không khớp
thì chỉ ghi nhận, không đụng tiền. Hệ thống sập sau TX 1 mà chưa tới TX 3 thì `applied_at` còn trống, và
Luồng 8 chạy tiếp (`ADR-12`).

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `recordConclusion` | Lệnh | Nhân viên Đối soát ghi kết luận cho một hồ sơ sai lệch; các bước sau gọi lại an toàn vì đều có điều kiện trạng thái, Luồng 8 gọi lại khi dở dang | `DISCREPANCY_CASE` (Tầng 2, `RECON`) |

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

## Luồng 7 — Chạy tiếp lệnh xác nhận dở dang

Mục đích: (b), (c); bảo vệ `INV-PAYMENT-04`, `INV-LEDGER-02`, `INV-LEDGER-04` khi hệ thống sập giữa Luồng 2
(`ADR-11`); hợp đồng `C-11`.

```mermaid
sequenceDiagram
    autonumber
    participant SP as StuckConfirmPoller
    participant PR as PaymentRepo (payment)
    participant LF as LedgerModuleFacade
    loop Mỗi RESUME_INTERVAL (Online Core API)
        SP->>PR: selectStuckConfirms(IN_PROGRESS quá<br/>CONFIRM_STUCK_AFTER, LIMIT RESUME_BATCH)
        loop Từng bản ghi tìm được
            SP->>PR: selectOrder(orderId)<br/>selectLastCall(orderId, INTERBANK)
            SP->>LF: findHoldByOrder(orderId)
            alt Lệnh AWAITING_OTP, CANCELLED hay FAILED
                SP->>PR: TX 1 (payment) — lệnh AWAITING_OTP<br/>→ CANCELLED theo version
                SP->>LF: releaseBalanceHold(holdId) nếu HELD
                SP->>PR: TX 2 (payment) — idempotency FAILED<br/>(409 DOM_ORDER_NOT_FUNDS_HELD)
            else Lệnh SENT, đã biết đối tác nhận tiền
                SP->>LF: settleBalanceHold(holdId, orderId) nếu HELD
                SP->>PR: TX 1 (payment) — lệnh COMPLETED,<br/>idempotency COMPLETED (200)
            else Lệnh SENT, đã biết đối tác từ chối
                SP->>LF: releaseBalanceHold(holdId) nếu HELD
                SP->>PR: TX 1 (payment) — lệnh FAILED, idempotency<br/>FAILED (422 EXT_INTERBANK_REJECTED)
            else Lệnh SENT, chưa biết kết quả
                Note over SP,LF: Không gửi lại, để nguyên khoản giữ (INV-LEDGER-02),<br/>chờ Luồng 3 và đối soát
                SP->>PR: TX 1 (payment) — idempotency COMPLETED<br/>(202 EXT_INTERBANK_TIMEOUT_PENDING)
            else Lệnh COMPLETED
                SP->>PR: TX 1 (payment) — idempotency COMPLETED (200)
            end
        end
    end
```

Chạy tiếp theo trạng thái đang có:

| Lệnh | Khoản giữ (`findHoldByOrder`) và lần gọi đối tác cuối | Chạy tiếp |
| :--- | :--- | :--- |
| `AWAITING_OTP` | Chưa có, hay `HELD` | Lệnh sang `CANCELLED` vì đã quá `OTP_WINDOW`, giải tỏa khoản giữ; khách tạo lệnh mới |
| `CANCELLED`, `FAILED` | `HELD` | Giải tỏa khoản giữ |
| `AWAITING_OTP`, `CANCELLED`, `FAILED` | `EXPIRED_PENDING_RECON` | Đóng lệnh như trên, không đụng khoản giữ: chờ kết luận đối soát, Luồng 5 giải tỏa |
| `COMPLETED`, hay `CANCELLED`, `FAILED` mà không còn khoản giữ treo | `SETTLED`, `RELEASED`, hay không có | Chỉ đóng bản ghi chống trùng theo trạng thái lệnh |
| `SENT` | `SETTLED`, hay `HELD` và lần gọi `ACK` | Chốt khoản giữ nếu chưa chốt, lệnh `COMPLETED` |
| `SENT` | `RELEASED`, hay `HELD` và lần gọi `NACK` | Giải tỏa khoản giữ nếu chưa giải tỏa, lệnh `FAILED` |
| `SENT` | `HELD` và lần gọi `TIMEOUT` hay chưa ghi, hay `EXPIRED_PENDING_RECON` | Không gửi lại: không biết đối tác đã nhận lệnh chưa. Lệnh giữ `SENT`, chờ kết luận đối soát |

- TX 1 cập nhật lệnh ra 0 dòng (request gốc còn sống vừa đi tiếp) thì dừng ở lệnh đó, không đụng khoản giữ;
  lượt quét sau đọc lại từ đầu.
- Bộ quét sập giữa chừng thì bản ghi vẫn `IN_PROGRESS`, lượt sau chạy lại được vì mọi bước có điều kiện
  trạng thái.
- Luồng 1 không cần chạy tiếp: chưa giữ tiền, lệnh tự hủy khi hết `OTP_WINDOW` (Luồng 3), khách tạo lệnh mới.

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `RESUME_INTERVAL` | Tham số kỹ thuật | Quét lệnh xác nhận dở dang mỗi 1 phút | — |
| `CONFIRM_STUCK_AFTER` | Tham số kỹ thuật | Bản ghi chống trùng `IN_PROGRESS` quá 5 phút thì coi là dở dang: dài hơn `OTP_WINDOW` nên lệnh chưa gửi chắc chắn đã hết hạn OTP, ngắn hơn `HOLD_TTL` nên khoản giữ thường còn `HELD` | `OTP_WINDOW` (Tầng 2, `PAYMENT`), `HOLD_TTL` (Tầng 2, `LEDGER`) |
| `RESUME_BATCH` | Tham số kỹ thuật | Tối đa 100 bản ghi mỗi lượt quét | — |

## Luồng 8 — Chạy tiếp kết luận đối soát dở dang

Mục đích: (b), (c); bảo vệ `INV-PAYMENT-04`, `INV-LEDGER-04` khi hệ thống sập giữa Luồng 5 (`ADR-12`); hợp đồng
`C-13`, `C-11`.

```mermaid
sequenceDiagram
    autonumber
    participant CP as StuckConclusionPoller
    participant RR as ReconRepo (recon)
    participant U as ConclusionUseCase
    participant PF as PaymentModuleFacade
    participant LF as LedgerModuleFacade
    loop Mỗi CONCLUSION_SWEEP_INTERVAL (Online Core API)
        CP->>RR: selectUnappliedCases(applied_at trống quá<br/>CONCLUSION_STUCK_AFTER, LIMIT CONCLUSION_BATCH)
        loop Từng hồ sơ tìm được
            CP->>U: resumeConclusion(caseId)
            Note over U,LF: Như Luồng 5 từ sau TX 1, với kết luận đã ghi
            U->>PF: applyReconConclusion(orderId, outcome)
            U->>LF: findHoldByOrder(orderId), rồi chốt hay<br/>giải tỏa nếu còn treo
            U->>RR: TX 3 (recon) — markCaseApplied(caseId)
        end
    end
```

| Sập ở đâu | Lệnh và khoản giữ lúc đó | Chạy tiếp |
| :--- | :--- | :--- |
| Sau khi ghi kết luận | Lệnh `SENT`, khoản giữ còn treo | Đóng lệnh, rồi chốt hay giải tỏa khoản giữ |
| Sau khi đóng lệnh | Lệnh `COMPLETED` hay `FAILED`, khoản giữ còn treo | Chốt hay giải tỏa khoản giữ theo kết luận |
| Sau khi xử lý khoản giữ | Lệnh đã đóng, khoản giữ `SETTLED` hay `RELEASED` | Chỉ ghi `applied_at` |

Bộ quét chỉ đọc lại kết luận đã ghi, không sửa (`INV-RECON-03`); nhân viên đối soát không phải gửi lại gì.

Từ điển cục bộ (Tầng 3):

| Thuật ngữ | Loại | Định nghĩa / giá trị | Trỏ về tầng trên |
| :--- | :--- | :--- | :--- |
| `resumeConclusion` | Lệnh | Chạy lại các bước sau khi ghi kết luận của một hồ sơ sai lệch | `DISCREPANCY_CASE` (Tầng 2, `RECON`) |
| `CONCLUSION_SWEEP_INTERVAL` | Tham số kỹ thuật | Quét kết luận dở dang mỗi 1 phút | — |
| `CONCLUSION_STUCK_AFTER` | Tham số kỹ thuật | Kết luận ghi quá 2 phút mà `applied_at` còn trống thì coi là dở dang | — |
| `CONCLUSION_BATCH` | Tham số kỹ thuật | Tối đa 100 hồ sơ mỗi lượt quét | — |
