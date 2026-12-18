import re

from odoo.addons.website.controllers.main import Website
from odoo.addons.website_sale.controllers.cart import Cart
from odoo.addons.website_sale.controllers.main import WebsiteSale
from odoo.http import request, route
from odoo.tools.translate import _
from werkzeug.exceptions import Forbidden

VALID_TRADE_TYPES = ("sell", "buy", "transport")
MAX_SESSION_VIEWED_IDS = 100


def _increment_b2b_view_count(product):
    """Increment product view_count once per session for published products."""
    if not product or not product.exists():
        return
    viewed_ids = list(request.session.get("b2b_viewed_product_ids") or [])
    if product.id in viewed_ids:
        return
    product_sudo = product.sudo()
    product_sudo.write({"view_count": (product_sudo.view_count or 0) + 1})
    viewed_ids.append(product.id)
    request.session["b2b_viewed_product_ids"] = viewed_ids[-MAX_SESSION_VIEWED_IDS:]


def _build_partner_showcase_values(
    partner, current_product=None, default_tab="intro"
):  # noqa: E501
    """Build safe public values for a B2B partner showcase block."""
    if not partner or not partner.exists() or not partner.active:
        return {
            "b2b_partner": request.env["res.partner"],
            "partner_products": request.env["product.template"],
            "showcase_current_product_id": (
                current_product.id if current_product else False
            ),
        }
    domain = list(request.website.sale_product_domain()) + [
        ("company_partner_id", "=", partner.id),
    ]
    partner_products = (
        request.env["product.template"]
        .sudo()
        .search(
            domain,
            order="create_date desc, id desc",
        )
    )
    return {
        "b2b_partner": partner.sudo(),
        "partner_products": partner_products,
        "showcase_current_product_id": (
            current_product.id if current_product else False
        ),
        "default_active_tab": default_tab,
    }


class B2BWebsiteSale(WebsiteSale):
    """Extend WebsiteSale for B2B trade_type filtering, counters, and view tracking."""  # noqa

    def _get_valid_trade_type(self, value):
        if value in VALID_TRADE_TYPES:
            return value
        return None

    def _get_valid_country_id(self, value):
        try:
            country_id = int(value)
        except (TypeError, ValueError):
            return None
        return country_id if country_id > 0 else None

    def _get_valid_view_mode(self, value):
        return "grid" if value == "grid" else "list"

    def _get_b2b_countries(self):
        """Return countries present on published B2B products for sidebar filter."""  # noqa: E501
        domain = list(request.website.sale_product_domain()) + [
            ("origin_country_id", "!=", False),
        ]
        grouped = request.env["product.template"]._read_group(
            domain=domain,
            groupby=["origin_country_id"],
            aggregates=["__count"],
        )
        return [
            {"country": country, "count": count}
            for country, count in grouped
            if country
        ]

    def _get_b2b_trade_counts(self):
        """Return published product counts per trade_type using a single grouped query."""  # noqa: E501
        counts = {trade_type: 0 for trade_type in VALID_TRADE_TYPES}
        domain = list(request.website.sale_product_domain()) + [
            ("trade_type", "in", VALID_TRADE_TYPES),
        ]
        grouped = request.env["product.template"]._read_group(
            domain=domain,
            groupby=["trade_type"],
            aggregates=["__count"],
        )
        for trade_type, count in grouped:
            if trade_type in counts:
                counts[trade_type] = count
        counts["all"] = sum(counts.values())
        return counts

    def _get_search_options(
        self,
        category=None,
        attribute_value_dict=None,
        tags=None,
        min_price=0.0,
        max_price=0.0,
        conversion_rate=1,
        **post,
    ):
        options = super()._get_search_options(
            category=category,
            attribute_value_dict=attribute_value_dict,
            tags=tags,
            min_price=min_price,
            max_price=max_price,
            conversion_rate=conversion_rate,
            **post,
        )
        trade_type = self._get_valid_trade_type(post.get("trade_type"))
        if trade_type:
            options["trade_type"] = trade_type
        country_id = self._get_valid_country_id(post.get("country_id"))
        if country_id:
            options["country_id"] = country_id
        return options

    def _shop_get_query_url_kwargs(
        self, search, min_price, max_price, order=None, tags=None, **kwargs
    ):
        query_kwargs = super()._shop_get_query_url_kwargs(
            search, min_price, max_price, order=order, tags=tags, **kwargs
        )
        trade_type = self._get_valid_trade_type(
            kwargs.get("trade_type") or request.params.get("trade_type")
        )
        if trade_type:
            query_kwargs["trade_type"] = trade_type
        country_id = self._get_valid_country_id(
            kwargs.get("country_id") or request.params.get("country_id")
        )
        if country_id:
            query_kwargs["country_id"] = country_id
        view_mode = kwargs.get("view") or request.params.get("view")
        if view_mode in ("list", "grid"):
            query_kwargs["view"] = view_mode
        return query_kwargs

    def _get_additional_shop_values(self, values, **kwargs):
        extra = super()._get_additional_shop_values(values, **kwargs)
        extra.update(
            {
                "b2b_trade_counts": self._get_b2b_trade_counts(),
                "current_trade_type": self._get_valid_trade_type(
                    kwargs.get("trade_type") or request.params.get("trade_type")
                ),
                "b2b_countries": self._get_b2b_countries(),
                "current_country_id": self._get_valid_country_id(
                    kwargs.get("country_id") or request.params.get("country_id")
                ),
                "current_view_mode": self._get_valid_view_mode(
                    kwargs.get("view") or request.params.get("view")
                ),
            }
        )
        return extra

    def _prepare_product_values(self, product, category, **kwargs):
        _increment_b2b_view_count(product)
        values = super()._prepare_product_values(product, category, **kwargs)
        domain = list(request.website.sale_product_domain()) + [
            ("id", "!=", product.id),
        ]
        if product.trade_type:
            domain.append(("trade_type", "=", product.trade_type))
        related_products = request.env["product.template"].search(
            domain, order="create_date desc, id desc", limit=4
        )
        values.update(
            {
                "b2b_trade_counts": self._get_b2b_trade_counts(),
                "current_trade_type": product.trade_type or None,
                "related_b2b_products": related_products,
            }
        )
        return values

    @route(
        route="/b2b/inquiry",
        type="http",
        auth="public",
        methods=["POST"],
        website=True,
    )
    def submit_b2b_inquiry(self, **post):
        name = (post.get("name") or "").strip()
        contact_info = (post.get("contact_info") or "").strip()
        inquiry_type = post.get("inquiry_type")
        if inquiry_type not in ("sell", "buy", "transport", "consult"):
            inquiry_type = "consult"
        product_id = self._get_valid_country_id(post.get("product_id"))
        message = (post.get("message") or "").strip()

        redirect_url = (post.get("redirect_url") or "/").strip()
        if not redirect_url.startswith("/") or redirect_url.startswith("//"):
            redirect_url = "/"

        if name and contact_info:
            vals = {
                "name": name,
                "contact_info": contact_info,
                "inquiry_type": inquiry_type,
                "message": message,
            }
            if product_id:
                product = request.env["product.template"].sudo().browse(product_id)
                if product.exists():
                    vals["product_id"] = product.id
            request.env["b2b.inquiry"].sudo().create(vals)
            sep = "&" if "?" in redirect_url else "?"
            return request.redirect(f"{redirect_url}{sep}inquiry_sent=1")

        sep = "&" if "?" in redirect_url else "?"
        return request.redirect(f"{redirect_url}{sep}inquiry_error=1")


