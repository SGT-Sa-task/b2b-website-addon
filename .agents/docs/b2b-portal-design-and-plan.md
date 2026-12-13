# Thiết Kế & Kế Hoạch Cập Nhật: Sàn Giao Dịch B2B (`b2b_trade_portal`) trên Odoo 19

> Tài liệu này được chốt sau phiên rà soát thiết kế (`/brainstorming`) dựa trên kế hoạch gốc [plant-step-by-step.md](./plant-step-by-step.md) và mã nguồn hiện có của module `b2b_trade_portal`.

---

## 1. Tóm Tắt Yêu Cầu (Understanding Summary)

- **Sản phẩm xây dựng:** Cổng trưng bày tin giao dịch B2B trên **Odoo 19**, phát triển tiếp trên nền module `b2b_trade_portal` (đã hoàn thiện phần Backend).
- **Mục tiêu:** Hiển thị các tin **Cần bán / Cần mua / Vận tải** do nhân viên nội bộ nhập từ Backend ra giao diện Website dạng lưới 5 cột, kèm bộ lọc ngành hàng, bộ lọc nhanh theo thẻ và bộ đếm số lượng.
- **Đối tượng sử dụng:**
  - *Nội bộ:* Nhân viên nhập liệu và xuất bản tin đăng trên Backend.
  - *Bên ngoài:* Khách vãng lai / đối tác B2B vào xem tin, tìm kiếm, lọc và xem chi tiết sản phẩm.
- **Ràng buộc chính:**
  - Đóng gói hoàn toàn trong Custom Addon `b2b_trade_portal`, không sửa trực tiếp lõi Odoo 19.
  - Bổ sung giá trị **Vận tải** (`transport`) vào `trade_type` trên `product.template`; giữ nguyên 5 danh mục ngành hàng (`product.public.category`) và 3 thẻ lọc nhanh (`product.tag`).
  - Ẩn hoàn toàn giỏ hàng, thanh toán online và giá tiền; hiển thị nhãn chữ tĩnh **Liên hệ** thay cho giá trên thẻ sản phẩm.
- **Ngoài phạm vi (Explicit Non-Goals):**
  - Không làm luồng khách ngoài tự đăng ký / tự đăng tin.
  - **Chưa làm chức năng "Liên hệ"** (không cần nút Liên hệ, không popup SĐT/Zalo/Email, không form tạo CRM Lead, chưa cần thêm dependency `crm`).

---

## 2. Giả Định & Yêu Cầu Phi Chức Năng (Assumptions & NFRs)

1. **Hiệu năng:** Trang `/shop` tải dưới 2 giây; bộ đếm số lượng theo `trade_type` trên Header dùng `read_group` (1 truy vấn duy nhất); ảnh thẻ dùng `image_512` thay cho `image_1920`.
2. **Quy mô:** Phù hợp mức vừa (vài trăm đến vài nghìn sản phẩm, vài chục đến vài trăm lượt truy cập đồng thời); phân trang chuẩn `/shop`.
3. **Bảo mật & Quyền truy cập:** Khách vãng lai (`public`) chỉ xem được sản phẩm có `website_published = True`. Bộ đếm `view_count` tăng qua controller dùng `sudo()` kết hợp `request.session` để tránh lỗi phân quyền và hạn chế F5 đếm trùng.
4. **Độ tin cậy:** Tận dụng cơ chế chuẩn của `website_sale` (URL, SEO, phân trang, multi-website).
5. **Bảo trì:** Tách biệt rõ Backend (đã có) và Frontend (`controllers/`, `views/website_templates.xml`, `static/src/scss/`) trong `b2b_trade_portal`, có `HttpCase` test tự động.

---

## 3. Nhật Ký Quyết Định (Decision Log)

