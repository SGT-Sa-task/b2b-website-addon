# b2b-portal Research

## Overview

Mở rộng addon `b2b_website` trên **Odoo 19** từ phạm vi **Homepage** thành một **Cổng giao thương B2B hoàn chỉnh (Saigon Trade B2B Portal)** gồm 4 luồng màn hình chính đã thiết kế trên Stitch (`projects/3986296712467890421`):
1. `SGT - Trang chủ (Homepage)`
2. `SGT - Trang sản phẩm cần bán`
3. `SGT - Trang sản phẩm cần mua`
4. `SGT - Trang công ty`

Đợt phát triển `b2b-portal` tập trung đồng thời vào 2 mục tiêu:
- **Gỡ bỏ phụ thuộc `website_sale`**, chuyển `b2b_website` sang nền tảng sạch `["website", "product"]` (loại bỏ giỏ hàng, thanh toán, `/shop` và tài nguyên eCommerce mặc định).
- **Xây dựng bộ Data Models, Backend Views, Security/ACL, Controllers và giao diện Frontend QWeb** đồng bộ **Saigon Trade Brand Kit** cho toàn bộ 4 màn hình Stitch, hoạt động **độc lập hoàn toàn** với addon cũ `b2b_trade_portal`.

---

## Problem Statement

1. **Ràng buộc `website_sale` không phù hợp nghiệp vụ B2B báo giá**: `b2b_website` hiện đang `depends: ["website", "website_sale"]` chỉ để mượn `product.public.category`, `is_published` và URL `/shop`. Trên thực tế, mô hình B2B Saigon Trade không có giỏ hàng/checkout mà dùng khoảng giá tham khảo, MOQ, bảng thông số kỹ thuật, tin Cần mua (RFQ) và form gửi báo giá/chào giá.
2. **Thiếu cấu trúc dữ liệu cho 3 màn hình mới từ Stitch**:
   - Trang **Cần bán** cần khoảng giá (`min–max`), đơn vị báo giá, thời hạn đăng, gallery nhiều ảnh và bảng thông số key-value.
   - Trang **Cần mua (RFQ)** cần thực thể riêng cho nhu cầu mua hàng (số lượng, khu vực giao nhận, hạn mở thầu, yêu cầu nhà cung cấp) và luồng tiếp nhận chào giá cạnh tranh từ nhà cung cấp.
   - Trang **Công ty** cần hồ sơ doanh nghiệp xác thực, năng lực nhà máy & kho vận, các tab *Sản phẩm*, *Catalog & Video*, *Tin tức*, *Ưu đãi* và form *Yêu cầu báo giá* trực tiếp.
3. **Thiếu luồng thu nhận & xử lý Lead/Báo giá thống nhất**: Cần phân tách rõ yêu cầu báo giá/tư vấn gửi từ Header, Trang Cần bán, Trang Công ty với hồ sơ chào giá gửi vào Tin Cần mua.

---

## User Stories / Use Cases

- **Khách mua hàng B2B (Public Visitor)**:
  - Duyệt danh mục (`b2b.category`), tìm kiếm từ khóa và lọc danh sách **Sản phẩm cần bán** (`/san-pham-can-ban`).
  - Xem chi tiết sản phẩm cần bán: gallery ảnh, khoảng giá tham khảo (chưa VAT), MOQ, bảng thông số kỹ thuật, thông tin nhà cung cấp (`Theo dõi`, `Xem SĐT` có kiểm soát) và gửi form **Nhận báo giá nhanh**.
  - Xem hồ sơ **Doanh nghiệp** (`/doanh-nghiep/<slug-id>`) với đầy đủ 5 tab (*Giới thiệu*, *Sản phẩm*, *Catalog & Video*, *Tin tức*, *Ưu đãi*) và gửi form **Yêu cầu báo giá** (chọn danh xưng Ông/Bà, chủ đề yêu cầu).
  - Bấm **NHẬN TƯ VẤN** trên Header ở bất kỳ trang nào để gửi yêu cầu tư vấn chung.
- **Nhà cung cấp (Public Visitor phản hồi RFQ)**:
  - Duyệt và xem chi tiết tin **Sản phẩm cần mua** (`/san-pham-can-mua/<slug-id>`) gồm số lượng cần mua, khu vực giao nhận, hạn tiếp nhận chào giá, yêu cầu kỹ thuật và doanh nghiệp mua.
  - Gửi hồ sơ qua nút **Gửi chào giá ngay** (lưu vào `b2b.buy.offer`).
