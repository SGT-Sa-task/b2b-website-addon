# b2b-portal Progress

## Status: Implemented (Phase 1-4 Code Complete - Pending Odoo 19 Runtime Test Run)

## Quick Reference
- Design Spec: `.agents/docs/b2b-website-data-models-design.md`
- Research: `docs/b2b-portal/RESEARCH.md`
- Implementation: `docs/b2b-portal/IMPLEMENTATION.md`

---

## Phase Progress

### Phase 1: Gỡ `website_sale`, Core Data Models, Security & Backend Views
**Status:** Completed

#### Tasks Completed
- [x] Gỡ `website_sale` khỏi `__manifest__.py` (`depends: ["website", "product"]`), xóa `b2b_header_cart_link_hide` trong `website_layout.xml`, xóa `product_public_category.py` & `product_public_category_views.xml`.
- [x] Tạo & mở rộng toàn bộ 13 files models: `b2b.category`, `b2b.promo.banner`, `b2b.search.keyword`, `res.users`, `product.template`, `b2b.product.image`, `b2b.product.spec`, `res.partner`, `b2b.company.content`, `b2b.buy.request`, `b2b.buy.request.image`, `b2b.buy.offer`, `b2b.inquiry`.
- [x] Tạo `data/b2b_sequence_data.xml` (`RFQ-`, `OFR-`, `INQ-`), cập nhật `security/ir.model.access.csv` và tạo `security/b2b_security.xml`.
- [x] Tạo & cập nhật Backend Views (`<list>`/`<form>`) và cây menu `B2B Portal` trong `views/backend/`.
- [x] Verify: `ast.parse` (20 py), `ElementTree.parse` (23 xml), `isort --check-only b2b_website` pass 100%.

#### Decisions Made
- Dùng `website.published.multi.mixin` cho `product.template` và `b2b.buy.request` với `_slug` chuẩn Odoo 19.
- Không cấp quyền `read` trên `b2b.inquiry` và `b2b.buy.offer` cho `base.group_public`/`base.group_portal`.

#### Blockers
- (none)

---

### Phase 2: Header/Footer Đồng bộ, Refactor Homepage & Trang Sản phẩm Cần bán
**Status:** Completed

#### Tasks Completed
- [x] Cập nhật `website_layout.xml` khớp menu 4 màn hình Stitch + modal toàn trang `#b2bConsultModal` (`NHẬN TƯ VẤN`).
- [x] Chuyển toàn bộ link `/shop` sang `/san-pham-can-ban` trong Homepage Snippets XML/JS (`s_b2b_hero_search`, `s_b2b_category_grid`, `s_b2b_product_showcase`, `s_b2b_highlight_groups`, `s_b2b_promo_carousel`) và `b2b_search_keyword_views.xml`.
- [x] Mở rộng `controllers/main.py` trả thêm `is_featured_hero`, `hero_tagline`, `price_min`, `price_max` và dùng ảnh/tên từ `b2b_company_id`.
- [x] Tạo `controllers/sell_controller.py`, `views/pages/portal_shared.xml`, `sell_list.xml`, `sell_detail.xml`, `static/src/scss/pages/sell.scss`, `static/src/js/pages/sell_detail.js`.
- [x] Verify: `ast.parse`, `ElementTree.parse`, `isort --check-only b2b_website` pass 100%.

#### Decisions Made
- Dùng chung `views/pages/portal_shared.xml` (`b2b_consultant_box`) cho sidebar tư vấn viên ở cả trang Cần bán và Cần mua.

#### Blockers
- (none)

---

### Phase 3: Trang Sản phẩm Cần mua (`/san-pham-can-mua`) & Trang Doanh nghiệp (`/doanh-nghiep`)
**Status:** Completed

#### Tasks Completed
- [x] Tạo `controllers/buy_controller.py` (`/san-pham-can-mua` & `/san-pham-can-mua/<id>`), `views/pages/buy_list.xml`, `buy_detail.xml` (kèm modal `#b2bBuyOfferModal` và tự khóa khi hết hạn/đóng), `buy.scss`, `buy_detail.js`.
- [x] Tạo `controllers/company_controller.py` (`/doanh-nghiep` & `/doanh-nghiep/<id>`), `views/pages/company_list.xml`, `company_detail.xml` (đủ 5 tab: Giới thiệu, Sản phẩm, Catalog & Video, Tin tức, Ưu đãi + sidebar form Yêu cầu báo giá), `company.scss`, `company_detail.js`.
- [x] Đăng ký assets & templates vào `__manifest__.py` và verify `ast.parse`, `ElementTree.parse`, `isort --check-only` pass 100%.

#### Decisions Made
- Dùng tab switcher JS thuần (`js_b2b_company_tab`) để đồng bộ nút tab ở header công ty và nút "Xem tất cả sản phẩm" trong tab Giới thiệu.

#### Blockers
- (none)

---

### Phase 4: Public Form APIs, Seed Data, Bilingual i18n & Automated Tests
**Status:** Completed (Code & Static Verification) — Pending Runtime `odoo-bin` Test Execution

#### Tasks Completed
- [x] Tạo `controllers/portal_actions.py` (`/b2b/api/inquiry/submit`, `/b2b/api/buy-request/<id>/offer`, `/b2b/api/company/<id>/phone`, `/b2b/api/company/<id>/follow`) & `static/src/js/layout/inquiry_form.js`.
- [x] Cập nhật `data/b2b_homepage_seed.xml` và tạo `data/b2b_portal_seed.xml` cho đầy đủ dữ liệu mẫu 4 màn hình Stitch.
- [x] Cập nhật `i18n/vi.po` và `i18n/en_US.po`.
- [x] Cập nhật `tests/test_b2b_homepage.py` và tạo `tests/test_b2b_models.py`, `tests/test_b2b_pages.py`.
- [x] Static checks sau edit cuối: `ast.parse` (26 `.py`), `ElementTree.parse` (31 `.xml`), manifest paths & `ir.model.access.csv` validation, `isort --check-only b2b_website` pass 100%.

