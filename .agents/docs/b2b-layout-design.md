# Thiết kế Layout B2B Website — Saigon Trade (`b2b_trade_portal`)

> **Mô hình:** Trade Desk & Corporate Gateway (Hybrid B2B)  
> **Nền tảng:** Odoo 19 (`website`, `website_sale`, `stock`)  
> **Nhận diện thương hiệu:** `brand-kit/BRAND.md` (Saigon Crimson `#b81e20`, Maritime Navy `#1f425d`, Pure White `#ffffff`, Soft Alabaster `#f7f7f7`, Light Hairline `#ebebeb`, bo góc `3px–5px`)

---

## 1. Tóm tắt định hướng & Yêu cầu

- **Mục tiêu:** Tách biệt hoàn toàn trải nghiệm B2B khỏi giao diện web bán lẻ / e-commerce (lưới ảnh vuông 1:1, giá bán lẻ, giỏ hàng).
- **Phạm vi:** Toàn bộ 3 điểm chạm chính của hành trình B2B:
  1. Trang chủ B2B (`/`)
  2. Trang Sàn giao thương (`/shop`)
  3. Trang Chi tiết tin đăng (`/shop/<product>`)
- **Đối tượng sử dụng:** Doanh nghiệp xuất nhập khẩu, nhà phân phối, đại lý, nhân viên thu mua và đối tác logistics.
- **Chuyển đổi chính (CTA):** Gửi Yêu cầu báo giá (RFQ) và Liên hệ trực tiếp (Hotline / Zalo / Form tư vấn).
- **Ngoài phạm vi:** Không có giỏ hàng, không thanh toán online, không hiển thị giá bán lẻ B2C.

### Giả định & Yêu cầu phi chức năng
- **Hiệu năng:** Phân trang 20–30 tin/trang trên `/shop`, dùng `image_512` cho thumbnail và `_read_group` cho bộ đếm `trade_type`.
- **Quy mô:** Hỗ trợ hàng trăm đến hàng nghìn tin đăng (`sell`, `buy`, `transport`) và nhiều danh mục ngành hàng mà không vỡ bố cục.
- **Bảo mật:** Khách vãng lai chỉ xem tin đã xuất bản và thông tin công ty công khai (`company_partner_id`); các endpoint `/shop/cart*` tiếp tục bị chặn.
- **Responsive:** Tối ưu cho màn hình rộng (Desktop) và tự động thu gọn mượt trên Mobile (`< 768px`).
- **Bảo trì:** Tái sử dụng QWeb templates, SCSS (`b2b_portal.scss`) và controller `B2BWebsiteSale` chuẩn Odoo 19.

---

## 2. Hệ thống Header chung & Trang chủ B2B (`/`)

### 2.1. Header 2 tầng (Dùng chung toàn site)
- **Tầng 1 (Saigon Crimson `#b81e20`, cao ~68px):**
  - Trái: Logo `header-logo.webp`.
  - Giữa: Thanh tìm kiếm B2B tích hợp bộ chọn phạm vi (*Tất cả / Cần bán / Cần mua / Vận tải*) ngay cạnh ô nhập từ khóa.
  - Phải: Hotline `0939 632 525` + nút CTA phụ `Nhận tư vấn` (`#840305`). Ẩn hoàn toàn icon giỏ hàng.
- **Tầng 2 (Maritime Navy `#1f425d`, cao ~44px):**
  - Điều hướng chính: `Trang chủ`, `Sàn giao thương`, `Cần bán`, `Cần mua`, `Vận tải`, `Về Saigon Trade` kèm badge đếm số tin trực tiếp.

