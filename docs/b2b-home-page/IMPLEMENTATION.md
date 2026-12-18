# b2b-home-page Implementation Plan

## Overview

Triển khai addon mới **`b2b_website`** trên **Odoo 19** theo kiến trúc **Hybrid Modular Snippets + Dynamic Backend Data** đã chốt trong [RESEARCH.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/docs/b2b-home-page/RESEARCH.md), áp dụng đồng bộ **Saigon Trade Brand Kit** cho 5 khu vực Homepage:

1. Thanh tìm kiếm (`s_b2b_hero_search`)
2. Phân loại ngành hàng (`s_b2b_category_grid`)
3. Sản phẩm — Kiểu 1 & Kiểu 2 (`s_b2b_product_showcase`)
4. Nhóm danh mục nổi bật (`s_b2b_highlight_groups`)
5. Khuyến mãi (`s_b2b_promo_carousel`)

Addon cũ `b2b_trade_portal` được giữ nguyên làm tài liệu tham khảo trong quá trình xây dựng và có thể gỡ bỏ sau khi `b2b_website` hoàn tất kiểm thử.

---

## Prerequisites

- Môi trường Odoo 19 đã có sẵn các module core `website` và `website_sale`.
- Bộ tài nguyên `brand-kit/` (`BRAND.md`, `brand.json`, `logos/*.webp`, `imagery/*.webp`) sẵn sàng trong workspace.
- Công cụ kiểm tra chất lượng code theo `pyproject.toml` (`ruff`, `isort`, `pyright`).

---

## Phase Summary

- **Phase 1**: Addon Skeleton, Brand Kit Tokens & Base Layout (Header/Footer)
- **Phase 2**: Backend Models, Security & Odoo 19 Admin Views (`<list>`/`<form>`)
- **Phase 3**: JSON Controllers & Snippets Nhóm 1 (Hero Search, Category Grid, Promo Carousel)
- **Phase 4**: Snippets Nhóm 2 (Product Showcase 1/2, Highlight Groups) & Default Homepage
- **Phase 5**: Seed Data, Đa ngôn ngữ (`i18n/vi.po`) & Automated Tests (`HttpCase`)

---

## Phase 1: Addon Skeleton, Brand Kit Tokens & Base Layout

### Objective

Khởi tạo khung addon `b2b_website` chuẩn Odoo 19, tích hợp toàn bộ hình ảnh/logo từ `brand-kit`, định nghĩa hệ thống biến SCSS/CSS Brand Kit và dựng Header/Footer dùng chung.

### Rationale

Tạo nền tảng giao diện thống nhất (`_brand_tokens.scss`, layout) trước để mọi Snippet ở các pha sau kế thừa đúng màu sắc (`#b81e20`, `#1f425d`, `#f7f7f7`), typography và spacing mà không bị lặp code.

### Tasks

- [ ] Tạo cấu trúc thư mục `b2b_website/` (`__init__.py`, `__manifest__.py` khai báo `depends: ['website', 'website_sale']`, `assets`).
- [ ] Sao chép tài nguyên WebP từ `brand-kit/logos/` và `brand-kit/imagery/` vào `b2b_website/static/src/img/`.
- [ ] Tạo `static/src/scss/_brand_tokens.scss` khai báo CSS Variables & SCSS mixins theo `brand.json` (màu sắc, container `1290px`, radius `3px`/`5px`, shadow, `line-clamp` helpers).
- [ ] Tạo `views/layout/website_layout.xml` và `static/src/scss/layout.scss` kế thừa `website.layout` cho Header (logo ngang + menu + CTA) và Footer chuẩn Brand Kit.

### Success Criteria

- Addon `b2b_website` cài đặt thành công trên Odoo 19 không lỗi manifest/assets.
- Header & Footer hiển thị đúng màu `#b81e20`, `#f3f3f3` và logo WebP từ `brand-kit`.

### Files Likely Affected

- `b2b_website/__init__.py`
- `b2b_website/__manifest__.py`
- `b2b_website/static/src/img/**`
- `b2b_website/static/src/scss/_brand_tokens.scss`
- `b2b_website/static/src/scss/layout.scss`
- `b2b_website/views/layout/website_layout.xml`

---

## Phase 2: Backend Models, Security & Admin Views

### Objective

Xây dựng các model dữ liệu động (hỗ trợ `translate=True`), phân quyền truy cập và giao diện quản trị Backend chuẩn Odoo 19 (`<list>`).

### Rationale

Các JSON Controller và Snippets ở Phase 3 & 4 cần schema dữ liệu hoàn chỉnh để truy vấn và hiển thị.

