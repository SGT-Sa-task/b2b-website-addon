# DESIGN.md — Saigon Trade (SGT) B2B Trade Portal

> **Project**: B2B Saigon Trade (SGT) Website  
> **Brand Identity**: CÔNG TY TNHH SÀI GÒN TRADE (`https://saigontrade.vn/`)  
> **Tagline**: *Giải pháp thâm nhập và mở rộng thị trường tại Việt Nam*  
> **Purpose**: Authoritative B2B marketplace and trade connection platform linking domestic and international suppliers, manufacturers, distributors, and buyers across Vietnam.

---

## 1. Visual Theme & Aesthetic Direction

- **Design Language**: Corporate B2B Trade & Maritime Logistics — authoritative, high-trust, structured, and data-clear.
- **Visual Posture**: Crisp white (`#ffffff`) and soft alabaster (`#f7f7f7`) alternating surfaces anchored by **Saigon Crimson (`#b81e20`)** for primary brand authority and actions, paired with **Maritime Navy (`#1f425d`)** for links, trust accents, and hero scrim overlays.
- **Geometry**: Sharp corporate precision — `3px` corner radius on buttons and form inputs; `5px` corner radius on cards and feature panels; subtle `1px` `#ebebeb` hairlines to organize dense B2B catalogs without visual clutter.
- **Language & Tone**: All visible UI labels, navigation, badges, headings, tables, forms, and sample copy must be in **Vietnamese** using professional B2B trade vocabulary (*nhà cung cấp, đại lý, nhà phân phối, báo giá, số lượng tối thiểu (MOQ), ngành hàng, trụ sở*).

---

## 2. Color Palette & Semantic Tokens

Use exact tokens from the Saigon Trade Brand Kit:

| Token Role | Name | Hex | OKLCH | Usage |
| :--- | :--- | :--- | :--- | :--- |
| `background` | Pure White | `#ffffff` | `oklch(100% 0 0)` | Page canvas, product/company cards, specification tables |
| `surface` | Soft Alabaster | `#f7f7f7` | `oklch(97.6% 0 0)` | Alternating section backgrounds, zebra table rows, sidebar panels |
| `surface-input` | Input Alabaster | `#f8f8f8` | `oklch(97.9% 0 0)` | Search inputs, quote form fields (`border: none` or `1px solid #ebebeb`) |
| `surface-footer` | Footer Neutral | `#f3f3f3` | `oklch(96.4% 0 0)` | Footer background and secondary contact bars |
| `foreground` | Charcoal Ink | `#222222` | `oklch(25.2% 0 0)` | Primary headings, product titles, body copy, table values |
| `muted` | Slate Grey | `#666666` | `oklch(51% 0 0)` | Secondary descriptions, metadata labels, subtitles |
| `border` | Light Hairline | `#ebebeb` | `oklch(94% 0 0)` | Card dividers, table gridlines, floating image frames |
| `accent` | Saigon Crimson | `#b81e20` | `oklch(48.3% 0.175 24.4)` | Header bar, section eyebrows/H2s, primary CTAs, active tabs, badges |
| `accent-dark` | Deep Crimson | `#840305` | `oklch(35.8% 0.145 24.4)` | Header CTA button, button hover states |
| `accent-secondary` | Maritime Navy | `#1f425d` | `oklch(37.2% 0.068 242.5)` | Text links, hero scrim (`rgba(31, 66, 93, 0.6)`), verified trust highlights |

### Semantic Badges & Status Accents
- **Active / Verified (`Còn hiệu lực` / `Đã xác thực`)**: Soft emerald tint (`#e8f5e9` background, `#1b5e20` text).
- **New / Hot (`MỚI` / `HOT`)**: Saigon Crimson (`#b81e20` background, `#ffffff` text) or compact top-left ribbon tag.
- **Discount (`-15%`, `-20%`)**: Solid `#b81e20` badge with `#ffffff` bold text.

---

## 3. Typography & Hierarchy