- **Nhân viên vận hành / Tư vấn viên Saigon Trade (Backend User)**:
  - Quản trị tập trung danh mục `b2b.category`, sản phẩm Cần bán, tin Cần mua, hồ sơ công ty B2B (bao gồm Catalog/Video/Tin tức/Ưu đãi), từ khóa tìm kiếm và cấu hình tư vấn viên.
  - Tiếp nhận, phân công và cập nhật trạng thái xử lý cho từng `b2b.inquiry` và `b2b.buy.offer`.

---

## Technical Research

### Approach Options

1. **Phương án 1 (Đã chọn): Modular Domain Models trên `["website", "product"]`**
   - Bỏ `website_sale`, dùng `["website", "product"]`.
   - Tách riêng: Cần bán kế thừa `product.template` (+ `website.published.mixin`), Cần mua dùng model riêng `b2b.buy.request` + `b2b.buy.offer`.
   - Mô hình dữ liệu dạng **Structured-lite**: thêm `b2b.category`, `b2b.product.image`, `b2b.product.spec`, `b2b.company.content`, mở rộng `res.partner` và `b2b.promo.banner`, tách `b2b.inquiry`.
   - *Ưu điểm*: Schema sạch, không dính giỏ hàng/CSS/JS của `website_sale`, dễ bảo trì và mở rộng cho Portal User ở giai đoạn sau.
   - *Nhược điểm*: Cần refactor nhẹ code Homepage hiện có từ `product.public.category` và `/shop` sang `b2b.category` và `/san-pham-can-ban`.
2. **Phương án 2: Consolidated Minimalist dùng `ir.attachment`**
   - Giảm số lượng model con bằng cách lưu gallery ảnh/Catalog qua `Many2many('ir.attachment')`.
   - *Nhược điểm*: Phải quản lý kỹ cờ `public=True` trên `ir.attachment` để tránh lỗi 403 cho khách vãng lai; khó mở rộng metadata cho Video/Tin tức.
3. **Phương án 3: Tận dụng `product.attribute` + `website_blog` (hoặc giữ `website_sale`)**
   - *Nhược điểm*: Kéo theo nhiều module nặng (`website_blog`, `sale`, `payment`), cơ chế attribute/variant rườm rà không khớp nhu cầu nhập thông số tự do của B2B.

### Recommended Approach

Chọn **Phương án 1 (Modular Domain Models trên `["website", "product"]`)** như đã chốt tại [b2b-website-data-models-design.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/docs/b2b-website-data-models-design.md). Toàn bộ nghiệp vụ B2B tập trung trong `b2b_website`, độc lập với `b2b_trade_portal` cũ.

### Required Technologies

- **Odoo 19** (`depends: ["website", "product"]`):
  - Mixins web: `website.published.mixin` (cho `product.template`, `b2b.buy.request`), `_parent_store = True` (cho `b2b.category`).
  - Odoo 19 Backend Views: Dùng `<list>` (không dùng `<tree>`), dịch thuật qua `from odoo.tools.translate import _, html_translate`.
  - Quy tắc `res.partner` Odoo 19: Không tham chiếu `mobile` (chỉ dùng `phone` và `vat`).
  - Frontend: QWeb templates theo Brand Kit (`#b81e20`, `#840305`, `#1f425d`, container `1290px`, radius `3px`/`5px`), SCSS modular, JS `publicWidget` & OWL `BaseOptionComponent` (`website.website_builder_assets`) cho Snippet Options.
  - Tooling kiểm tra chất lượng theo `pyproject.toml`: `isort` (black profile, `line_length = 88`), `ruff` (E501), `pyright`/`pyrefly` (`odoo-stubs`).

### Data Requirements

Chi tiết đầy đủ nằm trong [b2b-website-data-models-design.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/docs/b2b-website-data-models-design.md), tóm tắt 4 nhóm model:

1. **Nhóm Trang chủ, Danh mục & Tư vấn**:
   - `b2b.category` *(mới — thay `product.public.category`)*
   - `b2b.search.keyword` *(cập nhật fallback URL sang `/san-pham-can-ban`)*
   - `b2b.promo.banner` *(thêm `badge_label`, `partner_id`, `show_on_homepage`)*
   - `res.users` *(kế thừa `is_b2b_consultant`, `b2b_consultant_title`)*
