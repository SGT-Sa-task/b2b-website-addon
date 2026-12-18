# b2b-portal Implementation Plan

## Overview

Triển khai toàn bộ **Saigon Trade B2B Portal** trên addon `b2b_website` (**Odoo 19**) theo kiến trúc **Modular Domain Models** đã chốt tại [RESEARCH.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/docs/b2b-portal/RESEARCH.md) và [b2b-website-data-models-design.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/docs/b2b-website-data-models-design.md).

Kế hoạch gồm **4 pha vừa (Medium phases)** nhằm:
1. Gỡ bỏ hoàn toàn phụ thuộc `website_sale`, chuyển sang nền tảng sạch `["website", "product"]`.
2. Xây dựng đầy đủ các Odoo Data Models, Security/ACL và Backend Views cho 4 màn hình Stitch (`Homepage`, `Sản phẩm cần bán`, `Sản phẩm cần mua`, `Trang công ty`).
3. Triển khai các trang Frontend QWeb/SCSS/JS chuẩn **Saigon Trade Brand Kit**.
4. Hoàn thiện API xử lý form, dữ liệu mẫu, đa ngôn ngữ (`vi` / `en_US`) và kiểm thử tự động (`TransactionCase` / `HttpCase`).

---

## Prerequisites

- Đã hoàn tất [RESEARCH.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/docs/b2b-portal/RESEARCH.md) và chốt thiết kế tại [b2b-website-data-models-design.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/docs/b2b-website-data-models-design.md).
- Môi trường Odoo 19 có sẵn `website` và `product` (không yêu cầu `website_sale`), server chạy kiểm thử tại `localhost:8071`.
- Bộ nhận diện `brand-kit/` và các ảnh trong `b2b_website/static/src/img/` sẵn sàng.
- Tuân thủ `.agents/rules/odoo-19-addon-dev.md` và `pyproject.toml` (`isort`, `ruff`, `pyright`).

---

## Phase Summary

- **Phase 1**: Gỡ `website_sale`, Xây dựng Core Data Models, Sequences, Security & Backend Views
- **Phase 2**: Đồng bộ Header/Footer, Refactor Homepage & Trang Sản phẩm Cần bán (`/san-pham-can-ban`)
- **Phase 3**: Trang Sản phẩm Cần mua (`/san-pham-can-mua`) & Trang Doanh nghiệp 5 Tabs (`/doanh-nghiep`)
- **Phase 4**: Public Form APIs (Báo giá/Chào giá/Tư vấn), Seed Data, i18n (`vi`/`en_US`) & Automated Tests

---

## Phase 1: Gỡ `website_sale`, Core Data Models, Security & Backend Views

### Objective

Chuyển `b2b_website` sang `depends: ["website", "product"]`, triển khai toàn bộ hệ thống Odoo Data Models (4 nhóm), cấu hình `ir.sequence`, phân quyền `ir.model.access.csv` / record rules, xây dựng giao diện quản trị Backend (`<list>`/`<form>`/`<search>`) và dọn sạch các tham chiếu `website_sale` để module cài/upgrade độc lập không lỗi.

### Rationale

Tách bỏ `website_sale` và hoàn thiện tầng dữ liệu + Backend Admin trước giúp toàn bộ module giữ nguyên nguyên tắc *"Always Works"* ngay sau Phase 1, tạo nền tảng schema ổn định cho tất cả Controller và QWeb Frontend ở Phase 2–4.

### Tasks

- [ ] **Cập nhật Manifest & Dọn tham chiếu `website_sale` cũ**:
  - Sửa `b2b_website/__manifest__.py`: `depends = ["website", "product"]`.
  - Xóa `b2b_header_cart_link_hide` (`inherit_id="website_sale.header_cart_link"`) khỏi `views/layout/website_layout.xml`.
  - Thay thế `models/product_public_category.py` & `views/backend/product_public_category_views.xml` bằng `b2b_category.py` & `b2b_category_views.xml`.
  - Chuyển tạm `controllers/main.py` & `data/b2b_homepage_seed.xml` từ `product.public.category` / `sale_product_domain()` sang `b2b.category` / domain `is_published` để module chạy sạch ngay cuối Phase 1.
- [ ] **Nhóm Trang chủ, Danh mục & Tư vấn**:
  - Tạo `models/b2b_category.py` (`_parent_store = True`, `b2b_icon_class`, `b2b_icon_image`, `b2b_show_on_home`, `website_id`, `website_url`).
  - Mở rộng `models/b2b_promo_banner.py` (`badge_label`, `partner_id`, `show_on_homepage`, `@api.constrains` ngày hiệu lực).
  - Cập nhật `models/b2b_search_keyword.py` (fallback URL sang `/san-pham-can-ban?search=`).
  - Tạo `models/res_users.py` (`is_b2b_consultant`, `b2b_consultant_title`).
