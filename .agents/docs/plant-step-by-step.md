Với 3 thông tin chốt từ anh lead (Odoo 19, dữ liệu do nhân viên tự nhập nội bộ, và hiển thị trạng thái **Liên hệ**), bài toán đã gọn đi rất nhiều vì không phải xử lý luồng phân quyền hay form đăng tin cho khách bên ngoài.

Mình đã cấu trúc lại thành **bản kế hoạch 5 giai đoạn** dưới đây. Sa có thể dùng trực tiếp tài liệu này làm khung hướng dẫn để giao cho Agent triển khai tuần tự từng bước:

---

# KẾ HOẠCH TRIỂN KHAI GIAO DIỆN SÀN B2B TRÊN ODOO 19

## Tổng quan kiến trúc & Nguyên tắc triển khai

- **Nền tảng:** Odoo 19 (kế thừa trực tiếp từ bộ module lõi gồm Kho vận, Sản phẩm, Website và Thương mại điện tử).
- **Luồng dữ liệu:** Nhân viên nhập sản phẩm và quản lý tồn kho ở giao diện quản trị (Backend) -> Dữ liệu tự động đồng bộ ra trang cửa hàng (Frontend) -> Giao diện hiển thị theo bố cục lưới B2B và nút hành động chính là **Liên hệ** (ẩn giỏ hàng và thanh toán trực tuyến).
- **Tổ chức mã nguồn:** Đóng gói toàn bộ phần mở rộng trường dữ liệu và giao diện vào một Custom Addon riêng biệt để dễ bảo trì, không sửa trực tiếp vào lõi của Odoo 19.

---

## Giai đoạn 1: Khởi tạo môi trường & Cấu hình module lõi

**Mục tiêu:** Đảm bảo hệ thống Odoo 19 có đầy đủ nền tảng dữ liệu sản phẩm, kho và khung trang web trước khi tùy biến.

1. **Kích hoạt bộ 4 module chuẩn:** Cài đặt các module Quản lý kho (Inventory), Sản phẩm (Product), Website và Thương mại điện tử (eCommerce).
2. **Thiết lập cấu hình hiển thị giá/giỏ hàng mặc định:** Tắt tính năng thêm vào giỏ hàng và thanh toán online trong phần cấu hình Website để chuyển sang chế độ trưng bày thông tin và nhận liên hệ.
3. **Tạo cấu trúc danh mục & bộ lọc gốc:**

- Tạo 3 danh mục sản phẩm Website chính: **Cần mua**, **Cần bán**, **Vận tải**.
- Tạo bộ thẻ (Tags) hoặc thuộc tính lọc nhanh: **Đơn hàng lớn**, **Đơn hàng nhỏ**, **Đơn hàng gấp**.

4. **Nhập dữ liệu mẫu:** Tạo sẵn khoảng 15–20 sản phẩm thuộc đủ 3 danh mục trên, kèm ảnh đại diện tỷ lệ vuông và thông tin kho để phục vụ việc kiểm thử giao diện.

- **Tiêu chí hoàn thành:** Trang cửa hàng mặc định của Odoo hiển thị được danh sách 15–20 sản phẩm mẫu và lọc được theo danh mục.

---

## Giai đoạn 2: Mở rộng dữ liệu Sản phẩm (Backend)

**Mục tiêu:** Bổ sung các trường thông tin đặc thù của tin đăng B2B (theo mẫu tham chiếu) vào form nhập liệu của nhân viên.

1. **Kế thừa đối tượng Sản phẩm (Product Template):** Bổ sung các trường dữ liệu mới:

- **Tên đơn vị / Nhà cung cấp hiển thị:** Tên công ty hoặc bộ phận đăng tin.
- **Quốc gia / Thị trường:** Liên kết với danh mục quốc gia có sẵn của Odoo để tự động lấy tên nước và quốc kỳ.
- **Nhãn trạng thái nổi bật:** Nhãn ngắn hiển thị ở góc thẻ (ví dụ: B/L, Gấp, Mới).
- **Lượt xem:** Trường số đếm tự động tăng mỗi khi có người truy cập vào trang chi tiết sản phẩm.
- **Thông tin liên hệ phụ trách:** Số điện thoại, Zalo hoặc đầu mối kinh doanh phụ trách mặt hàng đó.

2. **Cập nhật giao diện nhập liệu Backend:** Đưa các trường vừa tạo vào một tab riêng (ví dụ: _Thông tin tin đăng B2B_) trên màn hình tạo sản phẩm để nhân viên dễ thao tác.

- **Tiêu chí hoàn thành:** Nhân viên vào tạo mới một sản phẩm có thể điền đầy đủ thông tin quốc gia, nhãn nổi bật, đầu mối liên hệ và lưu lại thành công.

---

## Giai đoạn 3: Xây dựng khung Header & Thanh điều hướng B2B

**Mục tiêu:** Thay thế thanh điều hướng mặc định của Odoo 19 bằng bố cục sàn giao dịch chuyên nghiệp như mẫu.

1. **Thiết kế lại Header tầng trên:**

- Bố trí Logo bên trái.
- Đặt thanh tìm kiếm kích thước lớn ở chính giữa, kết nối trực tiếp với bộ tìm kiếm sản phẩm của Odoo.
- Khu vực bên phải đặt nút hành động nhanh (ví dụ: _Gửi yêu cầu báo giá_ hoặc _Hotline hỗ trợ_) thay cho nút đăng tin của thành viên.

