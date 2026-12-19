# Bước 1 — Bối cảnh hệ thống & Thực thể hạt nhân

> Thuật ngữ: [Từ điển](glossary.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

## 1. Sơ đồ bối cảnh hệ thống

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Context
    title Sơ đồ bối cảnh — Hệ thống Thanh toán & Sổ cái

    Person(customer, "Khách hàng", "Chủ tài khoản khởi tạo giao dịch và tra cứu biến động số dư")
    Person(opsStaff, "Nhân viên Đối soát", "Theo dõi giao dịch treo và xử lý sai lệch cuối kỳ")

    System_Boundary(b0, "Ranh giới hệ thống (In-scope)") {
        System(ledgerSys, "Hệ thống Thanh toán & Sổ cái", "Quản lý tài khoản, kiểm soát số dư và điều phối lệnh chuyển tiền")
    }

    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(interbank, "Mạng Liên ngân hàng", "Định tuyến và quyết toán giao dịch chuyển tiền ra ngân hàng ngoài")
        System_Ext(notifySvc, "Cổng Thông báo (SMS/Push)", "Phát mã xác thực và thông báo biến động số dư tới thiết bị người dùng")
    }

    Rel(customer, ledgerSys, "Tạo lệnh chuyển tiền, xem số dư và lịch sử giao dịch")
    Rel(opsStaff, ledgerSys, "Tra cứu lô giao dịch và xử lý ngoại lệ đối soát")
    Rel(ledgerSys, interbank, "Gửi lệnh chuyển liên ngân hàng và nhận kết quả quyết toán")
    Rel(ledgerSys, notifySvc, "Yêu cầu gửi OTP và thông báo biến động số dư")

    UpdateRelStyle(customer, ledgerSys, $offsetY="-15")
    UpdateRelStyle(opsStaff, ledgerSys, $offsetY="-45")
    UpdateRelStyle(ledgerSys, interbank, $offsetY="-40")
    UpdateRelStyle(ledgerSys, notifySvc, $offsetY="0")
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

### Phạm vi

| Trong phạm vi (hệ thống tự động hóa / quản lý) | Ngoài phạm vi (ai / hệ thống nào làm thay) |
| :--- | :--- |
| Quản lý tài khoản thanh toán và số dư | Định danh và mở hồ sơ khách hàng — làm tay tại quầy giao dịch |
| Tiếp nhận, kiểm tra hạn mức và điều phối lệnh chuyển tiền | Định tuyến và quyết toán bù trừ giữa các ngân hàng — Mạng Liên ngân hàng |
| Quản lý danh bạ người thụ hưởng của khách hàng | Chuyển phát SMS/Push tới thiết bị — Cổng Thông báo (SMS/Push) |
| Công cụ tra cứu và xử lý ngoại lệ đối soát | Hạch toán kế toán tổng hợp — hệ thống kế toán hiện có của ngân hàng |

## 2. Thực thể hạt nhân — `erDiagram` Chặng 1

Bản nháp khái niệm, chỉ gồm thực thể kinh doanh cốt lõi. Sẽ được tái cấu trúc ở Chặng 2, sau khi
phân rã vùng nghiệp vụ.

```mermaid
erDiagram
    CUSTOMER ||--o{ ACCOUNT : "sở hữu"
    ACCOUNT ||--|| BALANCE : "ghi nhận số dư (nháp Chặng 1)"
    ACCOUNT ||--o{ TRANSFER_ORDER : "trích tiền từ"
    CUSTOMER ||--o{ BENEFICIARY : "quản lý danh bạ"
    BENEFICIARY ||--o{ TRANSFER_ORDER : "nhận tiền qua"

    CUSTOMER {
        string customer_code "Mã khách hàng nghiệp vụ"
    }
    ACCOUNT {
        string account_number "Số tài khoản"
        string currency "Loại tiền tệ"
    }
    BALANCE {
        money amount "Giá trị số dư khái niệm ban đầu"
    }
    TRANSFER_ORDER {
        string order_ref "Mã lệnh chuyển tiền"
        money transfer_amount "Số tiền chuyển"
    }
    BENEFICIARY {
        string target_account_number "Số tài khoản thụ hưởng"
    }
```