### Tasks

- [ ] Mở rộng `product.public.category` (`models/product_public_category.py`): thêm `b2b_icon_class`, `b2b_icon_image`, `b2b_show_on_home`, `sequence`.
- [ ] Mở rộng `product.template` (`models/product_template.py`): thêm `b2b_highlight_group`, `b2b_discount_percent`, `b2b_moq`, `b2b_unit_label`, `b2b_spec_summary`, `b2b_brand_logo`, `b2b_supplier_name`, `b2b_has_video`.
- [ ] Tạo mới `b2b.promo.banner` (`models/b2b_promo_banner.py`) và `b2b.search.keyword` (`models/b2b_search_keyword.py`).
- [ ] Khai báo `security/ir.model.access.csv` (quyền đọc public cho dữ liệu website, quyền CRUD cho nhóm Website Editor / Manager).
- [ ] Tạo Backend views (`<list>`, `<form>`) và menu quản trị dưới mục `Website` / `B2B Homepage`.

### Success Criteria

- Tất cả model mới và trường mở rộng tạo bảng thành công trong DB; Backend mở được các menu quản trị bằng `<list>` view chuẩn Odoo 19 không lỗi deprecation.

### Files Likely Affected

- `b2b_website/models/__init__.py`
- `b2b_website/models/product_public_category.py`
- `b2b_website/models/product_template.py`
- `b2b_website/models/b2b_promo_banner.py`
- `b2b_website/models/b2b_search_keyword.py`
- `b2b_website/security/ir.model.access.csv`
- `b2b_website/views/backend/*.xml`

---

## Phase 3: JSON Controllers & Snippets Nhóm 1 (Search, Categories, Promo)

### Objective

Xây dựng các JSON endpoint an toàn (`auth="public"`) và 3 Snippet đầu tiên có thể kéo-thả trên Odoo Website Editor.

### Rationale

Tách riêng 3 block có cấu trúc độc lập (Hero Search, Category Grid, Promo Carousel) để kiểm chứng luồng `website.snippets` + `publicWidget` + `o_not_editable` trước khi làm block chuyển đổi layout phức tạp hơn ở Phase 4.

### Tasks

- [ ] Tạo `controllers/main.py` cung cấp JSON API cho danh mục trang chủ, từ khóa tìm kiếm, sản phẩm showcase, nhóm nổi bật và banner khuyến mãi (bắt buộc lọc `website_published` / `active` / ngày hiệu lực).
- [ ] Xây dựng `s_b2b_hero_search` (XML + SCSS + JS): Sidebar danh mục trái + Hero ảnh tàu/cảng scrim `#1f425d` + thanh tìm kiếm + chip từ khóa gợi ý + thanh 4 nút hành động nhanh.
- [ ] Xây dựng `s_b2b_category_grid` (XML + SCSS + JS): Lưới danh mục 8×2 trên desktop (responsive 4/2 cột) + ô cuối `Xem thêm danh mục`.
- [ ] Xây dựng `s_b2b_promo_carousel` (XML + SCSS + JS): Carousel banner khuyến mãi cuộn ngang có nút điều hướng trái/phải.
- [ ] Đăng ký 3 Snippets vào `website.snippets` và thêm tùy chọn cơ bản trong `snippet_options.xml`.

### Success Criteria

- Trên Odoo Website Editor có thể kéo-thả 3 Snippets này vào trang, dữ liệu động nạp đúng qua JSON API và không lộ bản ghi chưa xuất bản.

### Files Likely Affected

- `b2b_website/controllers/__init__.py`
- `b2b_website/controllers/main.py`
- `b2b_website/views/snippets/s_b2b_hero_search.xml`
- `b2b_website/views/snippets/s_b2b_category_grid.xml`
- `b2b_website/views/snippets/s_b2b_promo_carousel.xml`
- `b2b_website/views/snippets/snippet_options.xml`
- `b2b_website/static/src/scss/snippets/*.scss`
- `b2b_website/static/src/js/snippets/*.js`

---

## Phase 4: Product Showcase (Style 1 & 2), Highlight Groups & Default Homepage

### Objective

Hoàn thiện 2 Snippets còn lại (kèm bộ chuyển đổi **Kiểu 1 ↔ Kiểu 2** trên Snippet Options) và cấu hình trang chủ `/` mặc định chứa đủ 5 khu vực.

### Rationale

Hoàn chỉnh toàn bộ 5 khu vực Homepage theo đúng thiết kế, đảm bảo người vận hành có thể chuyển đổi bố cục sản phẩm ngay trên Website Editor.

