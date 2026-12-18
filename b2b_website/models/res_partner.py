from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.translate import _, html_translate


class ResPartner(models.Model):
    _inherit = "res.partner"

    is_b2b_company = fields.Boolean(
        string="B2B Company",
        default=False,
        index=True,
    )
    b2b_is_published = fields.Boolean(
        string="Published on B2B Portal",
        default=True,
        index=True,
    )
    b2b_verified = fields.Boolean(
        string="Verified Enterprise",
        default=False,
        index=True,
    )
    b2b_member_code = fields.Char(
        string="SGT Member Code",
        help="Saigon Trade member identifier such as SGT-0312847591.",
    )
    b2b_cover_image = fields.Image(
        string="Company Cover Banner",
        max_width=1920,
        max_height=720,
    )
    b2b_slogan = fields.Char(
        string="Company Slogan",
        translate=True,
    )
    b2b_industry = fields.Char(
        string="Primary Industry",
        translate=True,
        index=True,
    )
    b2b_founded_year = fields.Integer(
        string="Founded Year",
    )
    b2b_joined_year = fields.Integer(
        string="SGT Joined Year",
    )
    b2b_sgt_tenure_years = fields.Integer(
        string="Years on SGT",
        compute="_compute_b2b_sgt_tenure_years",
    )
    b2b_company_size = fields.Selection(
        selection=[
            ("1_10", "1 – 10 nhân sự"),
            ("11_50", "11 – 50 nhân sự"),
            ("51_200", "51 – 200 nhân sự"),
            ("201_500", "201 – 500 nhân sự"),
            ("500_plus", "Trên 500 nhân sự"),
        ],
        string="Company Size",
    )
    b2b_response_rate = fields.Float(
        string="Response Rate (%)",
        default=100.0,
    )
    b2b_follower_count = fields.Integer(
        string="Followers",
        default=0,
    )
    b2b_factory_capacity_html = fields.Html(
        string="Factory & Logistics Capacity",
        translate=html_translate,
        sanitize_overridable=True,
        sanitize_attributes=False,
        sanitize_form=False,
    )
    b2b_factory_image = fields.Image(
        string="Factory & Warehouse Image",
        max_width=1280,
        max_height=720,
    )
    b2b_intro_html = fields.Html(
        string="Company Introduction (Website)",
        translate=html_translate,
        sanitize_overridable=True,
        sanitize_attributes=False,
        sanitize_form=False,
    )
    b2b_product_ids = fields.One2many(
        comodel_name="product.template",
        inverse_name="b2b_company_id",
        string="B2B Sell Products",
    )
    b2b_product_count = fields.Integer(
        string="B2B Product Count",
        compute="_compute_b2b_product_count",
    )
    b2b_buy_request_ids = fields.One2many(
        comodel_name="b2b.buy.request",
        inverse_name="buyer_partner_id",
        string="B2B Buy Requests",
    )
    b2b_content_ids = fields.One2many(
        comodel_name="b2b.company.content",
        inverse_name="partner_id",
        string="Catalogs, Videos & News",
    )
    b2b_promo_ids = fields.One2many(
        comodel_name="b2b.promo.banner",
        inverse_name="partner_id",
        string="Company Promotions",
    )
    b2b_website_url = fields.Char(
        string="B2B Profile URL",
        compute="_compute_b2b_website_url",
    )

    @api.depends("b2b_joined_year")
    def _compute_b2b_sgt_tenure_years(self):
        current_year = fields.Date.context_today(self).year
        for partner in self:
            if partner.b2b_joined_year and partner.b2b_joined_year <= current_year:
                partner.b2b_sgt_tenure_years = max(
                    1, current_year - partner.b2b_joined_year
                )
            else:
                partner.b2b_sgt_tenure_years = 0

    @api.depends("b2b_product_ids.is_published", "b2b_product_ids.b2b_is_sell_listing")
    def _compute_b2b_product_count(self):
        for partner in self:
            partner.b2b_product_count = len(
                partner.b2b_product_ids.filtered(
                    lambda p: p.is_published and p.sale_ok
                )
            )

    @api.depends("name")
    def _compute_b2b_website_url(self):
        for partner in self:
            if not partner.id:
                partner.b2b_website_url = "/doanh-nghiep"
            else:
                slug_value = self.env["ir.http"]._slug(partner)
                partner.b2b_website_url = f"/doanh-nghiep/{slug_value}"

    @api.onchange("is_b2b_company")
    def _onchange_is_b2b_company(self):
        if self.is_b2b_company and not self.is_company:
            self.is_company = True
            self.company_type = "company"

    @api.constrains("b2b_founded_year", "b2b_joined_year", "b2b_response_rate")
    def _check_b2b_company_fields(self):
        current_year = fields.Date.context_today(self).year
        for partner in self:
            if partner.b2b_founded_year and not (
                1800 <= partner.b2b_founded_year <= current_year
            ):
                raise ValidationError(
                    _(
                        "Founded year %(founded_year)d of '%(partner_name)s' must be "
                        "between 1800 and %(max_year)d.",
                        founded_year=partner.b2b_founded_year,
                        partner_name=partner.name or "",
                        max_year=current_year,
                    )
                )
            if partner.b2b_joined_year and not (
                1990 <= partner.b2b_joined_year <= current_year
            ):
                raise ValidationError(
                    _(
                        "SGT joined year %(joined_year)d of '%(partner_name)s' must "
                        "be between 1990 and %(max_year)d.",
                        joined_year=partner.b2b_joined_year,
                        partner_name=partner.name or "",
                        max_year=current_year,
                    )
                )
            if not (0.0 <= partner.b2b_response_rate <= 100.0):
                raise ValidationError(
                    _(
                        "Response rate of '%(partner_name)s' must be between 0 and 100.",
                        partner_name=partner.name or "",
                    )
                )