- **Font Stack**: Clean system geometric/grotesque sans-serif (`system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`) for crisp Vietnamese diacritics and dense tabular readability.
- **Type Scale**:
  - **Hero Headline**: `48px–64px`, weight `400–600`, `line-height: 1.2`, `#ffffff` over Maritime Navy scrim.
  - **Section Heading (`H2`)**: `26px–40px`, uppercase or title-case bold (`700`), `#b81e20` or `#222222` (matching homepage section prominence).
  - **Section Eyebrow (`H3`)**: `16px–18px`, weight `600`, `#b81e20`.
  - **Page / Product Title (`H1`)**: `22px–26px`, weight `700`, `line-height: 1.35`, `#222222`.
  - **Card Title**: `14px–16px`, weight `600–700`, `#222222`, clamped to 2 lines.
  - **Body Copy**: `15px–16px`, weight `400`, `line-height: 1.6`, `#222222` (primary) / `#666666` (secondary).
  - **Metadata & Table Cells**: `13px–14px`, weight `400–500`, tabular numerals for prices, dates, and quantities.
  - **CTA Buttons**: `13px–14px`, weight `700`, uppercase or sentence-case bold, high contrast.

---

## 4. Layout System, Shape & Elevation

- **Container**: Centered `max-width: 1290px`, horizontal padding `16px–24px` (`margin: 0 auto`).
- **Section Rhythm**: Alternate full-width `#ffffff` and `#f7f7f7` bands with generous `40px–56px` vertical section spacing.
- **Border Radius**:
  - Buttons & Inputs: `3px` (strictly avoid pill-shaped primary CTAs).
  - Cards, Banners & Panels: `5px`.
  - Category Icon Frames & Consultant Avatars: `50%` (circular) with `2px–4px` `#ffffff` or `#ebebeb` frame.
- **Elevation**:
  - Feature / Seller Cards: `0px 16px 32px 0px rgba(51, 51, 51, 0.06)`.
  - News / Highlight Cards: `0px 0px 50px 0px rgba(0, 0, 0, 0.10)`.
  - Catalog Grid Cards: flat `#ffffff` with `1px solid #ebebeb` border; subtle shadow on hover.

---

## 5. Core Reusable Components

1. **Top Navigation Header**:
   - Full-width Saigon Crimson (`#b81e20`) bar with `header-logo.webp` (horizontal lockup) on the left, clean single-row Vietnamese navigation (`Trang chủ`, `Sản phẩm cần bán`, `Sản phẩm cần mua`, `Doanh nghiệp`, `Khuyến mãi`, `Liên hệ`), and a `#840305` `3px`-radius CTA button (`NHẬN TƯ VẤN` / `ĐĂNG TIN B2B`).
2. **Primary & Secondary Buttons**:
   - **Primary**: Solid `#b81e20`, `#ffffff` bold text, `3px` radius, `44px–49px` height (`33px` in header).
   - **Secondary / Outline**: `#ffffff` background, `1.5px solid #b81e20`, `#b81e20` bold text, `3px` radius.
3. **Form Inputs & Quote Panels**:
   - `#f8f8f8` background, `3px` radius, `44px–56px` height, `0 16px` padding, subtle focus ring in `#1f425d` or `#b81e20`.
4. **Saigon Trade Direct Support Box** (for Product Detail Pages):
   - Compact high-conversion card placed in the right sidebar (`Cột 3`) directly beneath the company profile card.
   - Contains:
     1. Full-width Crimson CTA: **`Gọi 0939 632 525`** (phone icon + bold number).
     2. Full-width Outline CTA: **`Liên hệ người bán`** (scrolls/links to phone reveal or quote form).
     3. **`Đội ngũ tư vấn hỗ trợ ngay`** section with **3 framed circular avatars** of Saigon Trade consultants (each framed with crisp `#ffffff` border + `#ebebeb` outer ring/shadow).

---

## 6. Page-by-Page Layout Specifications

### Page A: Homepage (`Trang chủ`)
Structure the homepage into **5 sequential functional zones** inside the `1290px` layout:

