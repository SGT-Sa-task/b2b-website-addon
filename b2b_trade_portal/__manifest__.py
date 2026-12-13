{  # noqa
    "name": "B2B Trade Portal",
    "version": "19.0.1.0.0",
    "category": "Website/eCommerce",
    "summary": "Sàn giao dịch B2B - Giai đoạn 1: Dữ liệu, Quản trị Backend & Seed Data",  # noqa
    "description": """
Giai đoạn 1 của cổng thương mại B2B Saigon Trade:
- Mở rộng hồ sơ doanh nghiệp B2B trên res.partner
- Mở rộng tin đăng Cần bán / Cần mua trên product.template
- Giao diện quản trị Backend chuẩn Odoo 19 (<list>)
- Phân quyền và dữ liệu mẫu từ brand-kit
    """,
    "author": "Saigon Trade",
    "website": "https://saigontrade.vn/",
    "license": "LGPL-3",
    "depends": [
        "website",
        "website_sale",
        "stock",
    ],
    "data": [
        "security/b2b_security.xml",
        "security/ir.model.access.csv",
        "views/res_partner_views.xml",
        "views/product_template_views.xml",
        "views/b2b_inquiry_views.xml",
        "views/b2b_menus.xml",
        "views/website_templates.xml",
        "data/b2b_category_tag_data.xml",
        "data/b2b_partner_data.xml",
        "data/b2b_product_data.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "b2b_trade_portal/static/src/scss/b2b_portal.scss",
        ],
    },
    "installable": True,
    "application": True,
}
