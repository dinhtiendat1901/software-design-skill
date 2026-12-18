# Vùng Tài khoản & Sổ cái (`LEDGER`) — Core

> Bản đồ vùng: [02-domains.md](../02-domains.md) · Từ điển Tầng 1: [glossary.md](../glossary.md) · Câu hỏi treo: [open-questions.md](../open-questions.md) · Trạng thái: [README](../README.md)

## Thực thể logic — `erDiagram` Chặng 2 (Mục 5)

`BALANCE` của Bước 1 được tách: số dư đã hạch toán thành thuộc tính `ACCOUNT.posted_balance`, lịch
sử biến động thành `LEDGER_ENTRY`, tiền đang giữ thành `BALANCE_HOLD`, còn số dư khả dụng thành
công thức `AVAILABLE_BALANCE`.

```mermaid
erDiagram
    CUSTOMER_REF ||--o{ ACCOUNT : "đứng tên"
    ACCOUNT ||--o{ LEDGER_ENTRY : "ghi biến động qua"
    ACCOUNT ||--o{ BALANCE_HOLD : "bị phong tỏa tạm bởi"
    TRANSFER_ORDER_REF ||--o| BALANCE_HOLD : "yêu cầu phong tỏa"
    BALANCE_HOLD |o--o| LEDGER_ENTRY : "quyết toán thành"

    CUSTOMER_REF {
        id customer_code "Tham chiếu chỉ đọc từ vùng PROFILE"
    }
    TRANSFER_ORDER_REF {
        id order_ref "Tham chiếu chỉ đọc từ vùng PAYMENT"
    }
    ACCOUNT {
        id account_number "Nhóm 1: Số tài khoản"
        string currency "Loại tiền tệ"
        money posted_balance "Số dư đã hạch toán"
        enum status "ACTIVE, FROZEN, CLOSED"
    }
    LEDGER_ENTRY {
        id entry_ref "Nhóm 1: Mã bút toán"
        enum direction "DEBIT, CREDIT"
        money amount "Giá trị bút toán"
        datetime posted_at "Thời điểm ghi sổ"
    }
    BALANCE_HOLD {
        id hold_ref "Nhóm 2: Khoản phong tỏa tạm"
        money held_amount "Số tiền đang giữ"
        datetime expires_at "Hết hạn giữ theo HOLD_TTL"
        enum status "HELD, SETTLED, RELEASED, EXPIRED_PENDING_RECON"
    }
```

## Quy trình nghiệp vụ (Mục 3)

### Quy trình: Phong tỏa và quyết toán tiền cho một lệnh chuyển

```mermaid
flowchart TD
    subgraph LANE_PAY["Vùng Điều phối Chuyển tiền"]
        T1(["Yêu cầu phong tỏa tiền cho lệnh"])
        O1(["Nhận báo từ chối phong tỏa"])
        O2(["Nhận báo đã trừ tiền"])
        O3(["Nhận báo đã trả lại tiền"])
    end
    subgraph LANE_LED["Vùng Tài khoản & Sổ cái"]
        L1{"ACCOUNT ACTIVE và đủ AVAILABLE_BALANCE?"}
        L2["Tạo BALANCE_HOLD hạn HOLD_TTL"]
        W1{"Vùng Điều phối báo gì trước hạn?"}
        L3["Ghi LEDGER_ENTRY ghi nợ, chốt khoản giữ"]
        L4["Giải tỏa BALANCE_HOLD"]
        L5["Chuyển khoản giữ sang chờ đối soát"]
        W2{"Kết luận đối soát?"}
    end
    T1 --> L1
    L1 -- "Không" --> O1
    L1 -- "Có" --> L2 --> W1
    W1 -- "Lệnh thành công" --> L3 --> O2
    W1 -- "Lệnh thất bại hoặc hủy" --> L4 --> O3
    W1 -- "Chưa báo, hết hạn" --> L5 --> W2
    W2 -- "Đối tác đã nhận tiền" --> L3
    W2 -- "Chưa thực hiện" --> L4
```

## Vòng đời trạng thái (Mục 4)

### Vòng đời `BALANCE_HOLD`

