# Bước 2 — Mục 1: Bản đồ vùng nghiệp vụ

> Vùng: thư mục [domains/](domains/) · Thuật ngữ: [Từ điển](glossary.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

## 1A. Ranh giới vùng & chủ quyền thực thể

Mỗi khung là một vùng nghiệp vụ, bên trong là các thực thể Nhóm 1 mà vùng đó giữ quyền ghi gốc.
Mỗi thực thể nằm trong đúng một khung. Sơ đồ này không có mũi tên.

```mermaid
flowchart TB
    subgraph LEDGER["Vùng Tài khoản & Sổ cái (Core)"]
        ACCOUNT[("ACCOUNT")]
        LEDGER_ENTRY[("LEDGER_ENTRY")]
    end
    subgraph PAYMENT["Vùng Điều phối Chuyển tiền (Core)"]
        TRANSFER_ORDER[("TRANSFER_ORDER")]
    end
    subgraph PROFILE["Vùng Hồ sơ Khách hàng & Danh bạ (Supporting)"]
        CUSTOMER[("CUSTOMER")]
        BENEFICIARY[("BENEFICIARY")]
    end
    subgraph RECON["Vùng Đối soát (Supporting)"]
        RECON_BATCH[("RECON_BATCH")]
    end
```

## 1B. Trao đổi thông tin giữa các vùng

Mỗi nút là một vùng. Chiều mũi tên là vùng chủ động gửi yêu cầu hoặc thông báo; phản hồi đi kèm
không vẽ thêm mũi tên ngược.

```mermaid
flowchart LR
    PAYMENT["Vùng Điều phối Chuyển tiền"]
    PROFILE["Vùng Hồ sơ Khách hàng & Danh bạ"]
    LEDGER["Vùng Tài khoản & Sổ cái"]
    RECON["Vùng Đối soát"]

    PAYMENT -- "Tra trạng thái khách, hạn mức ngày, người thụ hưởng" --> PROFILE
    PAYMENT -- "Phong tỏa, quyết toán, giải tỏa tiền" --> LEDGER
    RECON -- "Lấy lệnh trong kỳ, gửi kết luận lệnh treo" --> PAYMENT
    RECON -- "Lấy bút toán và khoản giữ trong kỳ" --> LEDGER
```

## Hồ sơ Vùng

| Mã vùng | Tên vùng | Vai trò | Trách nhiệm cốt lõi & bất biến bảo vệ | Phạm vi loại trừ (không thuộc vùng này) |
| :--- | :--- | :--- | :--- | :--- |
| `LEDGER` | Vùng Tài khoản & Sổ cái | Core | Giữ `ACCOUNT`, phong tỏa tạm và ghi bút toán `LEDGER_ENTRY`; số dư khả dụng không bao giờ âm; báo biến động số dư cho khách qua Cổng Thông báo (SMS/Push). | Không quyết định lệnh có được gửi đi hay không; không nói chuyện với Mạng Liên ngân hàng. |
| `PAYMENT` | Vùng Điều phối Chuyển tiền | Core | Nhận lệnh, kiểm hạn mức ngày, gửi OTP xác nhận qua Cổng Thông báo (SMS/Push), điều phối vòng đời `TRANSFER_ORDER` giữa sổ cái và Mạng Liên ngân hàng. | Không trực tiếp cộng trừ số dư; mọi thay đổi tiền đều ủy thác cho vùng `LEDGER`. |
| `PROFILE` | Vùng Hồ sơ Khách hàng & Danh bạ | Supporting | Giữ hồ sơ `CUSTOMER` đã mở tại quầy, hạn mức ngày đang áp dụng và danh bạ `BENEFICIARY`. | Không định danh hay mở hồ sơ khách hàng (làm tay tại quầy); không giữ số dư. |
| `RECON` | Vùng Đối soát | Supporting | Đối chiếu lệnh, bút toán và báo cáo của Mạng Liên ngân hàng theo ngày; quản lý hồ sơ sai lệch tới khi có kết luận. | Không can thiệp lệnh đang chạy trong ngày; không tự sửa số dư mà gửi kết luận cho vùng `PAYMENT`. |
