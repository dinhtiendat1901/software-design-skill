# Mục tiêu

Thiết kế xong cả 4 bước cho sàn thương mại điện tử đồ thủ công: tới khi Claude báo Bước 4 đã được duyệt
và hồ sơ thiết kế đã khép.

# Dữ kiện dự án

Bạn là giám đốc sản phẩm của "Chợ Thủ Công", một sàn thương mại điện tử nhiều người bán, chuyên đồ thủ công
Việt Nam (gốm, mây tre, thổ cẩm, tranh). Sàn đang chạy bằng một website cũ chắp vá; công ty muốn xây lại hệ
thống mới từ đầu, quy mô lớn, nhiều đội phát triển song song.

**Người dùng**
- **Người mua:** tạo tài khoản (email hay số điện thoại), tìm và mua hàng, theo dõi đơn, đánh giá sản phẩm,
  yêu cầu trả hàng.
- **Người bán (chủ gian hàng):** đăng ký gian hàng, nộp giấy tờ để sàn duyệt (CCCD hay giấy phép kinh
  doanh), đăng sản phẩm, quản lý tồn kho, xử lý đơn, xem doanh thu và tiền được chi trả.
- **Nhân viên vận hành sàn:** duyệt gian hàng và sản phẩm, xử lý vi phạm, tạo chương trình khuyến mãi của
  sàn.
- **Nhân viên chăm sóc khách hàng:** xử lý khiếu nại và yêu cầu trả hàng, phân xử giữa người mua và người
  bán.
- **Kế toán sàn:** đối soát tiền thu hộ, tính phí sàn, duyệt chi trả cho người bán, xuất hóa đơn.

**Mua bán**
- Sản phẩm có biến thể (màu, kích thước), mỗi biến thể có giá và tồn kho riêng. Người bán tự quản lý tồn
  kho; đặt hàng phải giữ tồn kho, không bán quá số có.
- Một giỏ hàng có hàng của nhiều gian hàng; khi đặt, tách thành mỗi gian hàng một đơn con, thanh toán một
  lần cho cả giỏ.
- Thanh toán: VNPay, MoMo, hay COD (trả tiền khi nhận hàng). Tiền người mua trả được sàn giữ, chỉ chi trả
  cho người bán sau khi người mua nhận hàng 7 ngày mà không khiếu nại.
- Vận chuyển qua GHN và GHTK: sàn tạo vận đơn qua API của họ, nhận cập nhật trạng thái giao hàng; phí ship
  tính theo bảng giá của hãng.
- Trả hàng trong 7 ngày sau khi nhận nếu hàng lỗi hay sai mô tả; CSKH phân xử; hoàn tiền về phương thức
  thanh toán gốc (COD thì chuyển khoản).

**Khuyến mãi và đánh giá**
- Voucher của sàn và voucher của từng gian hàng; giảm theo phần trăm hay số tiền, có điều kiện đơn tối
  thiểu, giới hạn lượt dùng. Một đơn dùng tối đa một voucher sàn và một voucher gian hàng.
- Flash sale theo khung giờ, giá giảm và số lượng giới hạn; rất đông người tranh mua cùng lúc.
- Người mua đánh giá 1–5 sao kèm ảnh sau khi nhận hàng; người bán được trả lời đánh giá một lần.

**Tiền của người bán**
- Phí sàn 8% giá trị đơn (không tính ship). Chi trả cho người bán mỗi tuần vào thứ Hai, chuyển khoản qua
  ngân hàng; kế toán duyệt trước khi chi.
- Xuất hóa đơn điện tử cho phí sàn qua nhà cung cấp hóa đơn điện tử (VNPT Invoice).

**Thông báo:** email và Zalo OA cho người mua và người bán (đặt hàng, giao hàng, chi trả…).

**Hệ thống ngoài:** VNPay, MoMo, GHN, GHTK, VNPT Invoice, Zalo OA, dịch vụ gửi email, ngân hàng chi trả
(chuyển khoản theo lô).

**Quy mô:** khoảng 3.000 gian hàng, 200.000 sản phẩm, 20.000 đơn mỗi ngày, gấp 10 lần lúc flash sale. 4 đội
phát triển (mỗi đội 4–5 người), mỗi đội phụ trách một nhóm tính năng.

**Công nghệ:** các đội quen Java (Spring Boot) và PostgreSQL; đã dùng Kafka và Redis; chạy trên Kubernetes
của công ty.

**Ngoài phạm vi:** quảng cáo trả phí cho người bán, livestream bán hàng, ứng dụng di động riêng (web dùng
tốt trên điện thoại là đủ), bán hàng xuyên biên giới.

**Tên gọi bạn hay dùng:** "người mua", "người bán", "gian hàng", "đơn hàng", "đơn con", "voucher",
"chi trả", "phí sàn".
