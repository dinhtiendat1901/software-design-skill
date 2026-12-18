# Vùng Đối soát (`RECON`) — Supporting

> Bản đồ vùng: [02-domains.md](../02-domains.md) · Từ điển Tầng 1: [glossary.md](../glossary.md) · Câu hỏi treo: [open-questions.md](../open-questions.md) · Trạng thái: [README](../README.md)

## Thực thể logic — `erDiagram` Chặng 2 (Mục 5)

```mermaid
erDiagram
    RECON_BATCH ||--o{ DISCREPANCY_CASE : "phát hiện"
    TRANSFER_ORDER_REF ||--o{ DISCREPANCY_CASE : "là đối tượng của"

    TRANSFER_ORDER_REF {
        id order_ref "Tham chiếu chỉ đọc từ vùng PAYMENT"
    }
    RECON_BATCH {
        id batch_ref "Nhóm 1: Mã phiên đối soát"
        date business_date "Ngày nghiệp vụ được đối soát"
        datetime cutoff_at "Mốc CUTOFF_WINDOW của phiên"
        enum status "OPEN, MATCHING, CLOSED"
    }
    DISCREPANCY_CASE {
        id case_ref "Nhóm 2: Hồ sơ sai lệch"
        enum discrepancy_type "MISSING_AT_PARTNER, MISSING_IN_LEDGER, AMOUNT_MISMATCH, NO_RESULT"
        text resolution_note "Kết luận của nhân viên đối soát"
        enum status "OPEN, ESCALATED, CONFIRMED_COMPLETED, CONFIRMED_FAILED"
    }
```

## Quy trình nghiệp vụ (Mục 3)

### Quy trình: Đối soát cuối ngày

```mermaid
flowchart TD
    subgraph LANE_REC["Vùng Đối soát"]
        T1(["Tới CUTOFF_WINDOW của ngày"])
        R1["Mở RECON_BATCH, gom lệnh và bút toán"]
        R2{"Lệnh khớp với báo cáo đối tác?"}
        R3["Đánh dấu lệnh đã khớp"]
        R4["Mở DISCREPANCY_CASE cho lệnh lệch"]
        R5["Chuyển hồ sơ sang ESCALATED"]
        E1(["Đóng RECON_BATCH khi đủ kết luận"])
        E2(["Hồ sơ chờ tra soát với đối tác"])
    end
    subgraph LANE_IBN["Mạng Liên ngân hàng"]
        I1["Gửi báo cáo quyết toán trong ngày"]
    end
    subgraph LANE_OFF["Nhân viên Đối soát"]
        S1{"Kết luận được trước RESOLUTION_DEADLINE?"}
        S2["Ghi kết luận vào DISCREPANCY_CASE"]
    end
    subgraph LANE_PAY["Vùng Điều phối Chuyển tiền"]
        P1["Đóng lệnh theo kết luận"]
    end
    T1 --> R1 --> I1 --> R2
    R2 -- "Khớp" --> R3 --> E1
    R2 -- "Lệch" --> R4 --> S1
    S1 -- "Có" --> S2 --> P1 --> E1
    S1 -- "Không" --> R5 --> E2
```

## Vòng đời trạng thái (Mục 4)

### Vòng đời `DISCREPANCY_CASE`

```mermaid
stateDiagram-v2
    [*] --> OPEN : Phiên đối soát phát hiện lệch
    OPEN --> CONFIRMED_COMPLETED : Xác nhận đối tác đã nhận
    OPEN --> CONFIRMED_FAILED : Xác nhận chưa thực hiện
    OPEN --> ESCALATED : Hết RESOLUTION_DEADLINE
    ESCALATED --> CONFIRMED_COMPLETED : Tra soát, đối tác đã nhận
    ESCALATED --> CONFIRMED_FAILED : Tra soát, chưa thực hiện
    CONFIRMED_COMPLETED --> [*]
    CONFIRMED_FAILED --> [*]
```

Không vẽ vòng đời: `RECON_BATCH` — ba trạng thái đi một chiều theo lịch, không có hủy hay quá hạn.

## Từ điển Vùng — Tầng 2 (Mục 6)

Kế thừa [Tầng 1](../glossary.md), không chép lại khái niệm không đổi (`CUTOFF_WINDOW`,
`RECONCILIATION_OFFICER` giữ nghĩa Tầng 1).

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại tại Vùng | Định nghĩa / Công thức logic trong Vùng | Nguồn gốc / Vết kế thừa |
| :--- | :--- | :--- | :--- | :--- |
| `RECON_BATCH` | Phiên đối soát | Entity (Nhóm 1) | Một lần đối chiếu lệnh, bút toán và báo cáo của Mạng Liên ngân hàng cho một ngày nghiệp vụ, chốt tại `CUTOFF_WINDOW`. | Mới ở Bước 2 (Mục 1): từ phạm vi "xử lý ngoại lệ đối soát" và `CUTOFF_WINDOW` (Tầng 1). |
| `DISCREPANCY_CASE` | Hồ sơ sai lệch | Entity (Nhóm 2) | Một lệnh có kết quả khác nhau giữa lệnh, sổ cái và báo cáo đối tác, chờ Nhân viên Đối soát kết luận. | Mới ở Bước 2; lộ ra ở Nhịp 2 (tạm dừng chờ xử lý). |
| `RESOLUTION_DEADLINE` | Hạn kết luận sai lệch | Domain Policy | Thời gian tối đa một `DISCREPANCY_CASE` ở `OPEN` trước khi sang `ESCALATED`: 2 ngày làm việc. | Mới ở Bước 2 (vòng đời `DISCREPANCY_CASE`). |

## Bất biến (Mục 6)

| Mã luật | Phát biểu (biểu thức hoặc ràng buộc) | Thực thể chịu chi phối | Hệ quả khi vi phạm |
| :--- | :--- | :--- | :--- |
| `INV-RECON-01` | Mỗi lệnh gửi đi trước `cutoff_at` thuộc đúng một `RECON_BATCH`. | `RECON_BATCH` | Không đóng phiên khi còn lệnh chưa được gom. |
| `INV-RECON-02` | `RECON_BATCH` chỉ sang `CLOSED` khi mọi `DISCREPANCY_CASE` của nó đã ở `CONFIRMED_COMPLETED` hoặc `CONFIRMED_FAILED`. | `RECON_BATCH`, `DISCREPANCY_CASE` | Giữ phiên ở `MATCHING`, liệt kê hồ sơ còn mở. |
| `INV-RECON-03` | Chỉ `RECONCILIATION_OFFICER` ghi được kết luận; kết luận đã ghi không sửa. | `DISCREPANCY_CASE` | Từ chối ghi hoặc sửa kết luận. |

## Bảng Quyết định (Mục 6)

Không có.
