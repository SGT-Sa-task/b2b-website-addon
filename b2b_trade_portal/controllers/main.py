from werkzeug.exceptions import Forbidden

from odoo.http import request, route
from odoo.tools.translate import _

from odoo.addons.website_sale.controllers.cart import Cart
from odoo.addons.website_sale.controllers.main import WebsiteSale

VALID_TRADE_TYPES = ("sell", "buy", "transport")
MAX_SESSION_VIEWED_IDS = 100


class B2BWebsiteSale(WebsiteSale):
    """Extend WebsiteSale for B2B trade_type filtering, counters, and view tracking."""

    def _get_valid_trade_type(self, value):
        if value in VALID_TRADE_TYPES:
            return value
        return None

    def _get_b2b_trade_counts(self):
        """Return published product counts per trade_type using a single grouped query."""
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
        return query_kwargs

    def _get_additional_shop_values(self, values, **kwargs):
        extra = super()._get_additional_shop_values(values, **kwargs)
        extra.update(
            {
                "b2b_trade_counts": self._get_b2b_trade_counts(),
                "current_trade_type": self._get_valid_trade_type(
                    kwargs.get("trade_type") or request.params.get("trade_type")
                ),
            }
        )
        return extra

    def _increment_b2b_view_count(self, product):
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

    def _prepare_product_values(self, product, category, **kwargs):
        self._increment_b2b_view_count(product)
        values = super()._prepare_product_values(product, category, **kwargs)
        values.update(
            {
                "b2b_trade_counts": self._get_b2b_trade_counts(),
                "current_trade_type": product.trade_type or None,
            }
        )
        return values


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