- [ ] **Nhóm Sản phẩm Cần bán**:
  - Mở rộng `models/product_template.py` (kế thừa `website.published.mixin`, thêm `b2b_is_sell_listing`, `b2b_category_ids`, `b2b_primary_category_id`, `b2b_company_id`, `b2b_is_featured_hero`, `b2b_hero_tagline`, `b2b_price_min/max/note`, `b2b_quote_unit_options`, `b2b_trade_scope`, `b2b_date_published/expiry`, `b2b_description_html`, `b2b_website_sequence`, `b2b_image_ids`, `b2b_spec_ids`, constraints giá & ngày).
  - Tạo `models/b2b_product_image.py` và `models/b2b_product_spec.py`.
- [ ] **Nhóm Doanh nghiệp, Cần mua & Tương tác**:
  - Tạo `models/res_partner.py` (kế thừa `is_b2b_company`, `b2b_is_published`, `b2b_verified`, `b2b_member_code`, `b2b_cover_image`, `b2b_slogan`, `b2b_industry`, `b2b_founded_year`, `b2b_joined_year`, `b2b_company_size`, `b2b_response_rate`, `b2b_follower_count`, `b2b_factory_capacity_html`, `b2b_factory_image`, `b2b_intro_html`, các `One2many` & constraints; dùng `phone`/`vat` chuẩn Odoo 19).
  - Tạo `models/b2b_company_content.py` (`catalog`, `video`, `news`).
  - Tạo `models/b2b_buy_request.py` (+ `website.published.mixin`, `code` tự động) & `models/b2b_buy_request_image.py`.
  - Tạo `models/b2b_buy_offer.py` (`OFR-YYYY-XXXX`) và `models/b2b_inquiry.py` (`INQ-YYYY-XXXX`).
- [ ] **Sequences, Security & Backend Views**:
  - Tạo `data/b2b_sequence_data.xml` (`RFQ-`, `OFR-`, `INQ-`).
  - Cập nhật `security/ir.model.access.csv` & tạo `security/b2b_security.xml` (record rules: Public chỉ đọc bản ghi published/active, không đọc `b2b.inquiry` & `b2b.buy.offer`).
  - Tạo/cập nhật views Backend (`<list>`/`<form>`/`<search>`) cho tất cả model mới/mở rộng và tổ chức lại `views/backend/b2b_menus.xml` thành cây menu **B2B Portal** đầy đủ.

### Success Criteria

- `b2b_website` không còn phụ thuộc `website_sale` hay tham chiếu `product.public.category` / `website_sale.*`.
- Toàn bộ Python & XML pass `ast.parse`, `ElementTree.parse`, `isort --check-only`, `ruff`.
- Module cài đặt/upgrade thành công trên Odoo 19 (`localhost:8071`), menu **B2B Portal** hiển thị đủ các màn hình nhập liệu Backend không lỗi view.

### Files Likely Affected

- `b2b_website/__manifest__.py`
- `b2b_website/models/__init__.py`, `b2b_category.py`, `b2b_promo_banner.py`, `b2b_search_keyword.py`, `res_users.py`, `product_template.py`, `b2b_product_image.py`, `b2b_product_spec.py`, `res_partner.py`, `b2b_company_content.py`, `b2b_buy_request.py`, `b2b_buy_request_image.py`, `b2b_buy_offer.py`, `b2b_inquiry.py` *(xóa `product_public_category.py`)*
- `b2b_website/security/ir.model.access.csv`, `b2b_security.xml`
- `b2b_website/data/b2b_sequence_data.xml`, `b2b_homepage_seed.xml`
- `b2b_website/views/backend/*.xml` *(thay `product_public_category_views.xml` bằng `b2b_category_views.xml`, bổ sung views cho buy request, offer, inquiry, partner, company content, users)*
- `b2b_website/views/layout/website_layout.xml`, `b2b_website/controllers/main.py`

---

## Phase 2: Header/Footer Đồng bộ, Refactor Homepage & Trang Sản phẩm Cần bán

### Objective

Hoàn thiện thanh điều hướng chung khớp Stitch (kèm modal **NHẬN TƯ VẤN** toàn trang), đồng bộ hoàn toàn Homepage Snippets với model mới (`b2b.category`, `b2b_is_featured_hero`, URL `/san-pham-can-ban`), và xây dựng hoàn chỉnh luồng **Danh sách & Chi tiết Sản phẩm Cần bán** theo Stitch Screen 2.

