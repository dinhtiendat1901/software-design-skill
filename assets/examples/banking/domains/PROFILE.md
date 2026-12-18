# Vùng Hồ sơ Khách hàng & Danh bạ (`PROFILE`) — Supporting

> Bản đồ vùng: [02-domains.md](../02-domains.md) · Từ điển Tầng 1: [glossary.md](../glossary.md) · Câu hỏi treo: [open-questions.md](../open-questions.md) · Trạng thái: [README](../README.md)

## Thực thể logic — `erDiagram` Chặng 2 (Mục 5)

```mermaid
erDiagram
    CUSTOMER ||--o{ BENEFICIARY : "lưu trong danh bạ"

    CUSTOMER {
        id customer_code "Nhóm 1: Mã khách hàng nghiệp vụ"
        string full_name "Họ tên theo hồ sơ mở tại quầy"
        money daily_limit "Hạn mức ngày đang áp dụng"
        enum status "ACTIVE, SUSPENDED"
    }
    BENEFICIARY {
        id beneficiary_ref "Nhóm 1: Mã mục danh bạ"
        string target_account_number "Số tài khoản thụ hưởng"
        string target_bank_code "Mã ngân hàng của người thụ hưởng"
        string display_alias "Tên gợi nhớ do khách đặt"
    }
```

## Quy trình nghiệp vụ (Mục 3)

Không có quy trình qua bộ lọc: thêm, sửa, xóa người thụ hưởng là thao tác một bước; hồ sơ, hạn mức
và trạng thái khách hàng do quầy giao dịch cập nhật (ngoài phạm vi).

## Vòng đời trạng thái (Mục 4)

Không có thực thể nào qua bộ lọc: `CUSTOMER.status` chỉ là cờ hai giá trị (xem `CUSTOMER_STATUS`).

## Từ điển Vùng — Tầng 2 (Mục 6)

Kế thừa [Tầng 1](../glossary.md), không chép lại khái niệm không đổi (`CUSTOMER`, `BENEFICIARY`,
`DAILY_LIMIT` giữ nghĩa Tầng 1).

| Thuật ngữ chuẩn | Tên hiển thị | Phân loại tại Vùng | Định nghĩa / Công thức logic trong Vùng | Nguồn gốc / Vết kế thừa |
| :--- | :--- | :--- | :--- | :--- |
| `CUSTOMER_STATUS` | Trạng thái khách hàng | Domain Concept | Cờ `ACTIVE` / `SUSPENDED` trên `CUSTOMER`; khách `SUSPENDED` không tạo được lệnh chuyển mới. | Mới ở Bước 2; cờ hai giá trị nên không vẽ vòng đời. |

## Bất biến (Mục 6)

| Mã luật | Phát biểu (biểu thức hoặc ràng buộc) | Thực thể chịu chi phối | Hệ quả khi vi phạm |
| :--- | :--- | :--- | :--- |
| `INV-PROFILE-01` | Mỗi `BENEFICIARY` thuộc đúng một `CUSTOMER`; khách khác không xem hay dùng được mục đó. | `BENEFICIARY`, `CUSTOMER` | Từ chối truy cập mục danh bạ của người khác. |
| `INV-PROFILE-02` | Một `CUSTOMER` không có hai `BENEFICIARY` trùng cả `target_account_number` và `target_bank_code`. | `BENEFICIARY` | Từ chối thêm mục trùng, chỉ ra mục đã có. |

## Bảng Quyết định (Mục 6)

Không có.