1. **Zone 1 — Thanh tìm kiếm (Hero & Category Search Hub)**:
   - **Split Hero Container**:
     - **Left Sidebar (~22%)**: `Danh mục` panel with `"Xem tất cả >"` link and vertical list of B2B categories (Máy móc thiết bị, Ô tô & Xe máy, Điện & Điện tử, Ngũ kim & Cơ khí, Nông sản & Thực phẩm, Gia dụng, Hóa chất, Điện tử tiêu dùng, Máy tính) with small monochrome icons and right chevrons `>`.
     - **Right Hero Banner (~78%)**: Full-bleed maritime/port container ship photography with `rgba(31, 66, 93, 0.6)` Maritime Navy scrim.
       - Eyebrow label (`SaigonTrade.vn`) + Hero Headline (*Nền tảng giao thương B2B hàng đầu tại Việt Nam*).
       - Unified Search Bar (`3px` radius): text input (`Tìm kiếm sản phẩm, danh mục hoặc nhà cung cấp...`), `Bộ lọc nâng cao ▼` dropdown, `#b81e20` `Tìm kiếm` button, and optional secondary assistant pill/button (`Tư vấn nhanh`).
       - `Gợi ý tìm kiếm:` clickable keyword tags below the search bar (*Ống nhựa công nghiệp, Chăm sóc cá nhân, Phụ tùng ô tô, May mặc, Linh kiện cơ khí*).
       - Bottom Utility Bar inside hero (dark translucent strip): 4 icon links (*Mua sỉ ngay*, *Kết nối nhà cung cấp*, *Tìm đối tác tại Việt Nam*, *Chi nhánh gần nhất*).

2. **Zone 2 — Phân loại (Browse by Categories Grid)**:
   - Heading: **`Danh mục ngành hàng`**.
   - **2 rows × 8 columns (16 tiles)** on desktop: each tile features a circular icon badge (`#f7f7f7` fill, `#1f425d` / `#b81e20` line icon) + concise Vietnamese category label underneath.
   - Final 16th tile: highlighted **`Xem thêm danh mục`** with circular right-arrow icon (`>`).

3. **Zone 3 — Sản phẩm (Dual Product Display Modes)**:
   - **Cách thể hiện sản phẩm 1 — Featured Product Showcase (Top block)**:
     - 3-column horizontal showcase grid separated by `1px solid #ebebeb` vertical hairlines.
     - Each column pairs a large square product photo (left) with an uppercase product title, 2–3 line description, and a sharp `3px`-radius Crimson button **`XEM CHI TIẾT`** (right).
   - **Cách thể hiện sản phẩm 2 — Product Catalog Row (Bottom block)**:
     - Top bar with `"Xem tất cả (số lượng)"` link on the right.
     - 6-column compact product card row. Each card displays: top-left **`MỚI`** badge, clean product photo, supplier/brand logo or name, 2-line product title, and 3 concise technical spec bullets (e.g., *Mẫu mã, Kích thước, Công suất / MOQ*).

4. **Zone 4 — Nhóm danh mục nổi bật (3-Column Highlight Panels)**:
   - 3 equal side-by-side white cards (`5px` radius, soft elevation shadow), each with a header, subtitle, `"Xem tất cả"` link, featured top banner strip, 3 mini product cards, and carousel pagination dots:
     1. **TOP TRENDING**: *Sản phẩm xu hướng trên thị trường* — mini cards with image, title, price range, MOQ.
     2. **GIÁ TỐT NHẤT**: *Ưu đãi giá sỉ tốt nhất cho doanh nghiệp* — mini cards with Crimson discount badge (`-20%`, `-15%`), title, price, MOQ.
     3. **SẢN PHẨM MỚI**: *Cập nhật mới nhất cho chuỗi cung ứng* — mini cards with supplier brand/product photo, title, and supplier name.

