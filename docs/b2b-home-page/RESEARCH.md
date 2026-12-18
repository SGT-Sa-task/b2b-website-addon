# b2b-home-page Research

## Overview

Xây dựng lại **mới hoàn toàn** addon B2B Website (`b2b_website`) cho **Odoo 19**, tập trung trước tiên vào **Trang chủ (Homepage)** với 5 khu vực chức năng theo tài liệu yêu cầu và 6 ảnh chụp màn hình tham khảo trong `.agents/docs/raw-requiments/images-home-page/`, áp dụng đồng bộ bộ nhận diện **Saigon Trade Brand Kit** (`brand-kit/BRAND.md`, `brand-kit/brand.json`).

Mục tiêu cốt lõi là kiến trúc **Hybrid Modular Snippets + Dynamic Backend Data**: cho phép nhân viên vận hành/Marketing kéo-thả, sắp xếp và chuyển đổi bố cục trực tiếp trên **Odoo Website Editor**, đồng thời quản lý dữ liệu động (Danh mục, Sản phẩm nổi bật, Khuyến mãi, Từ khóa tìm kiếm) tập trung tại **Backend Odoo**.

---

## Problem Statement

1. **Code cũ khó bảo trì**: Addon `b2b_trade_portal` hiện tại viết toàn bộ giao diện tập trung trong một file `views/website_templates.xml` dài 1.088 dòng, các section dính chặt vào nhau nên rất khó chỉnh sửa từng thành phần riêng lẻ hoặc thay đổi bố cục.
2. **Thiếu tính linh hoạt cho người vận hành**: Chưa có cơ chế Snippet kéo-thả hoặc Snippet Options để bật/tắt thành phần, chuyển đổi giữa các phương án hiển thị sản phẩm (Kiểu 1 vs Kiểu 2), hay quản lý Banner Khuyến mãi / Từ khóa gợi ý từ Backend.
3. **Cần đồng bộ giao diện tham khảo**: 6 ảnh tham khảo đến từ nhiều trang khác nhau (Taiwantrade, ExportersIndia, DirectIndustry, Agoda) với màu sắc và phong cách khác nhau — cần quy chuẩn hóa về một ngôn ngữ thiết kế thống nhất theo Saigon Trade Brand Kit.

---

## User Stories / Use Cases

- **Người mua / Khách truy cập B2B**:
  - Truy cập trang chủ `/` thấy ngay danh mục ngành hàng bên trái và thanh tìm kiếm lớn ở Hero Banner kèm từ khóa gợi ý để tìm nhanh sản phẩm/nhà cung cấp.
  - Duyệt nhanh lưới danh mục ngành hàng (8×2) hoặc xem các nhóm nổi bật (`TOP TRENDING`, `GIÁ TỐT NHẤT`, `SẢN PHẨM MỚI`).
  - Xem danh sách sản phẩm theo bố cục trực quan (Kiểu 1: thẻ dọc nhiều thông số; hoặc Kiểu 2: thẻ ngang kèm mô tả & nút CTA) và các chương trình khuyến mãi qua carousel.
- **Nhân viên Marketing / Vận hành**:
  - Mở Odoo Website Editor để kéo-thả thứ tự 5 khu vực trên trang chủ, sửa tiêu đề/nút CTA tĩnh, hoặc chọn **Kiểu 1 / Kiểu 2** cho khu vực Sản phẩm trên thanh Snippet Options.
  - Vào Backend Odoo để thêm/sửa/ẩn Banner Khuyến mãi (có ngày hiệu lực), Từ khóa gợi ý tìm kiếm, gắn icon cho Danh mục và phân nhóm sản phẩm nổi bật (`trending`, `best_offer`, `new_arrival`), hỗ trợ cả Tiếng Việt & Tiếng Anh.

---

## Technical Research

### Approach Options