2. **Nhóm Sản phẩm Cần bán**:
   - `product.template` *(kế thừa + `website.published.mixin`, `b2b_is_sell_listing`, `b2b_category_ids`, `b2b_primary_category_id`, `b2b_company_id`, `b2b_is_featured_hero`, `b2b_hero_tagline`, `b2b_price_min/max/note`, `b2b_quote_unit_options`, `b2b_trade_scope`, `b2b_date_published/expiry`, `b2b_description_html`, giữ nguyên các trường Homepage cũ để tương thích)*
   - `b2b.product.image` *(mới — gallery đa ảnh)*
   - `b2b.product.spec` *(mới — bảng thông số kỹ thuật)*
3. **Nhóm Doanh nghiệp & Cần mua**:
   - `res.partner` *(kế thừa `is_b2b_company`, `b2b_is_published`, `b2b_verified`, `b2b_member_code`, `b2b_cover_image`, `b2b_slogan`, `b2b_industry`, `b2b_founded_year`, `b2b_joined_year`, `b2b_company_size`, `b2b_response_rate`, `b2b_follower_count`, `b2b_factory_capacity_html`, `b2b_factory_image`, `b2b_intro_html`, các `One2many`)*
   - `b2b.company.content` *(mới — `content_type`: `catalog` / `video` / `news`)*
   - `b2b.buy.request` *(mới — tin Cần mua RFQ)* + `b2b.buy.request.image` *(mới)*
   - `b2b.buy.offer` *(mới — chào giá NCC gửi vào tin Cần mua)*
4. **Nhóm Tương tác**:
   - `b2b.inquiry` *(mới — form Tư vấn Header, Báo giá nhanh SP, Yêu cầu báo giá Công ty với `salutation` & `subject_topic`)*

---

## UI/UX Considerations

- **Đồng bộ Header/Footer Brand Kit** (`b2b_website/views/layout/website_layout.xml`):
  - Cập nhật menu chính khớp Stitch: `Trang chủ` (`/`), `Sản phẩm cần bán` (`/san-pham-can-ban`), `Sản phẩm cần mua` (`/san-pham-can-mua`), `Doanh nghiệp` (`/doanh-nghiep`), `Khuyến mãi` (`/#b2b_promotions`), `Liên hệ` (`/#b2b_footer`), và nút `NHẬN TƯ VẤN` (mở modal gửi `b2b.inquiry` `consult`).
- **4 luồng trang chi tiết & danh sách**:
  - **Trang chủ (`/`)**: Giữ nguyên kiến trúc 5 Snippets kéo-thả + Style 1/2 switcher, trỏ dữ liệu về `b2b.category`, `product.template`, `b2b.promo.banner`, `b2b.search.keyword`.
  - **Cần bán (`/san-pham-can-ban` & `/san-pham-can-ban/<slug-id>`)**: Danh sách lọc theo danh mục/từ khóa + Trang chi tiết gồm gallery, khoảng giá, MOQ, bảng thông số, sidebar nhà cung cấp (`Theo dõi`, `Xem SĐT`, `Nhận báo giá nhanh`), sidebar tư vấn viên.
  - **Cần mua (`/san-pham-can-mua` & `/san-pham-can-mua/<slug-id>`)**: Danh sách tin RFQ + Trang chi tiết gồm ảnh tham khảo, số lượng, hạn tiếp nhận, khu vực giao nhận, yêu cầu nhà cung cấp, nút `Gửi chào giá ngay`.
  - **Doanh nghiệp (`/doanh-nghiep` & `/doanh-nghiep/<slug-id>`)**: Danh bạ công ty + Hồ sơ doanh nghiệp 5 tab (*Giới thiệu*, *Sản phẩm*, *Catalog & Video*, *Tin tức*, *Ưu đãi*) + sidebar form *Yêu cầu báo giá*.

---

## Integration Points