### Rationale

Sản phẩm Cần bán là luồng cốt lõi nối trực tiếp từ 5 section Homepage (Hero Search, Category Grid, Product Showcase, Highlight Groups). Hoàn thành luồng này trước sẽ đảm bảo trải nghiệm duyệt -> tìm kiếm -> xem chi tiết thông suốt từ Trang chủ.

### Tasks

- [ ] **Header/Footer & Modal Tư vấn Chung (`website_layout.xml`, `layout.scss`, `layout.js`)**:
  - Cập nhật menu Header khớp Stitch: `Trang chủ`, `Sản phẩm cần bán` (`/san-pham-can-ban`), `Sản phẩm cần mua` (`/san-pham-can-mua`), `Doanh nghiệp` (`/doanh-nghiep`), `Khuyến mãi`, `Liên hệ`, hotline & nút `NHẬN TƯ VẤN` (mở modal gửi tư vấn).
- [ ] **Refactor Homepage Snippets & Controller**:
  - Cập nhật `controllers/main.py` (`/b2b/api/homepage/*`) hỗ trợ đầy đủ `b2b_is_featured_hero` (*Sản phẩm tiêu biểu*), fallback tên/logo công ty từ `b2b_company_id`, lọc banner `show_on_homepage=True`, và URL trỏ `/san-pham-can-ban`.
  - Cập nhật các snippet JS/XML/SCSS (`s_b2b_hero_search`, `s_b2b_category_grid`, `s_b2b_product_showcase`, `s_b2b_highlight_groups`, `s_b2b_promo_carousel`) nếu cần khớp liên kết mới.
- [ ] **Trang Danh sách Sản phẩm Cần bán (`/san-pham-can-ban`)**:
  - Tạo Controller HTTP hỗ trợ tìm kiếm theo từ khóa (`search`), lọc theo `b2b.category` (`category`), khu vực (`scope`), sắp xếp & phân trang (`pager`).
  - Tạo QWeb template danh sách thẻ sản phẩm chuẩn Brand Kit.
- [ ] **Trang Chi tiết Sản phẩm Cần bán (`/san-pham-can-ban/<model("product.template"):product>`)**:
  - Breadcrumb phân cấp `b2b.category`, Gallery ảnh chính + thumbnail switcher (`b2b.product.image`) + nút Share.
  - Khối thông tin chính: badge *Cần bán*, phạm vi, trạng thái hiệu lực, khoảng giá `b2b_price_min - b2b_price_max` + đơn vị + ghi chú *(chưa VAT)*, MOQ, Nhà cung cấp, Ngày đăng/Hết hạn.
  - **Bảng thông số kỹ thuật** (`b2b.product.spec`) và **Mô tả sản phẩm** (`b2b_description_html`).
  - Sidebar Nhà cung cấp (Verified badge, Quốc gia, Năm thành lập/thâm niên SGT, Ngành nghề, Tỷ lệ phản hồi, nút `Theo dõi`, nút `Xem SĐT`), Form **Nhận báo giá nhanh** (Số lượng + dropdown `b2b_quote_unit_options`), và khối **Đội ngũ tư vấn hỗ trợ ngay**.

### Success Criteria

- Truy cập `/`, tất cả link danh mục, tìm kiếm, gợi ý từ khóa, sản phẩm đều điều hướng mượt sang `/san-pham-can-ban` không lỗi 404.
- Trang `/san-pham-can-ban` lọc được theo danh mục/từ khóa; trang chi tiết hiển thị đầy đủ gallery ảnh, bảng thông số, sidebar nhà cung cấp và tư vấn viên đúng Brand Kit.

### Files Likely Affected

- `b2b_website/controllers/main.py`, `sell_controller.py` *(hoặc gộp có cấu trúc trong `controllers/`)*
- `b2b_website/views/layout/website_layout.xml`, `views/pages/sell_list.xml`, `views/pages/sell_detail.xml`
- `b2b_website/static/src/scss/layout.scss`, `pages/sell.scss`
- `b2b_website/static/src/js/snippets/*.js`, `pages/sell_detail.js`
- `b2b_website/__manifest__.py`

---

## Phase 3: Trang Sản phẩm Cần mua (`/san-pham-can-mua`) & Trang Doanh nghiệp (`/doanh-nghiep`)

### Objective

Xây dựng luồng **Danh sách & Chi tiết Sản phẩm Cần mua (RFQ)** khớp Stitch Screen 3 và luồng **Danh bạ & Hồ sơ Doanh nghiệp 5 Tabs** khớp Stitch Screen 4, tuân thủ Saigon Trade Brand Kit.