1. **Phương án 1 (Đã chọn): Hybrid Modular Snippets + Dynamic Backend Data**
   - Mỗi khu vực là 1 Snippet độc lập (`s_b2b_hero_search`, `s_b2b_category_grid`, `s_b2b_product_showcase`, `s_b2b_highlight_groups`, `s_b2b_promo_carousel`) với file XML, SCSS, JS riêng biệt.
   - Kết hợp `website.snippets` + `website.snippet_options` (Odoo 19) để kéo-thả và đổi layout (`we-select` / `data-select-class`).
   - Dữ liệu động nạp qua JSON Controller / `publicWidget` vào vùng `o_not_editable`.
   - *Ưu điểm*: Dễ bảo trì từng phần, trải nghiệm WYSIWYG tốt, không bị "đóng băng" HTML tĩnh.
2. **Phương án 2: Backend Section Configurator (`b2b.home.section`)**
   - Quản lý 100% thứ tự và cấu hình qua model Backend.
   - *Nhược điểm*: Mất tính năng kéo-thả trực quan trên Odoo Website Builder.
3. **Phương án 3: Static Snippets + CSS-Driven Layout Switch**
   - Tối giản model Backend, chủ yếu dùng QWeb tĩnh và CSS class.
   - *Nhược điểm*: Thiếu chỗ quản lý Banner Khuyến mãi / Từ khóa gợi ý và dễ lệch dữ liệu động khi người dùng sửa HTML trên Editor.

### Recommended Approach

Chọn **Phương án 1 (Hybrid Modular Snippets + Dynamic Backend Data)** vì đáp ứng chính xác nhu cầu vừa dễ kéo-thả/chỉnh sửa ngoài web, vừa quản lý dữ liệu tập trung ở Backend, đồng thời tách biệt hoàn toàn code từng khu vực.

### Required Technologies

- **Odoo 19** (`website`, `website_sale`):
  - Template inheritance: `website.snippets` (đăng ký block vào palette) và `website.snippet_options` (cấu hình `<we-select>`, `<we-button data-select-class="...">`).
  - Frontend JS: `@web/public/widget` (`publicWidget.Widget.extend`) cho nạp dữ liệu động từ JSON routes (`/b2b/api/homepage/...`) và điều khiển carousel.
  - Backend Views: Chuẩn Odoo 19 dùng `<list>` (không dùng `<tree>`), `res.partner` không dùng trường `mobile` (hợp nhất vào `phone`), dịch thuật dùng `from odoo.tools.translate import _`.
  - Linter/Typing (theo `pyproject.toml`): `isort` (black profile, line_length=88), `ruff` (E501), `pyright`/`pyrefly` với `odoo-stubs`.

### Data Requirements

1. **`product.public.category` (mở rộng)**:
   - `b2b_icon_class` (`Char`), `b2b_icon_image` (`Image`), `b2b_show_on_home` (`Boolean`), `sequence`.
2. **`product.template` (mở rộng)**:
   - `b2b_highlight_group` (`Selection`: `trending`, `best_offer`, `new_arrival`)
   - `b2b_discount_percent` (`Integer`)
   - `b2b_moq` (`Char`, `translate=True`), `b2b_unit_label` (`Char`, `translate=True`)
   - `b2b_spec_summary` (`Char`, `translate=True`)
   - `b2b_brand_logo` (`Image`), `b2b_supplier_name` (`Char`), `b2b_has_video` (`Boolean`)
3. **`b2b.promo.banner` (model mới)**:
   - `name` (`Char`, `translate=True`), `image` (`Image`), `target_url` (`Char`), `sequence` (`Integer`), `active` (`Boolean`), `date_start` (`Date`), `date_end` (`Date`).
4. **`b2b.search.keyword` (model mới)**:
   - `name` (`Char`, `translate=True`), `target_url` (`Char`), `sequence` (`Integer`), `active` (`Boolean`).

---

## UI/UX Considerations

