# Bước 3 — Kiến trúc tổng thể (HLD)

> Quyết định kiến trúc: [adr.md](adr.md) · Bản đồ vùng: [02-domains.md](02-domains.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

Phương án người dùng chọn ở 3.1: Modular Monolith chạy thành hai tiến trình, **Online Core API** và
**Background Worker**, dùng chung một cụm PostgreSQL tách schema theo vùng (`ADR-01`, `ADR-02`).

## Sơ đồ khối thực thi — `C4Container` (Mục 2, 3, 4)

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Container
    title Sơ đồ khối thực thi — Hệ thống Thanh toán & Sổ cái

    Person(customer, "Khách hàng", "Chủ tài khoản khởi tạo giao dịch và tra cứu biến động số dư")
    Person(opsStaff, "Nhân viên Đối soát", "Theo dõi giao dịch treo và xử lý sai lệch cuối kỳ")

    System_Boundary(b0, "Hệ thống Thanh toán & Sổ cái") {
        ContainerDb(db, "CSDL chính", "PostgreSQL", "Schema: payment, ledger, profile, recon")
        Container(custApp, "Ứng dụng khách hàng", "TypeScript, Web/Mobile", "Tạo lệnh chuyển tiền, xem số dư")
        Container(opsWeb, "Bàn làm việc đối soát", "TypeScript, Web", "Xử lý hồ sơ sai lệch")
        Container(worker, "Background Worker", "Kotlin, Spring Boot", "Module: RECON, LEDGER; quét HOLD_TTL; chuyển Outbox")
        Container(api, "Online Core API", "Kotlin, Spring Boot", "Module: PAYMENT, LEDGER, PROFILE, RECON")
    }

    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(interbank, "Mạng Liên ngân hàng", "Định tuyến và quyết toán giao dịch ra ngân hàng ngoài")
        System_Ext(notifySvc, "Cổng Thông báo (SMS/Push)", "Phát mã xác thực và thông báo biến động số dư")
    }

    Rel(customer, custApp, "Tạo lệnh, xem số dư", "HTTPS")
    Rel(opsStaff, opsWeb, "Xử lý sai lệch", "HTTPS")
    Rel(custApp, api, "Gọi nghiệp vụ", "JSON/HTTPS")
    Rel(opsWeb, api, "Tra cứu, ghi kết luận", "JSON/HTTPS")
    Rel(api, db, "Đọc ghi theo schema", "SQL/TCP")
    Rel(worker, db, "Quét Outbox, HOLD_TTL, lô đối soát", "SQL/TCP")
    Rel(api, interbank, "Gửi lệnh chuyển", "HTTPS/mTLS")
    Rel(worker, interbank, "Lấy báo cáo quyết toán", "SFTP")
    Rel(api, notifySvc, "Gửi OTP, báo biến động", "HTTPS")

    UpdateRelStyle(customer, custApp, $offsetY="-40")
    UpdateRelStyle(opsStaff, opsWeb, $offsetY="-40")
    UpdateRelStyle(worker, db, $offsetX="-80", $offsetY="0")
    UpdateRelStyle(worker, interbank, $offsetY="-40")
    UpdateRelStyle(api, interbank, $offsetY="-40")
    UpdateRelStyle(api, notifySvc, $offsetY="-40")
    UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

## Cư trú & cô lập dữ liệu theo vùng (Mục 2, 3)

| Mã vùng | Vai trò | Container thực thi | Lưu trữ gốc & vách ngăn | Kho phụ trợ & ràng buộc biên |
| :--- | :--- | :--- | :--- | :--- |
| `LEDGER` | Core | Online Core API (module `LEDGER`) + Background Worker (quét `HOLD_TTL`) | CSDL chính → schema `ledger` | Không. `CUSTOMER_REF`, `TRANSFER_ORDER_REF` chỉ giữ định danh. |
| `PAYMENT` | Core | Online Core API (module `PAYMENT`) | CSDL chính → schema `payment` | Không. Mọi thay đổi tiền ủy thác qua cổng module `LEDGER`. |
| `PROFILE` | Supporting | Online Core API (module `PROFILE`) | CSDL chính → schema `profile` | Không. |
| `RECON` | Supporting | Online Core API (module `RECON`, phục vụ bàn làm việc) + Background Worker (module `RECON`, đối soát cuối ngày) | CSDL chính → schema `recon` | Không. Dữ liệu trong kỳ nhận qua sự kiện Outbox, không đọc bảng của vùng khác. |

