from odoo import fields, http
from odoo.http import request

from .sell_controller import get_b2b_consultants


class B2BBuyController(http.Controller):
    """Public pages for B2B Buy Requests / RFQ (/san-pham-can-mua)."""

    PAGE_SIZE = 12

    @http.route(
        ["/san-pham-can-mua", "/san-pham-can-mua/page/<int:page>"],
        type="http",
        auth="public",
        website=True,
        sitemap=True,
    )
    def buy_request_list(
        self, page=1, search="", category=None, state_filter="open", **kwargs
    ):
        Category = request.env["b2b.category"].sudo()
        BuyRequest = request.env["b2b.buy.request"].sudo()

        domain = [
            ("is_published", "=", True),
            ("state", "!=", "draft"),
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
                ("code", "ilike", search_clean),
                ("delivery_location", "ilike", search_clean),
            ]

        selected_category = None
        if category:
            try:
                cat_id = int(category)
                selected_category = Category.browse(cat_id).exists()
                if selected_category:
                    domain.append(("category_id", "child_of", selected_category.id))
            except (TypeError, ValueError):
                selected_category = None

        if state_filter == "open":
            today = fields.Date.context_today(request.env.user)
            domain += [
                ("state", "=", "open"),
                "|",
                ("date_expiry", "=", False),
                ("date_expiry", ">=", today),
            ]

        total = BuyRequest.search_count(domain)
        pager = request.website.pager(
            url="/san-pham-can-mua",
            url_args={
                k: v
                for k, v in {
                    "search": search_clean,
                    "category": selected_category.id if selected_category else "",
                    "state_filter": state_filter if state_filter != "open" else "",
                }.items()
                if v
            },
            total=total,
            page=page,
            step=self.PAGE_SIZE,
        )
        buy_requests = BuyRequest.search(
            domain,
            order="date_published desc, id desc",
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
            "buy_requests": buy_requests,
            "total_count": total,
            "categories": categories,
            "selected_category": selected_category,
            "search": search_clean,
            "state_filter": state_filter,
            "pager": pager,
            "today": fields.Date.context_today(request.env.user),
        }
        return request.render("b2b_website.b2b_buy_list_page", values)

    @http.route(
        ['/san-pham-can-mua/<model("b2b.buy.request"):buy_request>'],
        type="http",
        auth="public",
        website=True,
        sitemap=True,
    )
    def buy_request_detail(self, buy_request, **kwargs):
        req_sudo = buy_request.sudo()
        can_preview = request.env.user.has_group("website.group_website_designer")
        if not req_sudo.exists() or (
            (not req_sudo.is_published or req_sudo.state == "draft")
            and not can_preview
        ):
            raise request.not_found()

        values = {
            "buy_request": req_sudo,
            "buyer": req_sudo.buyer_partner_id,
            "gallery_images": req_sudo.image_ids.sorted("sequence"),
            "is_accepting": req_sudo._is_accepting_offers(),
            "consultants": get_b2b_consultants(limit=3),
            "support_caption": "Kết nối trực tiếp bộ phận thu mua doanh nghiệp",
        }
        return request.render("b2b_website.b2b_buy_detail_page", values)
