# (nháp, đang làm) Lựa chọn tự quyết khi triển khai Bước 3

1. Bố cục C4Container: Person → Boundary "Hệ thống bên ngoài" (khai báo TRƯỚC System_Boundary) → System_Boundary (UI → API → Worker → kho dữ liệu) → Rel; UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="2"). Chọn bằng chấm điểm 144 cấu hình × 3 sơ đồ (ngân hàng 2+2, nha khoa 4+3, nhà xe 4+3): tổng 9 chồng, ít nhất. Không có bộ offset chung nào giúp đáng kể → sửa từng nhãn theo script render, bước 30–60.
2. Script render: coi nhãn Rel + chữ giao thức "[HTTPS]" là một khối; dùng g.c4-shape làm hộp (bắt được mũi tên xuyên hình trụ CSDL).