```mermaid
stateDiagram-v2
    [*] --> HELD : Yêu cầu phong tỏa [đủ AVAILABLE_BALANCE]
    HELD --> SETTLED : Lệnh thành công
    HELD --> RELEASED : Lệnh thất bại hoặc bị hủy
    HELD --> EXPIRED_PENDING_RECON : Hết HOLD_TTL chưa có kết quả
    EXPIRED_PENDING_RECON --> SETTLED : Đối soát, đối tác đã nhận
    EXPIRED_PENDING_RECON --> RELEASED : Đối soát, chưa thực hiện
    SETTLED --> [*]
    RELEASED --> [*]
```

Không vẽ vòng đời: `ACCOUNT` — mở, phong tỏa và đóng tài khoản làm tay tại quầy (ngoài phạm vi);
vùng chỉ đọc `status` để chặn chi.

## Từ điển Vùng — Tầng 2 (Mục 6)

Kế thừa [Tầng 1](../glossary.md), không chép lại khái niệm không đổi (`ACCOUNT` giữ nghĩa Tầng 1).

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại tại Vùng | Định nghĩa / Công thức logic trong Vùng | Nguồn gốc / Vết kế thừa |
| :--- | :--- | :--- | :--- | :--- |
| `LEDGER_ENTRY` | Bút toán | Entity (Nhóm 1) | Một dòng ghi nợ hoặc ghi có làm đổi `posted_balance` của một `ACCOUNT`; chỉ thêm mới, không sửa hay xóa. | Tách từ `BALANCE` (Bước 1): phần lịch sử biến động. |
| `BALANCE_HOLD` | Khoản phong tỏa tạm | Entity (Nhóm 2) | Số tiền khóa tạm trên một `ACCOUNT` trong lúc chờ kết quả lệnh chuyển; chưa trừ vào `posted_balance`. | Tách từ `BALANCE` (Bước 1); lộ ra ở Nhịp 2 (giữ tiền qua khoảng chờ); giải quyết `OQ-01`. |
| `AVAILABLE_BALANCE` | Số dư khả dụng | Derived Formula | `ACCOUNT.posted_balance - SUM(BALANCE_HOLD.held_amount)` của các khoản `HELD` hoặc `EXPIRED_PENDING_RECON`. | Hạ cấp từ `BALANCE` (Bước 1) thành công thức. |
| `HOLD_TTL` | Thời hạn giữ tiền | Domain Policy | Thời gian tối đa một `BALANCE_HOLD` ở `HELD` trước khi sang `EXPIRED_PENDING_RECON`: 30 phút. | Mới ở Bước 2 (vòng đời `BALANCE_HOLD`). |

## Bất biến (Mục 6)

| Mã luật | Phát biểu (biểu thức hoặc ràng buộc) | Thực thể chịu chi phối | Hệ quả khi vi phạm |
| :--- | :--- | :--- | :--- |
| `INV-LEDGER-01` | `AVAILABLE_BALANCE >= 0` sau mọi lần tạo `BALANCE_HOLD` hoặc ghi `LEDGER_ENTRY` ghi nợ. | `ACCOUNT`, `BALANCE_HOLD`, `LEDGER_ENTRY` | Từ chối phong tỏa hoặc ghi nợ, báo thiếu số dư khả dụng. |
| `INV-LEDGER-02` | `BALANCE_HOLD` ở `EXPIRED_PENDING_RECON` vẫn bị trừ khỏi `AVAILABLE_BALANCE` tới khi có kết luận đối soát. | `BALANCE_HOLD`, `ACCOUNT` | Không tự giải tỏa khoản giữ khi chưa rõ kết quả đối tác. |
| `INV-LEDGER-03` | `LEDGER_ENTRY` đã ghi không được sửa `amount`, `direction` hay xóa; sai sót sửa bằng bút toán đảo chiều mới. | `LEDGER_ENTRY` | Chặn mọi thao tác sửa hoặc xóa bút toán. |
| `INV-LEDGER-04` | Mỗi `BALANCE_HOLD` sang `SETTLED` sinh đúng một `LEDGER_ENTRY` ghi nợ bằng `held_amount`. | `BALANCE_HOLD`, `LEDGER_ENTRY` | Không chốt khoản giữ khi chưa ghi được bút toán. |
| `INV-LEDGER-05` | Chỉ tạo `BALANCE_HOLD` hoặc ghi nợ trên `ACCOUNT` ở `ACTIVE`. | `ACCOUNT`, `BALANCE_HOLD` | Từ chối, báo tài khoản không hoạt động. |

## Bảng Quyết định (Mục 6)

Không có.
