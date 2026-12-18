# b2b-home-page Progress

## Status: Phase 5 - Completed (All 5 Phases Implemented; Odoo Runtime Test Pending Server)

## Quick Reference
- Design: `.agents/docs/b2b-website-homepage-design.md`
- Research: `docs/b2b-home-page/RESEARCH.md`
- Implementation: `docs/b2b-home-page/IMPLEMENTATION.md`

---

## Phase Progress

### Phase 1: Addon Skeleton, Brand Kit Tokens & Base Layout
**Status:** Completed

#### Tasks Completed
- [x] Tạo cấu trúc thư mục `b2b_website/` (`__init__.py`, `__manifest__.py` khai báo `depends: ['website', 'website_sale']`, `assets`).
- [x] Sao chép tài nguyên WebP từ `brand-kit/logos/` và `brand-kit/imagery/` vào `b2b_website/static/src/img/`.
- [x] Tạo `static/src/scss/_brand_tokens.scss` khai báo CSS Variables & helpers theo `brand.json`.
- [x] Tạo `views/layout/website_layout.xml` và `static/src/scss/layout.scss` kế thừa `website.layout` cho Header và Footer chuẩn Brand Kit.

#### Decisions Made
- Dùng CSS Custom Properties (`--b2b-accent`, `--b2b-navy`, v.v.) trong `_brand_tokens.scss` để dễ đồng bộ và tùy biến trên toàn bộ các Snippet ở các pha sau.

#### Blockers
- (none)

---

### Phase 2: Backend Models, Security & Admin Views
**Status:** Completed

#### Tasks Completed
- [x] Mở rộng `product.public.category` (`b2b_icon_class`, `b2b_icon_image`, `b2b_show_on_home`).
- [x] Mở rộng `product.template` (`b2b_highlight_group`, `b2b_discount_percent`, `b2b_moq`, `b2b_unit_label`, `b2b_spec_summary`, `b2b_brand_logo`, `b2b_supplier_name`, `b2b_has_video`).
- [x] Tạo mới `b2b.promo.banner` và `b2b.search.keyword` với đầy đủ trường `translate=True`.
- [x] Khai báo `security/ir.model.access.csv` (quyền đọc public/portal/user, CRUD cho `website.group_website_designer`).
- [x] Tạo Backend `<list>` & `<form>` views chuẩn Odoo 19 và menu dưới `Website -> Configuration -> B2B Homepage`.

#### Decisions Made
- Dùng `<list>` view chuẩn Odoo 19 (không dùng `<tree>`), kèm `widget="handle"` cho sắp xếp thứ tự hiển thị.

#### Blockers
- (none)

---

### Phase 3: JSON Controllers & Snippets Nhóm 1 (Search, Categories, Promo)
**Status:** Completed

#### Tasks Completed
- [x] Tạo `controllers/main.py` với 5 JSON endpoints (`hero`, `categories`, `products`, `highlights`, `promotions`) lọc `website_published`, `active`, và ngày hiệu lực khuyến mãi.
- [x] Xây dựng `s_b2b_hero_search` (XML + SCSS + JS): Sidebar ngành hàng + Hero Navy scrim + thanh tìm kiếm + từ khóa gợi ý + 4 nút hành động nhanh.
- [x] Xây dựng `s_b2b_category_grid` (XML + SCSS + JS): Lưới 8×2 trên desktop + ô cuối `Xem thêm danh mục`.
- [x] Xây dựng `s_b2b_promo_carousel` (XML + SCSS + JS): Carousel ngang có nút trái/phải.
- [x] Đăng ký 3 Snippets vào `website.snippets` và cấu hình tùy chọn trong `snippet_options.xml`.

#### Decisions Made
- Dùng `document.createElement` / `textContent` trong `publicWidget` JS khi render dữ liệu từ JSON để chống XSS.
- Bọc vùng render động bằng class `o_not_editable` để không bị Website Editor ghi đè HTML tĩnh.

#### Blockers
- (none)

---

### Phase 4: Product Showcase (Style 1 & 2), Highlight Groups & Default Homepage
**Status:** Completed

