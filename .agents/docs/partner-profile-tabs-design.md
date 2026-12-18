# Thiết kế: Khối Hồ sơ Công ty Đối tác (Banner + 2 Tab) trên Saigon Trade B2B

## 1. Tóm tắt yêu cầu (Understanding Summary)
- **Mục tiêu:** Bổ sung khối **Hồ sơ Công ty Đối tác** gồm Banner công ty + **2 Tab chính**:
  1. **Giới thiệu công ty đối tác:** Hiển thị đầy đủ hồ sơ năng lực (Năm thành lập, Quốc gia/Khu vực, Sản phẩm chính, Quy mô nhân sự/năng lực, Thị trường xuất khẩu chính, Chứng chỉ, Bài giới thiệu HTML).
  2. **Sản phẩm của công ty:** Thanh sub-tab ngang liệt kê từng sản phẩm đã xuất bản (`website_published=True`) của công ty đó; bấm vào từng sub-tab sẽ chuyển nhanh nội dung chi tiết sản phẩm tương ứng ngay bên dưới kèm nút **Yêu cầu báo giá (RFQ)** và **Xem trang chi tiết**.
- **Vị trí hiển thị (Phương án C + Bố cục 1):**
  - Nhúng ngay bên dưới phần mô tả chi tiết sản phẩm trên trang tin **Cần bán** (`/shop/<product>` khi `trade_type == 'sell'`).
  - Có trang riêng cho từng công ty đối tác tại `/partner/<model("res.partner"):partner>` khi bấm vào tên công ty trên card danh sách hoặc hộp RFQ Sticky.
- **Chuẩn giao diện:** Tuân thủ tuyệt đối `brand-kit` Saigon Trade (`#b81e20` Saigon Crimson, `#840305` Deep Crimson, `#1f425d` Maritime Navy, `#ffffff` / `#f7f7f7`, container `1290px`, bo góc `3px`/`5px`).
- **Ngoài phạm vi:** Không mở chỉnh sửa hồ sơ cho đối tác ngoài frontend (dữ liệu do nhân viên/admin Saigon Trade quản lý trong backend Odoo); không thêm tab phụ ngoài 2 tab đã chốt.

---

## 2. Giả định & Yêu cầu phi chức năng (Assumptions & NFRs)
- **Bảo mật & Quyền riêng tư:**
  - Controller truy vấn `company_partner_id` qua `sudo()` nhưng chỉ đọc các trường công khai an toàn.
  - Tuyệt đối không hiển thị `email`, `phone`, `mobile`, `vat` hay ghi chú nội bộ (`comment`) của `res.partner` ra frontend; mọi liên hệ đi qua modal RFQ, Hotline `0939 632 525` hoặc Zalo của Saigon Trade.
- **Hiệu năng & Quy mô:**
  - Giả định mỗi công ty đối tác có `1–20` sản phẩm xuất bản; render sẵn các pane bằng Bootstrap 5 tabs để chuyển đổi tức thì (`0ms` độ trễ, không cần AJAX phụ).
- **Bảo trì:**
  - Dùng chung **1 QWeb sub-template** cho cả trang chi tiết **Cần bán** và trang riêng `/partner/<partner>`.

---

## 3. Thiết kế chi tiết

### 3.1. Mô hình dữ liệu (`res.partner`)
Mở rộng `res.partner` (`b2b_trade_portal/models/res_partner.py`) và form view backend:
- `b2b_founded_year` (`Char`): Năm thành lập (vd: `2016`).
- `b2b_main_products` (`Char`): Sản phẩm chính (vd: `Nông sản, Gia vị xuất khẩu`).
- `b2b_company_scale` (`Char`): Quy mô nhân sự / năng lực (vd: `150+ nhân sự / 20 container/tháng`).
- `b2b_export_markets` (`Char`): Thị trường xuất khẩu chính (vd: `Nhật Bản, EU, Hàn Quốc`).
- `b2b_certificates` (`Char`): Chứng chỉ (vd: `ISO 22000, HACCP, Halal`).
- `b2b_intro_html` (`Html`, `sanitize_overridable=True`): Giới thiệu chi tiết công ty (văn bản, hình ảnh nhà xưởng).