5. **Zone 5 — Khuyến mãi (Promotional Offers Carousel)**:
   - Header: **`Chương trình ưu đãi & khuyến mãi`** (left) + **`Xem tất cả >`** (right).
   - Horizontal carousel displaying 3+ wide promotional banner cards (`5px` radius) with a circular `>` next-arrow control on the right edge.
   - Banner artwork uses Saigon Crimson (`#b81e20`), Maritime Navy (`#1f425d`), and clean white typography (no neon purple/pink gradients).

---

### Page B: Trang sản phẩm cần bán (`Product For Sale Detail`)
- **Breadcrumb**: `Trang chủ > Ngành hàng > Danh mục con > Tên sản phẩm`.
- **Main Layout**: Strict **3-column grid with `1/5 - 3/5 - 1/5` ratio** (`grid-template-columns: 1fr 3fr 1fr`, gap `20px–24px`).
  - **Cột 1 (`1/5` — 20%)**:
    - Primary product image box (`#ffffff`, `1px solid #ebebeb`, `5px` radius) with share icon button in top-right.
    - Horizontal thumbnail gallery strip below with `<` `>` navigation arrows.
  - **Cột 2 (`3/5` — 60%)**:
    - Top category/status badges (e.g., `Cần bán`, `Toàn quốc`).
    - Product Title (`H1`, bold `#222222`).
    - Key Pricing & Listing Metadata block: Price range (`200.000₫ - 1.000.000₫ / Đơn vị` + `Nhận báo giá` link), `Số lượng tối thiểu (MOQ)`, `Nhà cung cấp`, `Trạng thái` (`Còn hiệu lực`), `Ngày đăng`, `Ngày hết hạn`.
    - **Bảng thông số (`Thông số kỹ thuật`)**: 2-column structured table (`#f7f7f7` label cell / `#ffffff` value cell, `1px solid #ebebeb` borders) covering Material, Application, Certifications, Dimensions, Capacity, Supply Type, Target Region, etc.
    - **Mô tả sản phẩm (`Tổng quan sản phẩm & Chính sách hợp tác`)**: Clean structured prose + bulleted partner benefits + `Giới thiệu nhà cung cấp`.
  - **Cột 3 (`1/5` — 20%)**:
    - **Box 1 — Thông tin công ty (`Thông tin nhà cung cấp`)**:
      - Company logo + Name + Verified badge.
      - **Quốc gia / Địa chỉ** (flag + province/country).
      - **Năm thành lập / Thời gian tham gia** + Tỷ lệ phản hồi (`100%`).
      - **Ngành nghề** (`Nhà sản xuất / Nhà phân phối`).
      - Action buttons (`Đăng ký ngay`, `Theo dõi`, `Xem SĐT`, `Liên hệ nhà cung cấp`) + Quick Quote mini-widget (`Số lượng`, `Đơn vị`, `Nhận báo giá ngay`).
    - **Box 2 — Box hỗ trợ Saigon Trade (MUST sit directly below Box 1 inside Cột 3)**:
      - Button 1 (Primary Crimson `#b81e20`, `3px` radius): **`Gọi 0939 632 525`**.
      - Button 2 (Outline Crimson `#b81e20`, `3px` radius): **`Liên hệ người bán`** (links/scrolls to SĐT or opens inquiry form).
      - Heading **`Đội ngũ tư vấn hỗ trợ ngay`** + **3 framed consultant avatars** (3 circular portraits with clean white/grey borders).

---