2. **Thiết kế thanh Menu danh mục chính (Nền xanh đậm):**

- Hiển thị các danh mục chính (**Cần mua**, **Cần bán**, **Vận tải**).
- Tích hợp bộ đếm tự động hiển thị tổng số sản phẩm đang xuất bản thuộc từng danh mục ngay bên dưới tên menu.

3. **Thiết kế thanh công cụ lọc phụ:**

- Đặt ngay phía trên lưới sản phẩm gồm các nút chuyển nhanh (**Đơn hàng lớn**, **Đơn hàng nhỏ**) ở bên trái và nút lọc **Đơn hàng gấp** ở bên phải.

- **Tiêu chí hoàn thành:** Thanh menu hiển thị đúng số lượng sản phẩm thực tế trong từng danh mục; bấm vào các nút lọc sẽ tải lại danh sách sản phẩm tương ứng.

---

## Giai đoạn 4: Tùy biến lưới tin đăng & Thẻ sản phẩm (Trang danh sách)

**Mục tiêu:** Chuyển đổi giao diện trang danh sách sản phẩm thành lưới 5 cột hiện đại, hiển thị đầy đủ thông số tin đăng và trạng thái **Liên hệ**.

1. **Điều chỉnh bố cục lưới (Grid Layout):**

- Thiết lập hiển thị 5 cột trên màn hình máy tính, tự động co giãn về 3 cột trên máy tính bảng và 1–2 cột trên điện thoại.
- Thiết kế khung thẻ (Card) bo góc nhẹ, viền mảnh và hiệu ứng nổi khối khi di chuột qua.

2. **Cấu trúc lại nội dung bên trong từng thẻ sản phẩm:**

- **Phần đầu thẻ:** Hiển thị tên đơn vị đăng, quốc kỳ kèm tên quốc gia ở bên trái; hiển thị nhãn trạng thái (nếu có) ở góc trên bên phải.
- **Phần giữa thẻ:** Ảnh sản phẩm tỷ lệ vuông (1:1), căn giữa và tự động cắt vừa khung để không bị méo ảnh.
- **Phần thân dưới:** Tiêu đề sản phẩm (giới hạn tối đa 2 dòng để các thẻ cao bằng nhau), thời gian đăng (hiển thị dạng tương đối như _Hôm nay_, _Hôm qua_ hoặc ngày đăng) và biểu tượng mắt kèm số lượt xem.
- **Phần chân thẻ:** Hiển thị nổi bật nhãn hoặc nút **Liên hệ** thay cho giá tiền, kết hợp với trạng thái kho (nếu nhân viên có bật hiển thị tình trạng sẵn hàng).

- **Tiêu chí hoàn thành:** Trang danh sách hiển thị đều 5 cột không bị lệch hàng khi tiêu đề dài ngắn khác nhau, toàn bộ sản phẩm đều hiển thị chữ **Liên hệ**.

---

## Giai đoạn 5: Tùy biến trang Chi tiết sản phẩm & Luồng Liên hệ

**Mục tiêu:** Hoàn thiện trải nghiệm khi khách hàng bấm vào xem một tin đăng cụ thể và muốn kết nối với công ty.

1. **Bố cục trang chi tiết:**

- Chia 2 cột chính: Bên trái là bộ sưu tập hình ảnh sản phẩm và thông số kỹ thuật chi tiết; bên phải là khung thông tin tóm tắt (Quốc gia, Thời gian đăng, Lượt xem, Tình trạng kho).
- Tự động tăng bộ đếm lượt xem mỗi lần trang được tải.

2. **Thiết kế cụm hành động "Liên hệ":**

- Đặt nút **Liên hệ ngay** nổi bật thay thế hoàn toàn nút mua hàng.
- Khi khách bấm vào nút **Liên hệ**, hệ thống mở ra một cửa sổ (Popup) hiển thị thông tin nhân viên phụ trách (Số điện thoại, Zalo, Email) hoặc một biểu mẫu để lại lời nhắn nhanh tạo thẳng cơ hội (Lead) về hệ thống Odoo.

3. **Kiểm thử tổng thể & Tối ưu hiệu năng:**

- Kiểm tra tốc độ tải ảnh, kiểm tra hiển thị trên các kích thước màn hình khác nhau và rà soát phân quyền để đảm bảo khách truy cập chỉ xem được các sản phẩm đã được nhân viên bấm xuất bản (Published).

- **Tiêu chí hoàn thành:** Bấm vào bất kỳ thẻ nào ở trang chủ đều mở ra trang chi tiết đầy đủ thông tin, lượt xem tăng lên và nút **Liên hệ** hoạt động trơn tru.

---

### Gợi ý cách Sa giao việc cho Agent

Sa có thể chia nhỏ quá trình làm việc với Agent theo đúng 5 giai đoạn trên:

- **Lượt 1:** Yêu cầu Agent tạo khung Custom Addon và hoàn thành **Giai đoạn 2** (mở rộng model Sản phẩm và view Backend). Sa kiểm tra trên giao diện quản trị thấy nhập liệu ổn rồi mới đi tiếp.
- **Lượt 2:** Yêu cầu Agent triển khai **Giai đoạn 3 & 4** (tùy biến giao diện Header, thanh đếm số lượng và lưới thẻ 5 cột ngoài trang cửa hàng).
- **Lượt 3:** Yêu cầu Agent hoàn thiện **Giai đoạn 5** (trang chi tiết, logic đếm lượt xem và popup nút Liên hệ).