class B2BWebsite(Website):
    """Serve the B2B Hybrid Gateway homepage at '/'."""

    @route("/", type="http", auth="public", website=True, sitemap=True)
    def index(self, **kw):
        home_data = (
            request.env["product.template"]
            .sudo()
            ._get_b2b_homepage_data(request.website)
        )
        return request.render(
            "b2b_trade_portal.b2b_homepage_page",
            {
                "home_data": home_data,
                "b2b_trade_counts": home_data["counts"],
                "active_page": "home",
            },
        )

    @route(
        "/partner/<string:partner_slug>",
        type="http",
        auth="public",
        website=True,
        sitemap=False,
    )
    def partner_detail(self, partner_slug, **kw):
        match = re.search(r"(?:^|-)(\d+)$", (partner_slug or "").strip())
        if not match:
            return request.not_found()
        partner_sudo = request.env["res.partner"].sudo().browse(int(match.group(1)))
        if (
            not partner_sudo.exists()
            or not partner_sudo.active
            or not partner_sudo.is_b2b_company
        ):
            return request.not_found()
        home_data = (
            request.env["product.template"]
            .sudo()
            ._get_b2b_homepage_data(request.website)
        )
        values = {
            "b2b_trade_counts": home_data["counts"],
            "active_page": "shop",
        }
        values.update(_build_partner_showcase_values(partner_sudo, default_tab="intro"))
        return request.render("b2b_trade_portal.b2b_partner_detail_page", values)

    @route(
        "/sell/<string:product_slug>",
        type="http",
        auth="public",
        website=True,
        sitemap=False,
    )
    def sell_detail(self, product_slug, **kw):
        match = re.search(r"(?:^|-)(\d+)$", (product_slug or "").strip())
        if not match:
            return request.not_found()
        product_sudo = (
            request.env["product.template"].sudo().browse(int(match.group(1)))
        )
        if (
            not product_sudo.exists()
            or not product_sudo.website_published
            or product_sudo.trade_type != "sell"
        ):
            return request.not_found()
        partner_sudo = product_sudo.company_partner_id
        if not partner_sudo or not partner_sudo.active:
            return request.redirect(f"/shop/{product_sudo.id}")
        _increment_b2b_view_count(product_sudo)
        home_data = (
            request.env["product.template"]
            .sudo()
            ._get_b2b_homepage_data(request.website)
        )
        values = {
            "product": product_sudo,
            "b2b_trade_counts": home_data["counts"],
            "active_page": "shop",
            "current_trade_type": "sell",
            "is_sell_page": True,
        }
        values.update(
            _build_partner_showcase_values(
                partner_sudo,
                current_product=product_sudo,
                default_tab="products",
            )
        )
        return request.render("b2b_trade_portal.b2b_sell_detail_page", values)


class B2BCart(Cart):
    """Disable shopping cart and checkout endpoints for B2B showcase mode."""

    @route(route="/shop/cart", type="http", auth="public", website=True, sitemap=False)
    def cart(self, id=None, access_token=None, revive_method="", **post):
        return request.redirect("/shop")

    @route(
        route="/shop/cart/add",
        type="jsonrpc",
        auth="public",
        methods=["POST"],
        website=True,
        sitemap=False,
    )
    def add_to_cart(self, *args, **kwargs):
        raise Forbidden(_("Chức năng giỏ hàng đã được tắt trên sàn B2B."))

    @route(
        route="/shop/cart/quick_add",
        type="jsonrpc",
        auth="user",
        methods=["POST"],
        website=True,
    )
    def quick_add(self, *args, **kwargs):
        raise Forbidden(_("Chức năng giỏ hàng đã được tắt trên sàn B2B."))

    @route(
        route="/shop/cart/update",
        type="jsonrpc",
        auth="public",
        methods=["POST"],
        website=True,
        sitemap=False,
    )
    def update_cart(self, *args, **kwargs):
        raise Forbidden(_("Chức năng giỏ hàng đã được tắt trên sàn B2B."))