### Page C: Trang sản phẩm cần mua (`Product Wanted / RFQ Detail`)
- **Main Layout**: Identical **3-column `1/5 - 3/5 - 1/5` (`20% - 60% - 20%`)** grid structure as Page B (`Trang sản phẩm cần bán`).
  - **Cột 1 (`1/5`)**: Reference product image / procurement illustration + thumbnail strip.
  - **Cột 2 (`3/5`)**:
    - Badge `Cần mua` + `Toàn quốc` (or region), Title of the procurement request (`Cần mua / Tìm nhà cung cấp ...`), basic listing dates (`Trạng thái`, `Ngày đăng`, `Ngày hết hạn`).
    - **STRICT OMISSION**: **Remove Price (`Giá`) and Specifications Table (`Bảng thông số`) completely.**
    - **Retained Content**: Only keep the **Product Wanted Description (`Mô tả sản phẩm cần mua`)** detailing buyer requirements, expected standards, delivery terms, and cooperation notes.
  - **Cột 3 (`1/5`)**:
    - Buyer Company Info card (Tên công ty, Quốc gia/Địa điểm, Năm thành lập, Ngành nghề, nút gửi chào giá).
    - Below it in Cột 3: Same Saigon Trade Support Box (`Gọi 0939 632 525`, `Liên hệ người mua` / điền form, and `Đội ngũ tư vấn hỗ trợ ngay` with 3 framed consultant avatars).

---

### Page D: Trang công ty (`Company Profile Page`)
- **Mandatory Fields**:
  1. **Tên công ty**
  2. **Ngành nghề**
  3. **Trụ sở**
  4. **Website**
  5. **Sản phẩm công ty**
- **Layout Structure**:
  - **Company Header Card**:
    - Left: Company logo (`#ffffff` framed), **Tên công ty**, short tagline, `Doanh nghiệp đã xác thực` badge, **Ngành nghề**, **Trụ sở** (address + country flag), and `Năm thành lập`.
    - Right: Primary CTA **`Liên hệ ngay`** (`#b81e20`) and Secondary CTA **`Yêu cầu báo giá`** (outline).
    - Bottom of Header Card: Horizontal tab bar (`Giới thiệu`, `Sản phẩm`, `Catalog & Video`, `Tin tức`, `Ưu đãi`).
  - **2-Column Main Content Below Header**:
    - **Left / Main Column (~68%)**:
      - **Thông tin doanh nghiệp (`THÔNG TIN CHUNG`)**: Structured key-value list displaying **Website** chính thức (clickable `#1f425d` link), Mã thành viên / MST, Thời gian hoạt động, Năm thành lập, Quy mô nhân sự, **Ngành nghề**, and count of **Sản phẩm đang niêm yết**.
      - **Ảnh giới thiệu doanh nghiệp**: Full-width company banner/facility visual.
      - **Sản phẩm công ty (`SẢN PHẨM NỔI BẬT CỦA CÔNG TY`)**: Clean 3–4 column product grid linking to the company's listed products.
    - **Right Sticky Sidebar (~32%)**:
      - **`YÊU CẦU BÁO GIÁ` Form Card**:
        - Radio options: `Ông` / `Bà`.
        - Inputs (`#f8f8f8`, `3px` radius): `Họ và tên *`, `Email doanh nghiệp *`, `Tên công ty *`, `Số điện thoại`, `Chủ đề yêu cầu *` (select dropdown), `Nội dung yêu cầu *` (textarea).
        - Full-width Crimson submit button: **`GỬI YÊU CẦU BÁO GIÁ`**.

---

## 7. Guardrails (Do's & Don'ts)

- **DO**: Keep Saigon Crimson (`#b81e20`), Pure White (`#ffffff`), Soft Alabaster (`#f7f7f7`), and Maritime Navy (`#1f425d`) strictly consistent across all 4 pages.
- **DO**: Enforce the exact **`1/5 - 3/5 - 1/5`** (`20% - 60% - 20%`) desktop proportions on both Product For Sale and Product Wanted pages.
- **DO**: Place the `Gọi 0939 632 525`, `Liên hệ người bán`, and `Đội ngũ tư vấn hỗ trợ ngay` (3 framed avatars) box **inside Column 3 directly below Company Info**.
- **DO**: Strip the price block and specifications table completely from the **Sản phẩm cần mua** page.
- **DON'T**: Use purple/indigo gradients, neon accents, rounded pill primary buttons, or consumer retail slang.
- **DON'T**: Omit any of the 5 mandatory fields (*Tên công ty, Ngành nghề, Trụ sở, Website, Sản phẩm công ty*) on the Company Profile page.