#### Tasks Completed
- [x] Xây dựng `s_b2b_product_showcase` (XML + SCSS + JS) hỗ trợ chuyển đổi tức thì giữa Kiểu 1 (lưới 6 cột dọc) và Kiểu 2 (lưới 3 cột ngang).
- [x] Bổ sung `<we-select>` trong `snippet_options.xml` để chọn Kiểu 1 ↔ Kiểu 2 ngay trên Website Editor.
- [x] Xây dựng `s_b2b_highlight_groups` (XML + SCSS + JS): 3 khối `TOP TRENDING`, `GIÁ TỐT NHẤT`, `SẢN PHẨM MỚI` với dot pagination chuyển nhóm 3 sản phẩm mini.
- [x] Tạo `views/layout/homepage_default.xml` kế thừa `website.homepage` đặt sẵn đủ 5 Snippets theo thứ tự.

#### Decisions Made
- Dùng chung 1 cấu trúc DOM trong `s_b2b_product_showcase` và chuyển đổi Kiểu 1 ↔ Kiểu 2 hoàn toàn qua CSS class `.b2b_showcase_style_2` để người dùng trên Website Editor thấy hiệu ứng tức thì không cần gọi lại API.

#### Blockers
- (none)

---

### Phase 5: Seed Data, Đa ngôn ngữ & Automated Tests
**Status:** Completed

#### Tasks Completed
- [x] Tạo `data/b2b_homepage_seed.xml` (`noupdate="1"`): danh mục có icon, từ khóa gợi ý, banner khuyến mãi (dùng ảnh từ `brand-kit`), và sản phẩm mẫu cho cả 3 nhóm nổi bật.
- [x] Tạo `i18n/en_US.po` và `i18n/vi.po` hỗ trợ song ngữ Việt / Anh.
- [x] Viết `tests/test_b2b_homepage.py` (`HttpCase` kiểm tra `/` 200 OK + 5 snippets, JSON APIs, ẩn sản phẩm chưa published, lọc banner hết hạn).
- [x] Kiểm tra cú pháp Python, XML và `isort --check-only b2b_website` thành công. *(Lưu ý: Chưa chạy `odoo-bin --test-tags b2b_website` do môi trường local chưa cài `odoo-bin` trong PATH).*

#### Decisions Made
- Dùng `noupdate="1"` cho seed data để không ghi đè dữ liệu người vận hành chỉnh sửa trong Backend khi nâng cấp module.

#### Blockers
- Cần chạy `odoo-bin -i b2b_website --test-tags b2b_website` trên môi trường Odoo 19 server để xác thực runtime `HttpCase`.

---

## Session Log

### 2026-12-16
- Hoàn tất Brainstorming, Research (`docs/b2b-home-page/RESEARCH.md`), Implementation Plan (`docs/b2b-home-page/IMPLEMENTATION.md`), và thiết lập theo dõi tiến độ (`docs/b2b-home-page/PROGRESS.md`).
- **Phase 1 hoàn tất**: Khởi tạo addon `b2b_website`, sao chép tài nguyên `brand-kit`, xây dựng `_brand_tokens.scss`, `layout.scss`, và `views/layout/website_layout.xml`. Đã kiểm tra cú pháp Python & XML hợp lệ.
- **Phase 2 hoàn tất**: Tạo 4 model/extension (`product.public.category`, `product.template`, `b2b.promo.banner`, `b2b.search.keyword`), `ir.model.access.csv`, và 5 file XML Backend views/menus chuẩn Odoo 19 (`<list>`). Đã kiểm tra Python, XML và `isort` hợp lệ.
- **Phase 3 hoàn tất**: Xây dựng `controllers/main.py` (5 JSON routes), 3 Snippets độc lập (`s_b2b_hero_search`, `s_b2b_category_grid`, `s_b2b_promo_carousel`) kèm SCSS/JS và `snippet_options.xml`. Đã kiểm tra Python, XML và `isort` hợp lệ.
- **Phase 4 hoàn tất**: Hoàn thiện `s_b2b_product_showcase` (Kiểu 1 & 2), `s_b2b_highlight_groups` (3 nhóm + dot carousel), `snippet_options.xml` và `homepage_default.xml`. Đã kiểm tra Python, XML và `isort` hợp lệ.
- **Phase 5 hoàn tất**: Tạo `data/b2b_homepage_seed.xml`, `i18n/en_US.po`, `i18n/vi.po`, và `tests/test_b2b_homepage.py`. Đã kiểm tra Python, XML và `isort --check-only b2b_website` pass; runtime Odoo `HttpCase` chờ chạy trên server Odoo 19.