Các file hiện có trong `b2b_website/` chịu tác động khi chuyển bỏ `website_sale`:
1. [__manifest__.py](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/b2b_website/__manifest__.py): Đổi `depends` từ `["website", "website_sale"]` → `["website", "product"]`; bổ sung các file model, security, views, controllers, data, assets mới.
2. [website_layout.xml](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/b2b_website/views/layout/website_layout.xml): Xóa template `b2b_header_cart_link_hide` đang `inherit_id="website_sale.header_cart_link"`; cập nhật các link điều hướng `/shop` → `/san-pham-can-ban`, `/san-pham-can-mua`, `/doanh-nghiep`.
3. `b2b_website/models/product_public_category.py` & `b2b_website/views/backend/product_public_category_views.xml`: Thay thế bằng `b2b_category.py` và `b2b_category_views.xml`.
4. [product_template.py](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/b2b_website/models/product_template.py) & `views/backend/product_template_views.xml`: Bổ sung `website.published.mixin`, thay `website_sequence` của `website_sale` bằng `b2b_website_sequence`, bỏ các field phụ thuộc `website_sale` nếu có.
5. [main.py](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/b2b_website/controllers/main.py): Thay `request.website.sale_product_domain()` và `product.public.category` bằng domain B2B (`is_published`, `sale_ok`, `website_id`) và `b2b.category`; đổi `/shop/...` sang `/san-pham-can-ban/...`.
6. [b2b_homepage_seed.xml](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/b2b_website/data/b2b_homepage_seed.xml): Cập nhật model `product.public.category` → `b2b.category` và các `target_url` từ `/shop` sang `/san-pham-can-ban`.
7. [test_b2b_homepage.py](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/b2b_website/tests/test_b2b_homepage.py): Cập nhật model/route tương ứng và bổ sung test cho các model/route mới.

---

## Risks and Challenges

1. **Gỡ `website_sale` trên DB đã cài `b2b_website` trước đó**:
   - *Rủi ro*: Nếu database Odoo 19 ở `localhost:8071` đã từng cài `b2b_website` với `product.public.category` và `website_sale.header_cart_link`, việc upgrade sau khi đổi sang `b2b.category` cần chú ý record `ir.model.data` cũ hoặc seed XML.
   - *Giảm thiểu*: Xử lý gọn XML ID / view kế thừa (`b2b_header_cart_link_hide` xóa khỏi XML để Odoo tự dọn khi upgrade; tránh `noupdate="1"` trỏ tới model đã xóa hoặc hướng dẫn clean upgrade nếu cần).
2. **Xung đột hoặc nhầm lẫn với `website.published.mixin` trên `product.template`**:
   - *Rủi ro*: Khi bỏ `website_sale`, `product.template` mặc định của module `product` chưa có `is_published`, `website_url`, `website_id`.
   - *Giảm thiểu*: Kiểm tra kỹ kế thừa `website.published.mixin` trên `product.template` (hoặc định nghĩa field chuẩn theo Odoo 19 `website` core) và test thực tế trên server Odoo 19.
3. **Bảo mật public POST form (`b2b.inquiry`, `b2b.buy.offer`, `Xem SĐT`, `Theo dõi`)**:
   - *Rủi ro*: Spam form hoặc rò rỉ dữ liệu inquiry giữa các khách.
   - *Giảm thiểu*: `ir.model.access.csv` không cấp quyền `read` cho `base.group_public` trên `b2b.inquiry` và `b2b.buy.offer`; dùng CSRF token chuẩn Odoo, validate đầu vào chặt chẽ và kiểm tra trạng thái `open` + `date_expiry` cho tin Cần mua.

---

## Open Questions

- Không còn câu hỏi mở lớn nào về phạm vi và mô hình dữ liệu; các chi tiết nhỏ về giao diện từng trang (filter sidebar trang danh sách `/san-pham-can-ban`, `/san-pham-can-mua`, `/doanh-nghiep`) sẽ bám sát 4 màn hình Stitch + Saigon Trade Brand Kit khi lập kế hoạch từng Phase.

---

## References

- [b2b-website-data-models-design.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/docs/b2b-website-data-models-design.md) — Tài liệu thiết kế chi tiết 4 phần & Decision Log
- Stitch Project `"Saigon Trade B2B Portal"` (`projects/3986296712467890421`) — 4 màn hình thiết kế (`Homepage`, `Cần bán`, `Cần mua`, `Công ty`)
- [odoo-19-addon-dev.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/rules/odoo-19-addon-dev.md) — Quy chuẩn phát triển Odoo 19 của dự án
- [b2b-home-page/RESEARCH.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/docs/b2b-home-page/RESEARCH.md) — Tài liệu nghiên cứu giai đoạn Homepage
