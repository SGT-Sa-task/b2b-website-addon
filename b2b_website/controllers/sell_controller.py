from odoo import fields, http
from odoo.http import request


def format_b2b_price(amount, currency=None):
    """Format monetary values cleanly for Vietnamese B2B display."""
    symbol = currency.symbol if currency and currency.symbol else "₫"
    if not amount:
        return ""
    if float(amount).is_integer():
        formatted = f"{int(amount):,}".replace(",", ".")
    else:
        formatted = f"{amount:,.2f}".replace(",", ".")
    return f"{formatted}{symbol}"


def format_product_price_range(product, website=None):
    """Return human-readable price or price range string for a sell listing."""
    currency = product.currency_id or (website.currency_id if website else None)
    unit = (product.b2b_unit_label or "").strip()
    if unit and not unit.startswith("/"):
        unit = f" / {unit}"
    if product.b2b_price_min and product.b2b_price_max:
        pmin = format_b2b_price(product.b2b_price_min, currency)
        pmax = format_b2b_price(product.b2b_price_max, currency)
        return f"{pmin} - {pmax}{unit}"
    if product.b2b_price_min:
        return f"{format_b2b_price(product.b2b_price_min, currency)}{unit}"
    if product.list_price and product.list_price > 1.0:
        return f"{format_b2b_price(product.list_price, currency)}{unit}"
    return "Liên hệ báo giá"


def get_b2b_consultants(limit=3):
    """Return active SGT consultant users for sidebar support boxes."""
    return (
        request.env["res.users"]
        .sudo()
        .search(
            [("active", "=", True), ("is_b2b_consultant", "=", True)],
            order="id asc",
            limit=limit,
        )
    )


class B2BSellController(http.Controller):
    """Public pages for B2B Sell Products (/san-pham-can-ban)."""

    PAGE_SIZE = 12

    @http.route(
        ["/san-pham-can-ban", "/san-pham-can-ban/page/<int:page>"],
        type="http",
        auth="public",
        website=True,
        sitemap=True,
    )
    def sell_product_list(
        self,
        page=1,
        search="",
        category=None,
        scope="",
        group="",
        sort="newest",
        **kwargs,
    ):
        Category = request.env["b2b.category"].sudo()
        Product = request.env["product.template"].sudo()

        domain = [
            ("sale_ok", "=", True),
            ("is_published", "=", True),
            "|",
            ("website_id", "=", False),
            ("website_id", "=", request.website.id),
        ]
        search_clean = (search or "").strip()
        if search_clean:
            domain += [
                "|",
                "|",
                ("name", "ilike", search_clean),
                ("default_code", "ilike", search_clean),
                ("b2b_spec_summary", "ilike", search_clean),
            ]

        selected_category = None
        if category:
            try:
                cat_id = int(category)
                selected_category = Category.browse(cat_id).exists()
                if selected_category:
                    domain += [
                        "|",
                        ("b2b_primary_category_id", "child_of", selected_category.id),
                        ("b2b_category_ids", "child_of", selected_category.id),
                    ]
            except (TypeError, ValueError):
                selected_category = None

        if scope in ("nationwide", "regional", "export"):
            domain.append(("b2b_trade_scope", "=", scope))

        if group in ("trending", "best_offer", "new_arrival"):
            domain.append(("b2b_highlight_group", "=", group))

        order_map = {
            "newest": "b2b_website_sequence asc, id desc",
            "price_asc": "b2b_price_min asc, list_price asc, id desc",
            "price_desc": "b2b_price_max desc, list_price desc, id desc",
        }
        order = order_map.get(sort, order_map["newest"])

        total = Product.search_count(domain)
        pager = request.website.pager(
            url="/san-pham-can-ban",
            url_args={
                k: v
                for k, v in {
                    "search": search_clean,
                    "category": selected_category.id if selected_category else "",
                    "scope": scope,
                    "group": group,
                    "sort": sort if sort != "newest" else "",
                }.items()
                if v
            },
            total=total,
            page=page,
            step=self.PAGE_SIZE,
        )
        products = Product.search(
            domain,
            order=order,
            limit=self.PAGE_SIZE,
            offset=pager["offset"],
        )
        categories = Category.search(
            [
                ("active", "=", True),
                "|",
                ("website_id", "=", False),
                ("website_id", "=", request.website.id),
            ],
            order="sequence, name, id",
        )

        values = {
            "products": products,
            "total_count": total,
            "categories": categories,
            "selected_category": selected_category,
            "search": search_clean,
            "scope": scope,
            "group": group,
            "sort": sort,
            "pager": pager,
            "format_price_range": lambda p: format_product_price_range(
                p, request.website
            ),
        }
        return request.render("b2b_website.b2b_sell_list_page", values)

    @http.route(
        ['/san-pham-can-ban/<model("product.template"):product>'],
        type="http",
        auth="public",
        website=True,
        sitemap=True,
    )
    def sell_product_detail(self, product, **kwargs):
        product_sudo = product.sudo()
        can_preview = request.env.user.has_group("website.group_website_designer")
        if not product_sudo.exists() or (
            not product_sudo.is_published and not can_preview
        ):
            raise request.not_found()

        quote_units = [
            u.strip()
            for u in (product_sudo.b2b_quote_unit_options or "").split(",")
            if u.strip()
        ]
        if not quote_units:
            default_unit = (product_sudo.b2b_unit_label or "").lstrip("/").strip()
            quote_units = [default_unit or "Đơn vị", "Thùng / Kiện", "Tấn"]

        company = product_sudo.b2b_company_id
        related_products = request.env["product.template"].sudo().search(
            [
                ("id", "!=", product_sudo.id),
                ("sale_ok", "=", True),
                ("is_published", "=", True),
                "|",
                ("b2b_primary_category_id", "=", product_sudo.b2b_primary_category_id.id),  # noqa: E501
                ("b2b_company_id", "=", company.id if company else -1),
            ],
            order="b2b_website_sequence asc, id desc",
            limit=4,
        )

        values = {
            "product": product_sudo,
            "company": company,
            "specs": product_sudo.b2b_spec_ids.sorted("sequence"),
            "gallery_images": product_sudo.b2b_image_ids.sorted("sequence"),
            "quote_units": quote_units,
            "consultants": get_b2b_consultants(limit=3),
            "related_products": related_products,
            "is_valid": product_sudo._is_b2b_listing_valid(),
            "today": fields.Date.context_today(request.env.user),
            "format_price_range": lambda p: format_product_price_range(
                p, request.website
            ),
        }
        return request.render("b2b_website.b2b_sell_detail_page", values)