---

## Files Changed
- `b2b_website/__init__.py`
- `b2b_website/__manifest__.py`
- `b2b_website/static/description/icon.png`
- `b2b_website/static/src/img/logos/*`
- `b2b_website/static/src/img/imagery/*`
- `b2b_website/static/src/scss/_brand_tokens.scss`
- `b2b_website/static/src/scss/layout.scss`
- `b2b_website/views/layout/website_layout.xml`
- `b2b_website/models/__init__.py`
- `b2b_website/models/product_public_category.py`
- `b2b_website/models/product_template.py`
- `b2b_website/models/b2b_promo_banner.py`
- `b2b_website/models/b2b_search_keyword.py`
- `b2b_website/security/ir.model.access.csv`
- `b2b_website/views/backend/product_public_category_views.xml`
- `b2b_website/views/backend/product_template_views.xml`
- `b2b_website/views/backend/b2b_promo_banner_views.xml`
- `b2b_website/views/backend/b2b_search_keyword_views.xml`
- `b2b_website/views/backend/b2b_menus.xml`
- `b2b_website/controllers/__init__.py`
- `b2b_website/controllers/main.py`
- `b2b_website/views/snippets/s_b2b_hero_search.xml`
- `b2b_website/views/snippets/s_b2b_category_grid.xml`
- `b2b_website/views/snippets/s_b2b_promo_carousel.xml`
- `b2b_website/views/snippets/snippet_options.xml`
- `b2b_website/static/src/scss/snippets/s_b2b_hero_search.scss`
- `b2b_website/static/src/scss/snippets/s_b2b_category_grid.scss`
- `b2b_website/static/src/scss/snippets/s_b2b_promo_carousel.scss`
- `b2b_website/static/src/js/snippets/s_b2b_hero_search.js`
- `b2b_website/static/src/js/snippets/s_b2b_category_grid.js`
- `b2b_website/static/src/js/snippets/s_b2b_promo_carousel.js`
- `b2b_website/views/snippets/s_b2b_product_showcase.xml`
- `b2b_website/views/snippets/s_b2b_highlight_groups.xml`
- `b2b_website/views/layout/homepage_default.xml`
- `b2b_website/static/src/scss/snippets/s_b2b_product_showcase.scss`
- `b2b_website/static/src/scss/snippets/s_b2b_highlight_groups.scss`
- `b2b_website/static/src/js/snippets/s_b2b_product_showcase.js`
- `b2b_website/static/src/js/snippets/s_b2b_highlight_groups.js`
- `b2b_website/data/b2b_homepage_seed.xml`
- `b2b_website/i18n/en_US.po`
- `b2b_website/i18n/vi.po`
- `b2b_website/tests/__init__.py`
- `b2b_website/tests/test_b2b_homepage.py`

## Architectural Decisions
- **Addon mới `b2b_website`**: Tách hoàn toàn khỏi `b2b_trade_portal` cũ (giữ bản cũ làm tham khảo đến khi hoàn tất).
- **Hybrid Modular Snippets**: 5 Snippets độc lập (`s_b2b_hero_search`, `s_b2b_category_grid`, `s_b2b_product_showcase`, `s_b2b_highlight_groups`, `s_b2b_promo_carousel`) kết hợp dữ liệu động Backend và Snippet Options chuyển đổi Kiểu 1 ↔ Kiểu 2.
- **Brand Kit Tokens**: Tập trung toàn bộ biến màu (`#b81e20`, `#1f425d`, `#f7f7f7`), radius (`3px`/`5px`), và typography vào `_brand_tokens.scss`.

## Lessons Learned
- **Odoo 19 Website Builder**: Template `website.snippet_options` đã bị loại bỏ; tùy chọn Snippet phải dùng OWL `BaseOptionComponent` + `Plugin` (`registry.category("website-plugins")`) và `<BuilderRow>`/`<BuilderSelect>` trong bundle `website.website_builder_assets`. Đã cập nhật rule này vào `.agents/rules/odoo-19-addon-dev.md`.
