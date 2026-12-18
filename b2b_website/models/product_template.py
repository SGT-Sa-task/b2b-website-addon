from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.translate import _, html_translate


class ProductTemplate(models.Model):
    _name = "product.template"
    _inherit = ["product.template", "website.published.multi.mixin"]

    b2b_is_sell_listing = fields.Boolean(
        string="Show on B2B Sell Portal",
        default=False,
        index=True,
    )
    b2b_category_ids = fields.Many2many(
        comodel_name="b2b.category",
        relation="b2b_product_category_rel",
        column1="product_tmpl_id",
        column2="category_id",
        string="B2B Categories",
    )
    b2b_primary_category_id = fields.Many2one(
        comodel_name="b2b.category",
        string="Primary B2B Category",
        ondelete="set null",
        index=True,
    )
    b2b_company_id = fields.Many2one(
        comodel_name="res.partner",
        string="Supplier Company",
        domain="[('is_b2b_company', '=', True)]",
        ondelete="set null",
        index=True,
    )
    b2b_is_featured_hero = fields.Boolean(
        string="Featured Hero Product",
        default=False,
        index=True,
        help="Show in the large Featured Products banner block on Homepage.",
    )
    b2b_hero_tagline = fields.Char(
        string="Hero Feature Tagline",
        translate=True,
    )
    b2b_highlight_group = fields.Selection(
        selection=[
            ("trending", "Top Trending"),
            ("best_offer", "Best Offer"),
            ("new_arrival", "New Arrival"),
        ],
        string="B2B Highlight Group",
        index=True,
    )
    b2b_discount_percent = fields.Integer(
        string="B2B Discount (%)",
        default=0,
        help="Optional discount badge percentage for Best Offer cards.",
    )
    b2b_price_min = fields.Float(
        string="Reference Min Price",
        digits="Product Price",
        default=0.0,
    )
    b2b_price_max = fields.Float(
        string="Reference Max Price",
        digits="Product Price",
        default=0.0,
    )
    b2b_price_note = fields.Char(
        string="Price Note",
        default="chưa VAT",
        translate=True,
    )
    b2b_moq = fields.Char(
        string="Minimum Order Quantity (MOQ)",
        translate=True,
    )
    b2b_unit_label = fields.Char(
        string="B2B Unit Label",
        translate=True,
        help="Display unit suffix such as /Piece(s), /Pair, /Box, /Mét.",
    )
    b2b_quote_unit_options = fields.Char(
        string="Quote Unit Options",
        translate=True,
        help="Comma-separated units for Quick Quote form (e.g. Mét, Cây (6m), Tấn).",
    )
    b2b_spec_summary = fields.Char(
        string="B2B Spec Summary",
        translate=True,
        help="Comma-separated key specs for Style 1 tags or Style 2 summary.",
    )
    b2b_brand_logo = fields.Image(
        string="B2B Brand / Supplier Logo",
        max_width=256,
        max_height=128,
    )
    b2b_supplier_name = fields.Char(
        string="B2B Supplier Name",
    )
    b2b_has_video = fields.Boolean(
        string="Has Product Video",
        default=False,
    )
    b2b_trade_scope = fields.Selection(
        selection=[
            ("nationwide", "Toàn quốc"),
            ("regional", "Khu vực"),
            ("export", "Xuất khẩu"),
        ],
        string="Trade Scope",
        default="nationwide",
    )
    b2b_date_published = fields.Date(
        string="Listing Date",
        default=fields.Date.context_today,
    )
    b2b_date_expiry = fields.Date(
        string="Expiry Date",
    )
    b2b_website_sequence = fields.Integer(
        string="Website Sequence",
        default=100,
        index=True,
    )
    b2b_description_html = fields.Html(
        string="B2B Product Description",
        translate=html_translate,
        sanitize_overridable=True,
        sanitize_attributes=False,
        sanitize_form=False,
    )
    b2b_image_ids = fields.One2many(
        comodel_name="b2b.product.image",
        inverse_name="product_tmpl_id",
        string="Gallery Images",
    )
    b2b_spec_ids = fields.One2many(
        comodel_name="b2b.product.spec",
        inverse_name="product_tmpl_id",
        string="Technical Specifications",
    )

    @api.depends_context("lang")
    def _compute_website_url(self):
        super()._compute_website_url()
        for product in self:
            if product.id:
                slug_value = self.env["ir.http"]._slug(product)
                product.website_url = f"/san-pham-can-ban/{slug_value}"

    @api.constrains("b2b_price_min", "b2b_price_max")
    def _check_b2b_price_range(self):
        for product in self:
            if product.b2b_price_min < 0 or product.b2b_price_max < 0:
                raise ValidationError(
                    _(
                        "Reference prices for '%(product_name)s' cannot be negative.",
                        product_name=product.name or "",
                    )
                )
            if (
                product.b2b_price_max > 0
                and product.b2b_price_min > product.b2b_price_max
            ):
                raise ValidationError(
                    _(
                        "Min reference price of '%(product_name)s' cannot exceed "
                        "max reference price.",
                        product_name=product.name or "",
                    )
                )

    @api.constrains("b2b_date_published", "b2b_date_expiry")
    def _check_b2b_dates(self):
        for product in self:
            if (
                product.b2b_date_published
                and product.b2b_date_expiry
                and product.b2b_date_published > product.b2b_date_expiry
            ):
                raise ValidationError(
                    _(
                        "Expiry date of '%(product_name)s' must be on or after the "
                        "listing date.",
                        product_name=product.name or "",
                    )
                )

    def _get_b2b_supplier_display_name(self):
        self.ensure_one()
        return self.b2b_company_id.name or self.b2b_supplier_name or ""

    def _is_b2b_listing_valid(self):
        self.ensure_one()
        if not self.b2b_date_expiry:
            return True
        return self.b2b_date_expiry >= fields.Date.context_today(self)