### Rationale

Hai trang này hoàn chỉnh hệ sinh thái 2 chiều (Người mua đăng RFQ — Nhà cung cấp chào giá — Khách tra cứu hồ sơ năng lực Doanh nghiệp), tái sử dụng layout/tokens từ Phase 2.

### Tasks

- [ ] **Trang Danh sách & Chi tiết Sản phẩm Cần mua (`/san-pham-can-mua` & `/san-pham-can-mua/<slug-id>`)**:
  - Controller HTTP lọc theo `category_id`, từ khóa, trạng thái (`open`/`closed`), phân trang.
  - QWeb chi tiết khớp Screen 3: Breadcrumb, gallery ảnh tham khảo (`b2b.buy.request.image`), badge *Cần mua* / *Còn hiệu lực* / *Đang tiếp nhận chào giá*, số lượng cần mua, ngày đăng/hết hạn, khu vực giao nhận, mô tả & yêu cầu chi tiết đối với NCC.
  - Sidebar Doanh nghiệp mua + CTA **Gửi chào giá ngay** (mở modal nhập `b2b.buy.offer`, tự khóa nếu tin đã hết hạn/đóng) + Đội ngũ tư vấn hỗ trợ ngay.
- [ ] **Trang Danh bạ & Hồ sơ Doanh nghiệp (`/doanh-nghiep` & `/doanh-nghiep/<slug-id>`)**:
  - Controller HTTP danh bạ công ty (lọc ngành nghề/từ khóa, chỉ hiện `is_b2b_company=True` và `b2b_is_published=True`) và trang chi tiết công ty.
  - Header Công ty khớp Screen 4: Logo, Cover banner, Tên công ty, badge *Doanh nghiệp đã xác thực*, slogan, Ngành nghề, Trụ sở, Năm thành lập, CTA `Liên hệ ngay` & `Yêu cầu báo giá`.
  - Hệ thống **5 Tabs**:
    1. *Giới thiệu*: Bảng Thông tin chung (Website, Trụ sở, Ngành nghề, Mã thành viên / MST, Năm thành lập / Quy mô, Số SP đang niêm yết) + Khối *Năng lực nhà máy & Kho vận*.
    2. *Sản phẩm (`N`)*: Lưới thẻ sản phẩm của công ty (khoảng giá + MOQ).
    3. *Catalog & Video*: Danh sách tải PDF Catalog & xem Video giới thiệu (`b2b.company.content`).
    4. *Tin tức*: Danh sách bài tin tức doanh nghiệp + modal/view đọc chi tiết (`b2b.company.content`).
    5. *Ưu đãi*: Các banner ưu đãi gắn với công ty (`b2b.promo.banner`).
  - Sidebar Form **YÊU CẦU BÁO GIÁ** (radio `Ông`/`Bà`, Họ tên, Email DN, Tên công ty, SĐT, dropdown `Chủ đề yêu cầu`, Nội dung).

### Success Criteria

- `/san-pham-can-mua` và `/doanh-nghiep` hiển thị danh sách và trang chi tiết đầy đủ thông tin, chuyển mượt giữa 5 tab Công ty trên Desktop & Mobile không lỗi JS/CSS.
- Tin Cần mua hết hạn tự động hiển thị trạng thái đóng và khóa nút *Gửi chào giá ngay*.

### Files Likely Affected

- `b2b_website/controllers/buy_controller.py`, `company_controller.py` *(và `__init__.py`)*
- `b2b_website/views/pages/buy_list.xml`, `buy_detail.xml`, `company_list.xml`, `company_detail.xml`
- `b2b_website/static/src/scss/pages/buy.scss`, `pages/company.scss`
- `b2b_website/static/src/js/pages/buy_detail.js`, `pages/company_detail.js`
- `b2b_website/__manifest__.py`

---

## Phase 4: Public Form APIs, Seed Data, Bilingual i18n & Automated Tests

### Objective

Kết nối xử lý backend an toàn cho toàn bộ 5 tương tác Public API (Form Báo giá nhanh, Form Báo giá Công ty, Modal Nhận tư vấn Header, Modal Gửi chào giá, `Xem SĐT` / `Theo dõi`), bổ sung dữ liệu mẫu thực tế cho cả 4 màn hình Stitch, hoàn thiện bản dịch `vi`/`en_US` và viết bộ test tự động bao phủ đầy đủ.

### Rationale