### 2.2. Bố cục Trang chủ (`/`) — 5 khối dọc xen kẽ `#ffffff` và `#f7f7f7`
1. **Hero Banner (Full-bleed):** Ảnh `hero-container-ship.webp` phủ scrim Navy `rgba(31, 66, 93, 0.65)`, tiêu đề giải pháp thâm nhập thị trường Việt Nam cùng 2 nút CTA: `Khám phá Sàn B2B` (`#b81e20`) và `Gửi nhu cầu tìm nguồn` (viền trắng).
2. **Thanh Chỉ Số Sàn (Trade Pulse Bar):** 3 thẻ ngang hiển thị số lượng tin đang hoạt động của **Cần bán / Cần mua / Dịch vụ Vận tải**, bấm vào nhảy thẳng tới tab tương ứng trên `/shop`.
3. **Bảng Tin Giao Thương Nổi Bật (2 cột tách biệt):**
   - Cột trái: **Nguồn hàng Cần bán mới nhất** (4–5 dòng tin rút gọn: Tên hàng, Xuất xứ, Doanh nghiệp).
   - Cột phải: **Nhu cầu Cần mua & Vận tải gấp** (ưu tiên tin có tag `Đơn hàng gấp`).
4. **Năng lực & Hệ thống Phân phối Saigon Trade:** 3–4 thẻ giá trị cốt lõi (kết nối đại lý, tối ưu chi phí, logistics trọn gói), nền `#ffffff`, bo góc `5px`, đổ bóng nhẹ.
5. **Khối Nhận Tư Vấn Nhanh & Footer:** Form 3 trường gọn (`Tên doanh nghiệp`, `Số điện thoại / Email`, `Nhu cầu: Mua / Bán / Vận tải`) + Footer `#f3f3f3` với emblem `footer-logo.webp`.

---

## 3. Trang Sàn Giao Thương (`/shop`) — Sidebar Lọc & Trade Row

Loại bỏ lưới 5 cột ảnh vuông giống bán lẻ, chuyển sang bố cục **2 cột chuyên biệt (Sidebar 260px + Main Feed)**:

### 3.1. Thanh công cụ đầu trang sàn
- Tabs phân loại giao dịch: `Tất cả` | `Cần bán` | `Cần mua` | `Vận tải` (kèm bộ đếm `b2b_trade_counts`).
- Nút gạt chế độ xem (View Switcher): **Danh sách ngang (mặc định B2B)** / **Lưới 3 cột**.
- Sắp xếp: `Mới nhất`, `Xem nhiều nhất`, `Đơn hàng gấp`.

### 3.2. Sidebar lọc bên trái (`260px`, thành Offcanvas Drawer trên Mobile)
- **Ngành hàng (`public_categ_ids`):** Danh sách dọc có đếm số tin.
- **Thẻ nhanh (`product.tag`):** Nổi bật nút lọc `Đơn hàng gấp` (`#b81e20`) và các tag tiêu chuẩn/chứng nhận.
- **Xuất xứ (`origin_country_id`):** Lọc theo quốc gia/vùng miền (bổ sung tham số `country_id` trên `B2BWebsiteSale`).

### 3.3. Thẻ Tin Giao Thương Ngang — Trade Row (Main Feed)
Mỗi tin hiển thị dạng hàng ngang (card `#ffffff`, viền `#ebebeb`, radius `5px`, padding `16px`):
- **Trái (`120×120px`):** Ảnh `image_512` (radius `3px`) + badge loại tin (`Cần bán` / `Cần mua` / `Vận tải`).
- **Giữa (Thông tin B2B cốt lõi):**
  - Dòng meta: Tên doanh nghiệp (`company_partner_id`) + Quốc kỳ & mã quốc gia (`origin_country_id`) + Ngày đăng.
  - Tiêu đề tin đăng (tối đa 2 dòng) + `badge_label` (*Đơn hàng gấp*, *OEM*, *FCL*...).
  - Mô tả tóm tắt 1–2 dòng (`description_sale` hoặc quy cách ngắn).
- **Phải (Cột hành động `180px`):**
  - Lượt xem (`view_count`) + Trạng thái (*Đang mở giao dịch*).
  - Nút chính `#b81e20`: **Yêu cầu báo giá** (mở modal RFQ) + link phụ `Xem chi tiết`.

---