#### Decisions Made
- Tách riêng `controllers/portal_actions.py` cho toàn bộ thao tác ghi/tương tác JSON để giữ `sell_controller.py`, `buy_controller.py`, `company_controller.py` tập trung vào route hiển thị HTTP.

#### Blockers
- Chưa có `odoo-bin` trực tiếp trên Windows PATH nên chưa chạy trực tiếp `odoo-bin -u b2b_website --test-tags b2b_website --stop-after-init` (cần chạy trên môi trường server Odoo 19 `localhost:8071`).

---

## Session Log

### 2026-12-18
- Hoàn tất brainstorming với Stitch project `"Saigon Trade B2B Portal"` (4 màn hình) và chốt tài liệu thiết kế Data Models tại `.agents/docs/b2b-website-data-models-design.md`.
- Khởi tạo `/build research b2b-portal` (`docs/b2b-portal/RESEARCH.md`), `/build implementation b2b-portal` (`docs/b2b-portal/IMPLEMENTATION.md`) và `/build progress b2b-portal` (`docs/b2b-portal/PROGRESS.md`).
- Triển khai hoàn chỉnh Phase 1, Phase 2, Phase 3 và Phase 4 trên `b2b_website/`, đồng bộ toàn bộ Homepage 5 sections theo Stitch Screen 1 (`SGT - Trang chủ`: bộ lọc nâng cao, quickbar, 3 banner Sản phẩm tiêu biểu, banner phụ Highlight Groups, badge Khuyến mãi); toàn bộ kiểm tra tĩnh (Python AST, XML parse, manifest, CSV ACL, `isort`) đều pass. Còn bước chạy runtime test trên server Odoo 19 (`localhost:8071`).

---

## Files Changed
- `b2b_website/__manifest__.py`
- `b2b_website/models/` (`__init__.py`, `b2b_category.py`, `b2b_promo_banner.py`, `b2b_search_keyword.py`, `res_users.py`, `product_template.py`, `b2b_product_image.py`, `b2b_product_spec.py`, `res_partner.py`, `b2b_company_content.py`, `b2b_buy_request.py`, `b2b_buy_request_image.py`, `b2b_buy_offer.py`, `b2b_inquiry.py`; đã xóa `product_public_category.py`)
- `b2b_website/security/` (`ir.model.access.csv`, `b2b_security.xml`)
- `b2b_website/data/` (`b2b_sequence_data.xml`, `b2b_homepage_seed.xml`, `b2b_portal_seed.xml`)
- `b2b_website/views/backend/` (`b2b_category_views.xml`, `product_template_views.xml`, `res_partner_views.xml`, `res_users_views.xml`, `b2b_company_content_views.xml`, `b2b_buy_request_views.xml`, `b2b_buy_offer_views.xml`, `b2b_inquiry_views.xml`, `b2b_promo_banner_views.xml`, `b2b_search_keyword_views.xml`, `b2b_menus.xml`; đã xóa `product_public_category_views.xml`)
- `b2b_website/views/layout/website_layout.xml`, `b2b_website/views/snippets/*.xml`
- `b2b_website/views/pages/` (`portal_shared.xml`, `sell_list.xml`, `sell_detail.xml`, `buy_list.xml`, `buy_detail.xml`, `company_list.xml`, `company_detail.xml`)
- `b2b_website/controllers/` (`__init__.py`, `main.py`, `sell_controller.py`, `buy_controller.py`, `company_controller.py`, `portal_actions.py`)
- `b2b_website/static/src/` (`scss/layout.scss`, `scss/pages/{sell,buy,company}.scss`, `js/snippets/s_b2b_category_grid.js`, `js/layout/inquiry_form.js`, `js/pages/{sell,buy,company}_detail.js`)
- `b2b_website/i18n/` (`en_US.po`, `vi.po`)
- `b2b_website/tests/` (`__init__.py`, `test_b2b_homepage.py`, `test_b2b_models.py`, `test_b2b_pages.py`)

## Architectural Decisions
- Bỏ `website_sale`, sử dụng nền tảng sạch `depends: ["website", "product"]`.
- Tách riêng Tin Cần mua (`b2b.buy.request` + `b2b.buy.offer`) khỏi Sản phẩm Cần bán (`product.template` + `b2b.product.image` + `b2b.product.spec`).
- Tách `b2b.inquiry` (Tư vấn, Báo giá nhanh SP, Yêu cầu báo giá Công ty) khỏi `b2b.buy.offer` (Chào giá của NCC cho Tin Cần mua).
- Mở rộng `res.partner` cho Doanh nghiệp B2B kèm `b2b.company.content` (Catalog/Video/Tin tức) và tái sử dụng `b2b.promo.banner` cho tab Ưu đãi.
- Module `b2b_website` hoạt động độc lập hoàn toàn với `b2b_trade_portal` cũ.

## Lessons Learned
- Odoo 19 đã loại bỏ `@web/public/widget` (`publicWidget`); dùng `Interaction` (`@web/public/interaction`) + `registry.category("public.interactions")` trong `web.assets_frontend` và `public.interactions.edit` trong `website.assets_inside_builder_iframe` để dữ liệu động tải cả ngoài public lẫn trong Website Editor.
- `@http.route(..., type="jsonrpc")` là chuẩn Odoo 19 thay thế `type="json"`.
