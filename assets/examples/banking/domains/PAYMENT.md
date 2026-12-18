# Vùng Điều phối Chuyển tiền (`PAYMENT`) — Core

> Bản đồ vùng: [02-domains.md](../02-domains.md) · Từ điển Tầng 1: [glossary.md](../glossary.md) · Câu hỏi treo: [open-questions.md](../open-questions.md) · Trạng thái: [README](../README.md)

## Thực thể logic — `erDiagram` Chặng 2 (Mục 5)

```mermaid
erDiagram
    CUSTOMER_REF ||--o{ TRANSFER_ORDER : "khởi tạo"
    ACCOUNT_REF ||--o{ TRANSFER_ORDER : "là tài khoản nguồn của"
    BENEFICIARY_REF |o--o{ TRANSFER_ORDER : "được chọn làm người nhận"

    CUSTOMER_REF {
        id customer_code "Tham chiếu chỉ đọc từ vùng PROFILE"
    }
    ACCOUNT_REF {
        id account_number "Tham chiếu chỉ đọc từ vùng LEDGER"
    }
    BENEFICIARY_REF {
        id beneficiary_ref "Tham chiếu chỉ đọc từ vùng PROFILE"
    }
    TRANSFER_ORDER {
        id order_ref "Nhóm 1: Mã lệnh chuyển tiền"
        money transfer_amount "Số tiền chuyển"
        string target_account_number "Số tài khoản đích"
        datetime requested_at "Thời điểm khách tạo lệnh"
        enum status "AWAITING_OTP, FUNDS_HELD, SENT, COMPLETED, FAILED, CANCELLED"
    }
```

## Quy trình nghiệp vụ (Mục 3)

### Quy trình: Xử lý một lệnh chuyển liên ngân hàng

```mermaid
flowchart TD
    subgraph LANE_CUS["Khách hàng"]
        C1(["Tạo lệnh chuyển tiền"])
        C2{"Nhập đúng OTP trong OTP_WINDOW?"}
        E1(["Nhận báo lệnh bị từ chối"])
        E2(["Nhận báo chuyển thành công"])
        E3(["Nhận báo lệnh chờ xác minh"])
        E4(["Lệnh bị hủy"])
    end
    subgraph LANE_PAY["Vùng Điều phối Chuyển tiền"]
        P1{"Lệnh hợp lệ theo DT-PAYMENT-01?"}
        P2["Ghi TRANSFER_ORDER, gửi OTP"]
        P3{"Sổ cái phong tỏa được?"}
        P4["Gửi lệnh sang liên ngân hàng"]
        P5["Đóng lệnh, yêu cầu quyết toán"]
        P6["Đóng lệnh, yêu cầu giải tỏa"]
    end
    subgraph LANE_LED["Vùng Tài khoản & Sổ cái"]
        L1["Phong tỏa tiền cho lệnh"]
    end
    subgraph LANE_IBN["Mạng Liên ngân hàng"]
        I1{"Kết quả quyết toán?"}
    end
    C1 --> P1
    P1 -- "Không" --> E1
    P1 -- "Có" --> P2 --> C2
    C2 -- "Không" --> E4
    C2 -- "Có" --> L1 --> P3
    P3 -- "Không" --> E1
    P3 -- "Có" --> P4 --> I1
    I1 -- "Thành công" --> P5 --> E2
    I1 -- "Từ chối" --> P6 --> E1
    I1 -- "Chưa có kết quả" --> E3
```

Lệnh ở `SENT` mà chưa có kết quả được đóng sau, khi vùng `RECON` gửi kết luận (xem
[RECON](RECON.md)).

## Vòng đời trạng thái (Mục 4)

### Vòng đời `TRANSFER_ORDER`

```mermaid
stateDiagram-v2
    [*] --> AWAITING_OTP : Khách tạo lệnh [đạt DT-PAYMENT-01]
    AWAITING_OTP --> FUNDS_HELD : OTP đúng, sổ cái phong tỏa xong
    AWAITING_OTP --> CANCELLED : Khách hủy hoặc hết OTP_WINDOW
    AWAITING_OTP --> FAILED : Sổ cái từ chối phong tỏa
    FUNDS_HELD --> SENT : Gửi sang liên ngân hàng
    FUNDS_HELD --> CANCELLED : Khách hủy trước khi gửi
    SENT --> COMPLETED : Đối tác hoặc đối soát báo thành công
    SENT --> FAILED : Đối tác hoặc đối soát báo thất bại
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

## Từ điển Vùng — Tầng 2 (Mục 6)

Kế thừa [Tầng 1](../glossary.md), không chép lại khái niệm không đổi (`TRANSFER_ORDER`,
`DAILY_LIMIT` giữ nghĩa Tầng 1).

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại tại Vùng | Định nghĩa / Công thức logic trong Vùng | Nguồn gốc / Vết kế thừa |
| :--- | :--- | :--- | :--- | :--- |
| `DAILY_SPENT` | Đã chuyển trong ngày | Derived Formula | `SUM(TRANSFER_ORDER.transfer_amount)` của một `CUSTOMER` trong ngày, trừ lệnh `CANCELLED` và `FAILED`. | Mới ở Bước 2, dùng để kiểm `DAILY_LIMIT` (Tầng 1). |
| `OTP_WINDOW` | Thời hạn xác nhận OTP | Domain Policy | Thời gian tối đa từ lúc tạo lệnh tới lúc khách nhập đúng OTP: 3 phút; quá hạn thì lệnh sang `CANCELLED`. | Mới ở Bước 2 (vòng đời `TRANSFER_ORDER`). |

## Bất biến (Mục 6)

| Mã luật | Phát biểu (biểu thức hoặc ràng buộc) | Thực thể chịu chi phối | Hệ quả khi vi phạm |
| :--- | :--- | :--- | :--- |
| `INV-PAYMENT-01` | `DAILY_SPENT + transfer_amount <= DAILY_LIMIT` khi nhận một lệnh mới. | `TRANSFER_ORDER` | Từ chối lệnh, báo vượt hạn mức ngày. |
| `INV-PAYMENT-02` | Lệnh chỉ được gửi sang Mạng Liên ngân hàng khi đang ở `FUNDS_HELD`. | `TRANSFER_ORDER` | Không gửi lệnh chưa phong tỏa được tiền. |
| `INV-PAYMENT-03` | Lệnh ở `SENT` không được khách hủy; chỉ kết quả của đối tác hoặc kết luận đối soát đóng được lệnh. | `TRANSFER_ORDER` | Từ chối yêu cầu hủy, báo lệnh đang xử lý. |
| `INV-PAYMENT-04` | Lệnh ở `COMPLETED`, `FAILED` hoặc `CANCELLED` không đổi trạng thái nữa. | `TRANSFER_ORDER` | Bỏ qua kết quả đến muộn, ghi nhận để đối soát. |

## Bảng Quyết định (Mục 6)

### `DT-PAYMENT-01` — Lệnh có hợp lệ để nhận không?

| Tài khoản nguồn thuộc khách | Khách hàng ở `ACTIVE` | Còn trong `DAILY_LIMIT` | Tài khoản đích khác tài khoản nguồn | Kết quả |
| :--- | :--- | :--- | :--- | :--- |
| Có | Có | Có | Có | Nhận lệnh, gửi OTP |
| Không | — | — | — | Từ chối: không có quyền trên tài khoản nguồn |
| Có | Không | — | — | Từ chối: khách hàng đang bị tạm ngưng |
| Có | Có | Không | — | Từ chối: vượt hạn mức ngày |
| Có | Có | Có | Không | Từ chối: tài khoản đích trùng tài khoản nguồn |