- **Brand Kit Tokens (`_brand_tokens.scss`)**:
  - Màu chính: Saigon Crimson `#b81e20` (header, tiêu đề section, CTA chính; `#840305` cho CTA header).
  - Màu phụ: Maritime Navy `#1f425d` (links, lớp phủ hero `rgba(31, 66, 93, 0.6)`).
  - Nền & Card: Pure White `#ffffff`, Soft Alabaster `#f7f7f7`, Border `#ebebeb`, Charcoal Ink `#222222`, Slate Grey `#666666`.
  - Hình khối: Container `max-width: 1290px`, button radius `3px`, card radius `5px`, tránh pill bo tròn quá mức hoặc gradient tím/xanh lệch tông Brand Kit.
- **5 khu vực giao diện**:
  1. `s_b2b_hero_search`: Sidebar danh mục trái + Hero phải (ảnh `hero-container-ship.webp` + scrim Navy, thanh tìm kiếm + từ khóa gợi ý + 4 nút hành động nhanh).
  2. `s_b2b_category_grid`: Lưới 8×2 trên desktop (co giãn 4/2 cột trên tablet/mobile) + ô cuối `Xem thêm danh mục`.
  3. `s_b2b_product_showcase`: Chuyển đổi **Kiểu 1** (6 cột dọc: badge `Mới`/`Video`, logo hãng, tên, mã, tag thông số) ↔ **Kiểu 2** (3 cột ngang: ảnh trái, mô tả + nút CTA `#b81e20` phải).
  4. `s_b2b_highlight_groups`: 3 cột card **TOP TRENDING**, **GIÁ TỐT NHẤT**, **SẢN PHẨM MỚI**, mỗi cột có dot pagination chuyển nhóm 3 sản phẩm mini.
  5. `s_b2b_promo_carousel`: Carousel banner ngang kèm nút mũi tên trái/phải.

---

## Integration Points

- **Odoo `website` & `website_sale`**:
  - Kế thừa `website.layout` cho Header/Footer chuẩn Brand Kit (`logos/header-logo.webp`, `logos/footer-logo.webp`).
  - Tìm kiếm từ `s_b2b_hero_search` và link danh mục dẫn về route `/shop` chuẩn của `website_sale` (hoặc trang kết quả có sẵn).
- **Tài nguyên hiện có trong workspace**:
  - Ảnh & Logo từ `brand-kit/logos/` và `brand-kit/imagery/` được đóng gói vào `b2b_website/static/src/img/`.

---

## Risks and Challenges

- **Rủi ro sửa nhầm vùng động trên Website Editor**: Nếu người dùng click sửa trực tiếp vào danh sách sản phẩm/danh mục đang render trên Editor, Odoo có thể lưu HTML tĩnh đè lên dữ liệu động.
  - *Giảm thiểu*: Bọc vùng render động trong class `o_not_editable` và tách phần tiêu đề/nút tĩnh ra ngoài.
- **Lệch chiều cao card khi tên/thông số dài hoặc thiếu ảnh**:
  - *Giảm thiểu*: Dùng CSS `line-clamp` (1–2 dòng), `aspect-ratio` cố định cho khung ảnh, và fallback ảnh mặc định khi sản phẩm/hãng chưa có ảnh.
- **Lộ dữ liệu chưa xuất bản**:
  - *Giảm thiểu*: Mọi JSON endpoint `auth="public"` bắt buộc lọc theo `website_published=True` / `request.website.sale_product_domain()` và kiểm tra `active` + ngày hiệu lực `date_start`/`date_end`.

---

## Open Questions

- Tên kỹ thuật chính thức của addon mới (`b2b_website` hay thay thế trực tiếp thư mục `b2b_trade_portal`?) — có thể chốt trước khi tạo skeleton ở pha implementation.

---

## References

- Design Document: [b2b-website-homepage-design.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/docs/b2b-website-homepage-design.md)
- Brand Guidelines: [BRAND.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/brand-kit/BRAND.md), [brand.json](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/brand-kit/brand.json)
- Reference Screenshots: [images-home-page](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/docs/raw-requiments/images-home-page)
- Workspace Rules: [odoo-19-addon-dev.md](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/.agents/rules/odoo-19-addon-dev.md), [pyproject.toml](file:///e:/ProjectArchive/SaigonTrade/other-tasks/b2b-website-addon/pyproject.toml)