Luật biên dữ liệu: khối _REF chỉ giữ định danh tham chiếu; cấm khóa ngoại xuyên schema, cấm JOIN hay
ghi thẳng vào bảng của vùng khác.

## Ma trận giao tiếp, chịu lỗi & mầm Nhóm 3 (Mục 4)

| Kênh / Bài toán | Cấp ranh giới & cơ chế | Mẫu hình chịu lỗi & nhất quán | Mầm Nhóm 3 & bàn giao Bước 4 |
| :--- | :--- | :--- | :--- |
| `PAYMENT → PROFILE` — tra trạng thái khách, hạn mức ngày, người thụ hưởng | In-Process — cổng module `PROFILE`, chỉ đọc | Đọc tại lúc ghi lệnh; lỗi thì từ chối lệnh trước khi phong tỏa | Không |
| `PAYMENT → LEDGER` — phong tỏa, quyết toán, giải tỏa tiền | In-Process — cổng module `LEDGER` | Giao dịch ACID trong schema `ledger`, khóa dòng `ACCOUNT` khi xét `AVAILABLE_BALANCE` | Không; cơ chế khóa dòng vẽ ở Bước 4 |
| `RECON → PAYMENT` — lấy lệnh trong kỳ, gửi kết luận lệnh treo | In-Process (gửi kết luận, trong Online Core API) + Inter-Container — Async qua Outbox (lấy lệnh trong kỳ) | Transactional Outbox: sự kiện lệnh ghi cùng giao dịch nghiệp vụ, Worker chuyển sang `recon` | `OUTBOX_EVENT` tại schema `payment` |
| `RECON → LEDGER` — lấy bút toán và khoản giữ trong kỳ | Inter-Container — Async qua Outbox | Transactional Outbox như trên | `OUTBOX_EVENT` tại schema `ledger` |
| `PAYMENT → Mạng Liên ngân hàng` — gửi lệnh chuyển | External — HTTPS/mTLS, timeout ngắn, thử lại có trần cùng khóa chống trùng (số cụ thể chốt ở Bước 4) | Lệnh không có kết quả giữ ở `SENT`; khoản giữ hết `HOLD_TTL` chờ đối soát, không tự giải tỏa | `EXTERNAL_CALL_LOG` tại schema `payment` |
| `RECON → Mạng Liên ngân hàng` — nhận báo cáo quyết toán hằng ngày | External — tệp SFTP, Worker lấy sau `CUTOFF_WINDOW` | Thiếu tệp thì phiên đối soát chờ và báo Nhân viên Đối soát | Không |
| `PAYMENT → Cổng Thông báo (SMS/Push)` — gửi OTP, báo biến động số dư | External — HTTPS, Online Core API gọi ngay sau khi ghi giao dịch | Timeout ngắn, thử lại có trần; OTP không tới thì khách xin mã mới, lệnh hết hạn theo `OTP_WINDOW` | Không |
| `OQ-02` — chống tạo trùng lệnh khi ứng dụng gửi lại | Inter-Container — Sync JSON/HTTPS, khóa chống trùng ở biên API | Idempotent Receiver | `IDEMPOTENCY_RECORD` tại schema `payment` |
| `OQ-03` — phát hiện khoản giữ hết `HOLD_TTL` | Inter-Container — Worker quét định kỳ schema `ledger` qua cổng module `LEDGER` | Scheduled Sweeper | Không; chu kỳ quét chốt ở Bước 4 |
| `OQ-04` — kênh nhận báo cáo quyết toán | External — tệp SFTP hằng ngày (`ADR-05`) | Như dòng `RECON → Mạng Liên ngân hàng` | Không |
