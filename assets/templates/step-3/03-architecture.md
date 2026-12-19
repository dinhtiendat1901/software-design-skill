# Bước 3 — Kiến trúc tổng thể (HLD)

> Quyết định kiến trúc: [adr.md](adr.md) · Bản đồ vùng: [02-domains.md](02-domains.md) · Câu hỏi treo: [open-questions.md](open-questions.md) · Trạng thái: [README](README.md)

## Phương án đang cân nhắc (3.1)

<!-- Chỉ có trong lúc chờ người dùng chọn ở 3.1. Ô phụ thuộc trục neo chưa biết thì gắn [Giả định].
Chọn xong thì thay mục này bằng danh sách container đã chốt; bảng đánh đổi đi vào ADR (cột Phương án
đã loại). Chỗ trống của mục thuộc bước con chưa làm cứ để nguyên: script không báo. -->

| Phương án | Các container | Lợi thế nhận được | Cái giá phải chấp nhận | Bối cảnh phù hợp |
| :--- | :--- | :--- | :--- | :--- |
| {{Phương án tinh gọn (khuyến nghị)}} | {{…}} | {{…}} | {{…}} | {{…}} |
| {{Phương án phân tán}} | {{…}} | {{…}} | {{…}} | {{…}} |

## Sơ đồ khối thực thi — `C4Container` (Mục 2, 3, 4)

```mermaid
%%{init: {"c4": {"diagramMarginX": 20, "c4ShapeMargin": 40}}}%%
C4Container
    title Sơ đồ khối thực thi — {{Tên hệ thống}}

    %% Giữ đủ Person và System_Ext của 01-context.md, cùng nhãn hiển thị.
    Person(actor1, "{{Tên vai trò}}", "{{Mục đích}}")

    %% Container điền SAU khi người dùng chọn ở 3.1 (ContainerDb ở 3.2); trước đó chỉ chép Person, System_Ext.
    %% Hàng trên: kho dữ liệu và giao diện. Hàng dưới: các tiến trình; tiến trình gọi ra ngoài đứng cuối.
    %% Mô tả ghi Module: … (container chạy mã) hay Schema: … (kho gốc); kho phụ trợ nêu dữ liệu nó giữ.
    System_Boundary(b0, "{{Tên hệ thống}}") {
        ContainerDb(db, "{{CSDL chính}}", "{{Hệ quản trị}}", "Schema: {{ma_vung_1, ma_vung_2, ma_vung_3}}")
        Container(web, "{{Ứng dụng giao diện}}", "{{Công nghệ}}", "{{Ai dùng, để làm gì}}")
        Container(worker, "{{Tiến trình nền}}", "{{Công nghệ}}", "Module: {{MÃ_VÙNG_3}}; {{việc nền}}")
        Container(api, "{{Core API}}", "{{Công nghệ}}", "Module: {{MÃ_VÙNG_1, MÃ_VÙNG_2}}")
    }

    %% Khung hệ thống ngoài khai báo SAU System_Boundary; hệ thống nhận nhiều mũi tên nhất đứng đầu.
    Boundary(bx, "Hệ thống bên ngoài", "Ngoài phạm vi") {
        System_Ext(ext1, "{{Tên hệ thống ngoài}}", "{{Vai trò của nó}}")
    }

    %% Mọi Rel có tham số thứ 4 là giao thức.
    Rel(actor1, web, "{{Thao tác}}", "HTTPS")
    Rel(web, api, "{{Gọi nghiệp vụ}}", "JSON/HTTPS")
    Rel(api, db, "{{Đọc ghi theo schema}}", "SQL/TCP")
    Rel(worker, db, "{{Quét Outbox, hết hạn}}", "SQL/TCP")
    Rel(worker, ext1, "{{Gửi yêu cầu}}", "{{Giao thức}}")

    %% Rel từ Person, tới hay từ System_Ext: $offsetY="-40". N = số khối hàng trên, ≥ số Person, số System_Ext, 2–4.
    %% Sau khi điền, chạy script render rồi dời từng nhãn bị báo chồng (bước 30–60).
    UpdateRelStyle(actor1, web, $offsetY="-40")
    UpdateRelStyle(worker, ext1, $offsetY="-40")
    UpdateLayoutConfig($c4ShapeInRow="2", $c4BoundaryInRow="1")
```

## Cư trú & cô lập dữ liệu theo vùng (Mục 2, 3)

| Mã vùng | Vai trò | Container thực thi | Lưu trữ gốc & vách ngăn | Kho phụ trợ & ràng buộc biên |
| :--- | :--- | :--- | :--- | :--- |
| `{{MÃ_VÙNG}}` | {{Core}} | {{Tên container (module …)}} | {{Tên ContainerDb}} → schema `{{ma_vung}}` | {{Không / kho phụ trợ + lý do}} |

Luật biên dữ liệu: khối _REF chỉ giữ định danh tham chiếu; cấm khóa ngoại xuyên schema, cấm JOIN hay
ghi thẳng vào bảng của vùng khác.

## Ma trận giao tiếp, chịu lỗi & mầm Nhóm 3 (Mục 4)

| Kênh / Bài toán | Cấp ranh giới & cơ chế | Mẫu hình chịu lỗi & nhất quán | Mầm Nhóm 3 & bàn giao Bước 4 |
| :--- | :--- | :--- | :--- |
| `{{NGUỒN → ĐÍCH}}` — {{tóm tắt}} | {{In-Process / Inter-Container / External}} — {{cơ chế}} | {{Mẫu hình}} | {{TÊN_MẦM tại schema … / Không}} |
