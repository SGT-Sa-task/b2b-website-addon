from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.orm.types import DomainType
from odoo.tools.translate import _, html_translate


class ProductTemplate(models.Model):
    _inherit = "product.template"

    VALID_TRADE_TYPES = ("sell", "buy", "transport")

    trade_type = fields.Selection(
        selection=[
            ("sell", "Cần bán"),
            ("buy", "Cần mua"),
            ("transport", "Vận tải"),
        ],
        string="Loại tin B2B",
        index=True,
        tracking=True,
    )
    company_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Công ty đăng tin",
        domain="[('is_b2b_company', '=', True)]",
        ondelete="set null",
        index=True,
        tracking=True,
    )
    post_source = fields.Selection(
        selection=[
            ("system", "Tin hệ thống"),
            ("member", "Tin thành viên"),
        ],
        string="Nguồn tin",
        default="system",
        index=True,
    )
    view_count = fields.Integer(
        string="Lượt xem",
        default=0,
    )
    badge_label = fields.Char(
        string="Nhãn nổi bật",
        size=32,
        translate=True,
    )
    supply_capacity = fields.Char(
        string="Năng lực cung ứng / Sản lượng yêu cầu",
        translate=True,
    )
    origin_country_id = fields.Many2one(
        comodel_name="res.country",
        string="Xuất xứ / Quốc gia",
        ondelete="restrict",
        index=True,
    )
    custom_detail_html = fields.Html(
        string="Chi tiết bài đăng (Website)",
        translate=html_translate,
        sanitize_overridable=True,
        sanitize_attributes=False,
        sanitize_form=False,
    )
    b2b_qty_available = fields.Float(
        string="Tồn kho thực tế",
        compute="_compute_b2b_stock_quantities",
        compute_sudo=True,
        digits="Product Unit",
    )
    b2b_free_qty = fields.Float(
        string="Tồn kho khả dụng",
        compute="_compute_b2b_stock_quantities",
        compute_sudo=True,
        digits="Product Unit",
    )

    @api.depends(
        "product_variant_ids.qty_available", "product_variant_ids.free_qty"
    )  # noqa
    def _compute_b2b_stock_quantities(self):
        for template in self:
            template.b2b_qty_available = sum(
                template.product_variant_ids.mapped("qty_available")
            )
            template.b2b_free_qty = sum(
                template.product_variant_ids.mapped("free_qty")
            )  # noqa

    @api.constrains("view_count")
    def _check_view_count(self):
        for record in self:
            if record.view_count < 0:
                raise ValidationError(
                    _(
                        "Lượt xem của sản phẩm '%(product_name)s' không được nhỏ hơn 0.",  # noqa
                        product_name=record.name or "",
                    )
                )

    def _search_get_detail(self, website, order, options):
        res = super()._search_get_detail(website, order, options)
        trade_type = options.get("trade_type")
        if trade_type in self.VALID_TRADE_TYPES:
            res["base_domain"].append([("trade_type", "=", trade_type)])
        country_id = options.get("country_id")
        if country_id:
            res["base_domain"].append([("origin_country_id", "=", country_id)])
        return res

    @api.model
    def _get_b2b_homepage_data(self, website=None):
        """Return trade counts and featured sell/buy/transport listings for homepage."""  # noqa

        domain: DomainType = (
            list(website.sale_product_domain())
            if website
            else [("sale_ok", "=", True), ("is_published", "=", True)]
        )
        counts = {trade_type: 0 for trade_type in self.VALID_TRADE_TYPES}
        grouped = self._read_group(
            domain=domain + [("trade_type", "in", self.VALID_TRADE_TYPES)],
            groupby=["trade_type"],
            aggregates=["__count"],
        )
        for trade_type, count in grouped:
            if trade_type in counts:
                counts[trade_type] = count
        counts["all"] = sum(counts.values())

        sell_products = self.search(
            domain + [("trade_type", "=", "sell")],
            order="create_date desc, id desc",
            limit=5,
        )
        buy_transport_products = self.search(
            domain + [("trade_type", "in", ("buy", "transport"))],
            order="create_date desc, id desc",
            limit=12,
        ).sorted(
            key=lambda p: (
                0 if "Đơn hàng gấp" in p.product_tag_ids.mapped("name") else 1,
                -(p.id or 0),
            )
        )[
            :5
        ]
        return {
            "counts": counts,
            "sell_products": sell_products,
            "buy_transport_products": buy_transport_products,
        }