| # | Quyết định | Các phương án đã xem xét | Lý do chọn |
|---|---|---|---|
| **D1** | Tổ chức menu chính theo `trade_type`, giữ 5 ngành hàng ở `product.public.category` | (A) Kế thừa `trade_type` + giữ 5 ngành hàng; (B) Bỏ 5 ngành hàng, dùng `product.public.category` cho Cần mua/Cần bán/Vận tải | Tận dụng toàn bộ model & seed data Backend đã xây ở Giai đoạn 1, tách bạch rõ "Loại giao dịch" và "Ngành hàng". |
| **D2** | Thêm giá trị `("transport", "Vận tải")` vào `trade_type` | (A) Thêm vào `trade_type`; (B) Trỏ menu Vận tải vào danh mục Logistics & XNK; (C) Bỏ mục Vận tải | Tách bạch rõ tin dịch vụ Vận tải với ngành hàng Logistics & XNK, đồng nhất bộ đếm 3 tab trên menu. |
| **D3** | Bỏ chức năng "Liên hệ" (không nút bấm, không popup, không CRM Lead) | (A) Popup SĐT/Zalo + CRM Lead; (B) Chỉ popup SĐT/Zalo; (C) Chỉ hiển thị chữ tĩnh "Liên hệ" thay giá | Tinh gọn phạm vi tối đa theo nhu cầu hiện tại (YAGNI), tránh thêm dependency `crm` khi chưa cần. |
| **D4** | Kế thừa trực tiếp `website_sale` (Controller + QWeb Templates) | (1) Kế thừa `website_sale`; (2) Tự xây route `/b2b` riêng; (3) Cấu hình Website Builder + QWeb tối thiểu | Tận dụng sẵn phân trang, tìm kiếm, SEO, lọc tag/category của Odoo 19 và đóng gói 100% trong code addon. |

---

## 4. Thiết Kế Chi Tiết & Lộ Trình Triển Khai Còn Lại

> **Trạng thái hiện tại:** Backend (Giai đoạn 1 & 2 cơ bản) **đã hoàn thành** trong `b2b_trade_portal` (`res.partner`, `product.template`, security, views, seed data, unit tests). Chỉ cần bổ sung delta nhỏ và triển khai Frontend.

### Bước 1: Bổ sung Backend Delta (`trade_type = transport` & dữ liệu mẫu)
- **`models/product_template.py`:** Thêm `("transport", "Vận tải")` vào `trade_type`.
- **`data/b2b_product_data.xml`:** Bổ sung 3–5 sản phẩm mẫu loại `transport` để đủ dữ liệu test 3 tab.
- **Kiểm tra:** Chạy lại unit test hiện có đảm bảo pass 100%.

### Bước 2: Controller & Bộ đếm (`controllers/main.py`)
- Kế thừa `WebsiteSale`:
  - Hỗ trợ query param `trade_type` (`sell`, `buy`, `transport`) trong `_get_search_domain` / `/shop`.
  - Tính bộ đếm số lượng tin đã xuất bản (`website_published = True`) theo từng `trade_type` bằng `read_group` và truyền vào context template.
  - Trên route chi tiết sản phẩm, tăng `view_count` an toàn bằng `sudo()` và kiểm tra `request.session` để không đếm trùng khi reload trong cùng phiên.
  - Chặn thêm vào giỏ hàng qua endpoint `/shop/cart/update` nếu bị gọi trực tiếp.

### Bước 3: Giao diện Website Frontend (`views/website_templates.xml` & `static/src/scss/b2b_portal.scss`)
- **Header 2 tầng:**
  - Tầng trên: Logo `brand-kit` bên trái, thanh tìm kiếm lớn ở giữa (giữ `trade_type` hiện tại), ẩn giỏ hàng.
  - Thanh Menu chính (nền xanh đậm): 3 tab **Cần bán**, **Cần mua**, **Vận tải** kèm bộ đếm số lượng; kèm menu/bộ lọc 5 ngành hàng (`product.public.category`).
- **Thanh lọc phụ:** Bên trái gồm nút **Đơn hàng lớn**, **Đơn hàng nhỏ**; bên phải là **Đơn hàng gấp** (lọc theo `product.tag`).
- **Lưới 5 cột & Thẻ sản phẩm:**
  - Responsive: 5 cột Desktop, 3 cột Tablet, 2 cột Mobile.
  - Thẻ gồm: Đầu thẻ (`company_partner_id`, quốc kỳ + `origin_country_id`, `badge_label` dùng `t-if`), Giữa thẻ (ảnh vuông `1:1` `image_512`), Thân & Chân thẻ (tên giới hạn 2 dòng, thời gian đăng tương đối, `view_count`, nhãn chữ tĩnh **Liên hệ** thay giá tiền, tình trạng kho).
- **Trang chi tiết sản phẩm:** 2 cột thông tin B2B + ảnh; ẩn hoàn toàn giá tiền, nút giỏ hàng/mua ngay và không hiển thị nút Liên hệ.

### Bước 4: Kiểm thử HTTP (`tests/test_b2b_website.py`)
- Dùng `HttpCase` kiểm tra:
  - `/shop?trade_type=sell|buy|transport` trả về `200 OK` và lọc đúng sản phẩm.
  - Bộ đếm số lượng chỉ tính tin đã `website_published = True`.
  - Mở trang chi tiết tăng `view_count` đúng +1 (không tăng trùng trong cùng session).
  - HTML trả về có chữ **Liên hệ** và không chứa nút `Add to Cart` / giá tiền.