### 3.2. Controller & Routing (`controllers/main.py`)
- **Mở rộng `/shop/<product>`:** Khi `product.trade_type == 'sell'` và có `company_partner_id`, truyền `b2b_partner` và `partner_products` (`product.template` có `website_published=True` và `company_partner_id == b2b_partner.id`).
- **Route mới `/partner/<model("res.partner"):partner>`:** `type='http'`, `auth='public'`, `website=True`, `sitemap=True`. Trả `404` nếu `not partner.active`. Render trang riêng dùng chung QWeb sub-template hồ sơ công ty.
- **Liên kết:** Tên công ty trên card `/shop` và Sticky RFQ Box trỏ về `/partner/<slug(b2b_partner)>`.

### 3.3. Bố cục UI (`views/website_templates.xml` & `static/src/scss/b2b_portal.scss`)
```text
+-------------------------------------------------------------------+
| [Logo 120x80]   TÊN CÔNG TY ĐỐI TÁC (22px, Bold #222222)          |
|                 • Thành lập: 2016   • [Cờ] Việt Nam (TP.HCM)      |
|                 • Sản phẩm chính: Nông sản, Gia vị xuất khẩu      |
+-------------------------------------------------------------------+
| [ Giới thiệu công ty đối tác ]  [ Sản phẩm của công ty (N) ]      | <-- Thanh Navy #1f425d, active gạch chân #b81e20
+-------------------------------------------------------------------+
| (Nội dung Tab đang chọn)                                          |
```

1. **Tab 1 — Giới thiệu công ty đối tác:**
   - Grid 2 cột **Hồ sơ năng lực** (nền `#f7f7f7`, viền `#ebebeb`, bo góc `5px`) hiển thị các trường có giá trị (tự ẩn trường trống).
   - Khối `b2b_intro_html` bên dưới.
2. **Tab 2 — Sản phẩm của công ty:**
   - Tiêu đề `SẢN PHẨM` căn giữa với 2 đường kẻ ngang `#ebebeb`.
   - Thanh sub-tab ngang liệt kê **từng sản phẩm** của công ty (cuộn ngang trên mobile, xuống dòng gọn trên desktop). Tab đang chọn có chữ `#b81e20` và gạch chân `2px`.
   - Khung nội dung sản phẩm bên dưới (2 cột):
     - *Cột trái (5/12):* Ảnh `image_512` (bo góc `5px`), nút **Yêu cầu báo giá (RFQ)** (`#b81e20`, mở `#b2bRfqModal` gắn đúng `product.id` của sub-tab) và nút **Xem trang chi tiết** (`/shop/<product>`).
     - *Cột phải (7/12):* Tên sản phẩm, bảng thông số nhanh (*Xuất xứ*, *Ngành hàng*, *Năng lực cung ứng*) và mô tả (`custom_detail_html` / `description_sale`).

### 3.4. Xử lý ngoại lệ & Kiểm thử
- **Edge cases:** Ẩn dòng trống khi thiếu thông tin hồ sơ; hiển thị thông báo nhẹ nếu chưa có `b2b_intro_html`; giữ nguyên sản phẩm đang xem trong sub-tab (có thể gắn nhãn `Đang xem`); không lộ trường nhạy cảm của `res.partner`.
- **Tests (`test_b2b_website.py`):**
  1. `/shop/<sell_product>` render đúng Banner + 2 Tab + sub-tab sản phẩm và không lộ `email`/`phone` partner.
  2. `/partner/<id>` trả `HTTP 200` với đầy đủ hồ sơ năng lực & sub-tab sản phẩm.
  3. `/shop/<sell_product>` khi chưa gắn `company_partner_id` vẫn render an toàn không lỗi.
