from odoo import fields, http
from odoo.http import request

from .sell_controller import format_product_price_range


class B2BCompanyController(http.Controller):
    """Public pages for B2B Company Directory & 5-Tab Profiles (/doanh-nghiep)."""

    PAGE_SIZE = 12

    @http.route(
        ["/doanh-nghiep", "/doanh-nghiep/page/<int:page>"],
        type="http",
        auth="public",
        website=True,
        sitemap=True,
    )
    def company_list(self, page=1, search="", verified="", **kwargs):
        Partner = request.env["res.partner"].sudo()
        domain = [
            ("is_b2b_company", "=", True),
            ("b2b_is_published", "=", True),
            ("active", "=", True),
        ]
        search_clean = (search or "").strip()
        if search_clean:
            domain += [
                "|",
                "|",
                ("name", "ilike", search_clean),
                ("b2b_industry", "ilike", search_clean),
                ("city", "ilike", search_clean),
            ]
        if verified == "1":
            domain.append(("b2b_verified", "=", True))

        total = Partner.search_count(domain)
        pager = request.website.pager(
            url="/doanh-nghiep",
            url_args={
                k: v
                for k, v in {
                    "search": search_clean,
                    "verified": verified,
                }.items()
                if v
            },
            total=total,
            page=page,
            step=self.PAGE_SIZE,
        )
        companies = Partner.search(
            domain,
            order="b2b_verified desc, id desc",
            limit=self.PAGE_SIZE,
            offset=pager["offset"],
        )

        values = {
            "companies": companies,
            "total_count": total,
            "search": search_clean,
            "verified": verified,
            "pager": pager,
        }
        return request.render("b2b_website.b2b_company_list_page", values)

    @http.route(
        ['/doanh-nghiep/<model("res.partner"):company>'],
        type="http",
        auth="public",
        website=True,
        sitemap=True,
    )
    def company_detail(self, company, **kwargs):
        company_sudo = company.sudo()
        can_preview = request.env.user.has_group("website.group_website_designer")
        if not company_sudo.exists() or not company_sudo.is_b2b_company:
            raise request.not_found()
        if not company_sudo.b2b_is_published and not can_preview:
            raise request.not_found()

        products = company_sudo.b2b_product_ids.filtered(
            lambda p: p.sale_ok and p.is_published
        ).sorted(key=lambda p: (p.b2b_website_sequence, -p.id))

        contents = company_sudo.b2b_content_ids.filtered(lambda c: c.active)
        catalogs = contents.filtered(lambda c: c.content_type == "catalog")
        videos = contents.filtered(lambda c: c.content_type == "video")
        news_items = contents.filtered(lambda c: c.content_type == "news")

        today = fields.Date.context_today(request.env.user)
        promos = company_sudo.b2b_promo_ids.filtered(
            lambda b: b.active
            and (not b.date_start or b.date_start <= today)
            and (not b.date_end or b.date_end >= today)
        )

        values = {
            "company": company_sudo,
            "products": products,
            "catalogs": catalogs,
            "videos": videos,
            "news_items": news_items,
            "promos": promos,
            "format_price_range": lambda p: format_product_price_range(
                p, request.website
            ),
        }
        return request.render("b2b_website.b2b_company_detail_page", values)