## 4. Trang Chi Tiết Tin Đăng (`/shop/<product>`) & Luồng RFQ

Bố cục **2 cột bất đối xứng (7:5)** trên nền `#f7f7f7`:

- **Breadcrumb B2B:** `Trang chủ > Sàn giao thương > [Loại giao dịch] > [Ngành hàng] > Tên tin`.
- **Cột Trái (7/12 — Hồ sơ hàng hóa / nhu cầu):**
  1. Thư viện ảnh sản phẩm (radius `5px`, bỏ hiệu ứng zoom bán lẻ).
  2. **Bảng Thông Số Thương Mại (Spec Table):** Trình bày dạng bảng 2 cột sọc nhạt gồm: Loại giao dịch (`trade_type`), Xuất xứ (`origin_country_id`), Ngành hàng, Ngày cập nhật, Lượt quan tâm (`view_count`) — sẵn sàng mở rộng MOQ, Incoterms, Cảng đi/đến.
  3. Mô tả chi tiết & Yêu cầu kỹ thuật.
- **Cột Phải (5/12 — Sticky Card: Đối tác & RFQ):**
  1. **Thẻ Doanh Nghiệp (`company_partner_id`):** Tên công ty, quốc gia, thông tin đối tác.
  2. **Khối Hành Động Chính (thay thế Giá & Giỏ hàng):**
     - Nút lớn `#b81e20`: **Gửi Yêu Cầu Báo Giá (RFQ)** — mở Form/Modal tại chỗ để gửi yêu cầu gắn với tin đăng.
     - Nút phụ viền `#1f425d`: **Gọi Hotline `0939 632 525`** / **Kết nối Zalo**.
- **Cuối trang:** Khối **Tin giao thương cùng ngành / cùng loại (`trade_type`)** dạng 4 thẻ ngang gọn.

---

## 5. Kiến trúc Kỹ thuật Odoo 19, Ngoại lệ & Kiểm thử

- **Controllers (`b2b_trade_portal/controllers/main.py`):**
  - Mở rộng `B2BWebsiteSale`: bổ sung route `/` (hoặc kế thừa `website.homepage`) truyền `b2b_trade_counts` và tin mới nhất theo `trade_type`; hỗ trợ lọc `country_id`; xử lý submit form RFQ / Tư vấn cho `public` user.
  - Giữ nguyên `B2BCart` chặn `/shop/cart`, `/shop/cart/add`, `/shop/cart/quick_add`, `/shop/cart/update`.
- **Templates (`b2b_trade_portal/views/website_templates.xml`):**
  - Chia tách rõ các template cho `homepage`, `b2b_products_shop_page` (Sidebar + Trade Row / Grid toggle) và `b2b_product_detail_page`.
- **Styling (`b2b_trade_portal/static/src/scss/b2b_portal.scss`):**
  - Tuân thủ hệ màu & bo góc từ `brand-kit`, thay thế lưới 5 cột `b2b_grid_5col` mặc định bằng `b2b_trade_row` và layout 2 cột.
- **Xử lý Ngoại lệ (Edge Cases):**
  - Tin thiếu ảnh hoặc thiếu `company_partner_id` / `origin_country_id`: dùng ảnh placeholder ngành hàng và ẩn mượt các badge trống.
  - Truy cập trực tiếp `/shop/cart`: redirect `/shop` (HTTP) và trả `Forbidden` (JSON-RPC).
  - Mobile (`< 768px`): Sidebar lọc thu gọn thành Offcanvas Bootstrap 5; Trade Row xếp dọc gọn gàng.
- **Kiểm thử (`b2b_trade_portal/tests/test_b2b_website.py`):**
  - Kiểm tra HTTP 200 cho `/`, `/shop`, các tab `trade_type=sell|buy|transport` và trang chi tiết.
  - Xác nhận không có nút giỏ hàng / giá bán lẻ trên DOM; `/shop/cart` redirect về `/shop`.
  - Kiểm tra luồng gửi form RFQ / Tư vấn hoạt động ổn định với `public` user.
