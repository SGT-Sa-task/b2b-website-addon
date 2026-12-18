from urllib.parse import quote_plus

from odoo import fields, http
from odoo.http import request

from .sell_controller import format_product_price_range


class B2BHomepageController(http.Controller):
    """Public JSON endpoints powering modular B2B Homepage snippets."""

    def _get_category_domain(self):
        return [
            ("b2b_show_on_home", "=", True),
            ("active", "=", True),
            "|",
            ("website_id", "=", False),
            ("website_id", "=", request.website.id),
        ]

    def _get_sell_product_domain(self):
        return [
            ("sale_ok", "=", True),
            ("is_published", "=", True),
            "|",
            ("website_id", "=", False),
            ("website_id", "=", request.website.id),
        ]

    def _serialize_category(self, category):
        has_icon_image = bool(category.b2b_icon_image)
        return {
            "id": category.id,
            "name": category.name,
            "url": category.website_url or f"/san-pham-can-ban?category={category.id}",
            "icon_class": category.b2b_icon_class or "fa-cube",
            "icon_image_url": (
                f"/web/image/b2b.category/{category.id}/b2b_icon_image"
                if has_icon_image
                else ""
            ),
        }

    def _serialize_product(self, product):
        specs = [
            item.strip()
            for item in (product.b2b_spec_summary or "").split(",")
            if item.strip()
        ]
        currency = product.currency_id or request.website.currency_id
        return {
            "id": product.id,
            "name": product.name,
            "default_code": product.default_code or "",
            "url": product.website_url or f"/san-pham-can-ban/{product.id}",
            "image_url": (
                f"/web/image/product.template/{product.id}/image_512"
                if product.image_128
                else "/b2b_website/static/src/img/imagery/about-port-ship.webp"
            ),
            "brand_logo_url": (
                f"/web/image/product.template/{product.id}/b2b_brand_logo"
                if product.b2b_brand_logo
                else (
                    f"/web/image/res.partner/{product.b2b_company_id.id}/image_128"
                    if product.b2b_company_id and product.b2b_company_id.image_128
                    else ""
                )
            ),
            "supplier_name": product._get_b2b_supplier_display_name(),
            "moq": product.b2b_moq or "",
            "unit_label": product.b2b_unit_label or "",
            "specs": specs[:4],
            "spec_summary": product.b2b_spec_summary or "",
            "highlight_group": product.b2b_highlight_group or "",
            "discount_percent": product.b2b_discount_percent or 0,
            "has_video": bool(product.b2b_has_video),
            "is_featured_hero": bool(product.b2b_is_featured_hero),
            "hero_tagline": product.b2b_hero_tagline or "",
            "price": product.list_price,
            "price_min": product.b2b_price_min or 0.0,
            "price_max": product.b2b_price_max or 0.0,
            "price_display": format_product_price_range(product, request.website),
            "currency_symbol": currency.symbol or "₫",
        }

    @http.route(
        "/b2b/api/homepage/hero",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def get_hero_data(self, limit_categories=9, limit_keywords=6):
        """Return sidebar categories and search suggestion keywords."""
        categories = request.env["b2b.category"].sudo().search(
            self._get_category_domain(),
            order="sequence, id",
            limit=int(limit_categories),
        )
        keywords = request.env["b2b.search.keyword"].sudo().search(
            [("active", "=", True)],
            order="sequence, id",
            limit=int(limit_keywords),
        )
        return {
            "categories": [self._serialize_category(c) for c in categories],
            "keywords": [
                {
                    "id": kw.id,
                    "name": kw.name,
                    "url": (
                        kw.target_url
                        or f"/san-pham-can-ban?search={quote_plus(kw.name)}"
                    ),
                }
                for kw in keywords
            ],
        }

    @http.route(
        "/b2b/api/homepage/categories",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def get_categories_data(self, limit=15):
        """Return categories for the Homepage 8x2 category grid."""
        categories = request.env["b2b.category"].sudo().search(
            self._get_category_domain(),
            order="sequence, id",
            limit=int(limit),
        )
        return {
            "categories": [self._serialize_category(c) for c in categories],
        }

    @http.route(
        "/b2b/api/homepage/products",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def get_products_data(self, limit=12):
        """Return featured hero products and published B2B showcase products."""
        Product = request.env["product.template"].sudo()
        domain = self._get_sell_product_domain()
        total_count = Product.search_count(domain)
        featured = Product.search(
            domain + [("b2b_is_featured_hero", "=", True)],
            order="b2b_website_sequence asc, id desc",
            limit=3,
        )
        if len(featured) < 3:
            extra = Product.search(
                domain + [("id", "not in", featured.ids)],
                order="b2b_website_sequence asc, id desc",
                limit=3 - len(featured),
            )
            featured |= extra
        products = Product.search(
            domain,
            order="b2b_website_sequence asc, id desc",
            limit=int(limit),
        )
        return {
            "total_count": total_count,
            "featured_products": [self._serialize_product(p) for p in featured],
            "products": [self._serialize_product(p) for p in products],
        }

    @http.route(
        "/b2b/api/homepage/highlights",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def get_highlights_data(self, per_group=9):
        """Return published products grouped by B2B highlight group."""
        base_domain = self._get_sell_product_domain()
        Product = request.env["product.template"].sudo()
        groups = {}
        for key in ("trending", "best_offer", "new_arrival"):
            records = Product.search(
                base_domain + [("b2b_highlight_group", "=", key)],
                order="b2b_website_sequence asc, id desc",
                limit=int(per_group),
            )
            groups[key] = [self._serialize_product(p) for p in records]
        return {"groups": groups}

    @http.route(
        "/b2b/api/homepage/promotions",
        type="jsonrpc",
        auth="public",
        website=True,
    )
    def get_promotions_data(self, limit=10):
        """Return active and date-valid promotion banners."""
        today = fields.Date.context_today(request.env.user)
        domain = [
            ("active", "=", True),
            ("show_on_homepage", "=", True),
            "|",
            ("date_start", "=", False),
            ("date_start", "<=", today),
            "|",
            ("date_end", "=", False),
            ("date_end", ">=", today),
        ]
        banners = request.env["b2b.promo.banner"].sudo().search(
            domain,
            order="sequence, id desc",
            limit=int(limit),
        )
        return {
            "banners": [
                {
                    "id": b.id,
                    "name": b.name,
                    "subtitle": b.subtitle or "",
                    "badge_label": b.badge_label or "",
                    "url": b.target_url or "/san-pham-can-ban",
                    "image_url": f"/web/image/b2b.promo.banner/{b.id}/image",
                }
                for b in banners
            ],
        }