Đảm bảo mọi luồng nhập liệu ngoài website hoạt động thực sự (lưu DB chuẩn, chống spam/CSRF, không rò rỉ dữ liệu nhạy cảm) và được kiểm chứng bằng `TransactionCase` & `HttpCase`.

### Tasks

- [ ] **Controllers Xử lý Form & Tương tác Public**:
  - `POST /b2b/api/inquiry/submit` (JSON/HTTP với CSRF): validate input, tạo `b2b.inquiry` cho `consult` (Header), `product_rfq` (Screen 2), `company_quote` (Screen 4), trả thông báo thành công/lỗi rõ ràng bằng `_()`.
  - `POST /b2b/api/buy-request/<int:req_id>/offer`: kiểm tra `state == 'open'` & chưa hết hạn, tạo `b2b.buy.offer`.
  - `POST /b2b/api/company/<int:partner_id>/phone` & `POST /b2b/api/company/<int:partner_id>/follow`: trả SĐT có kiểm soát cho `Xem SĐT` và cập nhật bộ đếm `b2b_follower_count` (kèm chống spam cơ bản phía session/localStorage).
- [ ] **Seed Data cho cả 4 màn hình Stitch**:
  - Cập nhật `data/b2b_homepage_seed.xml` (đổi sang `b2b.category`, route `/san-pham-can-ban`, bổ sung dữ liệu demo `res.partner` B2B, `product.template` kèm `b2b.product.spec` & `b2b.product.image`, `b2b.buy.request`, `b2b.company.content`, tư vấn viên `res.users`).
- [ ] **Đa ngôn ngữ (`i18n/vi.po`, `i18n/en_US.po`)**:
  - Bổ sung từ khóa dịch cho toàn bộ field mới, menu Backend, template QWeb và thông báo JS/Python.
- [ ] **Automated Tests (`tests/`)**:
  - Cập nhật `tests/test_b2b_homepage.py` tương thích `b2b.category` & route `/san-pham-can-ban`.
  - Tạo `tests/test_b2b_models.py` (constraints khoảng giá, ngày hiệu lực, năm thành lập, ACL chặn Public `read` trên `b2b.inquiry` & `b2b.buy.offer`).
  - Tạo `tests/test_b2b_pages.py` (`HttpCase` kiểm tra HTTP 200 cho `/`, `/san-pham-can-ban`, chi tiết SP, `/san-pham-can-mua`, chi tiết RFQ, `/doanh-nghiep`, chi tiết Công ty; test submit `b2b.inquiry`, `b2b.buy.offer`, và chặn submit khi RFQ đóng/hết hạn).

### Success Criteria

- Toàn bộ form gửi từ Website tạo bản ghi hợp lệ trong Backend (`b2b.inquiry`, `b2b.buy.offer`), Public user không đọc được dữ liệu người khác.
- Chạy `odoo-bin -u b2b_website --test-tags b2b_website --stop-after-init` pass 100% không lỗi, không cảnh báo view/ACL.
- Lint (`isort`, `ruff`, `ast.parse`, `ElementTree.parse`) pass sạch.

### Files Likely Affected

- `b2b_website/controllers/portal_actions.py` *(hoặc trong `controllers/`)*
- `b2b_website/static/src/js/layout/consult_modal.js`, `pages/*.js`
- `b2b_website/data/b2b_homepage_seed.xml`, `b2b_portal_seed.xml`
- `b2b_website/i18n/vi.po`, `i18n/en_US.po`
- `b2b_website/tests/test_b2b_homepage.py`, `test_b2b_models.py`, `test_b2b_pages.py`, `__init__.py`

---

## Post-Implementation

- [ ] Chạy toàn bộ test suite `odoo-bin -u b2b_website --test-tags b2b_website --stop-after-init` trên môi trường Odoo 19.
- [ ] Kiểm tra thủ công 4 luồng màn hình trên trình duyệt (`localhost:8071`) đối chiếu với Stitch & Saigon Trade Brand Kit (Desktop + Mobile responsive).
- [ ] Cập nhật `.agents/rules/odoo-19-addon-dev.md` nếu phát sinh bài học kỹ thuật Odoo 19 mới.

## Notes

- Không sửa đổi trực tiếp `b2b_trade_portal`; giữ nguyên làm tài liệu đối chiếu cho đến khi `b2b_website` hoàn tất nghiệm thu.
- Với database `localhost:8071` đã từng cài `b2b_website` bản Homepage trước đó (còn phụ thuộc `website_sale`), khi test Phase 1 cần chú ý dọn XML ID cũ của `product.public.category` trong `b2b_homepage_seed.xml` hoặc upgrade/reinstall sạch để tránh xung đột `ir.model.data`.