### Tasks

- [ ] Xây dựng `s_b2b_product_showcase` (XML + SCSS + JS) hỗ trợ 2 biến thể class CSS/render:
  - **Kiểu 1 (Card Grid)**: 6 cột dọc, badge `Mới`/`Video`, ảnh, logo hãng, tên, mã SP, tag thông số.
  - **Kiểu 2 (Horizontal List)**: 3 cột ngang, ảnh trái, mô tả + nút CTA `#b81e20` phải.
- [ ] Bổ sung `<we-select>` trong `snippet_options.xml` cho `s_b2b_product_showcase` để chuyển đổi **Kiểu 1 ↔ Kiểu 2** và chọn số lượng sản phẩm.
- [ ] Xây dựng `s_b2b_highlight_groups` (XML + SCSS + JS): 3 cột card **TOP TRENDING**, **GIÁ TỐT NHẤT**, **SẢN PHẨM MỚI** với carousel dot pagination chuyển từng nhóm 3 sản phẩm mini.
- [ ] Tạo template/data trang chủ mặc định (`views/layout/homepage_default.xml`) sắp xếp sẵn 5 Snippets theo thứ tự chuẩn để khi cài addon là thấy ngay Homepage hoàn chỉnh.

### Success Criteria

- Trang chủ `/` hiển thị đầy đủ 5 khu vực đúng Brand Kit và sát 6 ảnh mẫu.
- Chuyển đổi giữa **Kiểu 1** và **Kiểu 2** trên Website Editor hoạt động mượt mà, không vỡ layout trên desktop/mobile.

### Files Likely Affected

- `b2b_website/views/snippets/s_b2b_product_showcase.xml`
- `b2b_website/views/snippets/s_b2b_highlight_groups.xml`
- `b2b_website/views/snippets/snippet_options.xml`
- `b2b_website/views/layout/homepage_default.xml`
- `b2b_website/static/src/scss/snippets/s_b2b_product_showcase.scss`
- `b2b_website/static/src/scss/snippets/s_b2b_highlight_groups.scss`
- `b2b_website/static/src/js/snippets/*.js`

---

## Phase 5: Seed Data, Đa ngôn ngữ & Automated Tests

### Objective

Cung cấp dữ liệu mẫu chuẩn Saigon Trade, bản dịch Tiếng Việt/Tiếng Anh và bộ kiểm thử tự động đảm bảo chất lượng Odoo 19.

### Rationale

Đảm bảo addon hoạt động "out-of-the-box" khi cài mới và có test tự động bảo vệ các luồng phân quyền, lọc ngày hiệu lực, và render trang chủ.

### Tasks

- [ ] Tạo `data/b2b_homepage_seed.xml` (danh mục có icon, từ khóa gợi ý, banner khuyến mãi, sản phẩm mẫu đủ 3 nhóm nổi bật & 2 kiểu hiển thị).
- [ ] Tạo `i18n/vi.po` cho toàn bộ chuỗi giao diện & Backend labels (kiểm tra dùng `from odoo.tools.translate import _`).
- [ ] Viết `tests/test_b2b_homepage.py` (`HttpCase` + `TransactionCase`):
  - Kiểm tra trang `/` trả về `200 OK` và chứa đủ 5 container snippet.
  - Kiểm tra JSON API không lộ sản phẩm chưa `website_published` hoặc banner hết hạn.
  - Kiểm tra phân nhóm `trending` / `best_offer` / `new_arrival`.
- [ ] Chạy test suite Odoo 19 cho `b2b_website` và kiểm tra linter (`ruff`, `isort`, `pyright`).

### Success Criteria

- Toàn bộ test trong `test_b2b_homepage.py` pass 100%, không có cảnh báo linter/type checker.

### Files Likely Affected

- `b2b_website/data/b2b_homepage_seed.xml`
- `b2b_website/i18n/vi.po`
- `b2b_website/tests/__init__.py`
- `b2b_website/tests/test_b2b_homepage.py`

---

## Post-Implementation

- [ ] Kiểm tra hiển thị thực tế trên trình duyệt (Desktop 1290px+, Tablet, Mobile) và chế độ Odoo Website Editor.
- [ ] Xác nhận xóa/lưu trữ `b2b_trade_portal` cũ khi đã đối chiếu xong.
- [ ] Cập nhật tài liệu hướng dẫn vận hành Backend & Website Editor nếu cần.

## Notes

- Mọi file trong `b2b_website/` phải tuân thủ `pyproject.toml` (`line_length = 88`, `isort` black profile) và rule `.agents/rules/odoo-19-addon-dev.md`.
