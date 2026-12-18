from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.translate import _, html_translate


class B2BBuyRequest(models.Model):
    """Buyer RFQ / Buy Lead postings displayed on /san-pham-can-mua."""

    _name = "b2b.buy.request"
    _inherit = ["website.published.multi.mixin"]
    _description = "B2B Buy Request (RFQ)"
    _order = "date_published desc, id desc"

    code = fields.Char(
        string="RFQ Code",
        readonly=True,
        copy=False,
        default=lambda self: _("New"),
        index=True,
    )
    name = fields.Char(
        string="Request Title",
        required=True,
        translate=True,
    )
    category_id = fields.Many2one(
        comodel_name="b2b.category",
        string="B2B Category",
        ondelete="set null",
        index=True,
    )
    buyer_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Buyer Company",
        domain="[('is_b2b_company', '=', True)]",
        ondelete="set null",
        index=True,
    )
    quantity_needed = fields.Float(
        string="Quantity Needed",
        default=1.0,
    )
    unit_label = fields.Char(
        string="Unit",
        default="Bộ",
        translate=True,
    )
    trade_scope = fields.Selection(
        selection=[
            ("nationwide", "Toàn quốc"),
            ("regional", "Khu vực"),
            ("international", "Quốc tế"),
        ],
        string="Scope",
        default="nationwide",
    )
    delivery_location = fields.Char(
        string="Delivery Location",
        translate=True,
    )
    date_published = fields.Date(
        string="Published Date",
        default=fields.Date.context_today,
    )
    date_expiry = fields.Date(
        string="Expiry Date",
    )
    state = fields.Selection(
        selection=[
            ("draft", "Nháp"),
            ("open", "Đang tiếp nhận chào giá"),
            ("closed", "Đã đóng"),
            ("cancelled", "Đã hủy"),
        ],
        string="Status",
        default="open",
        required=True,
        index=True,
    )
    image_main = fields.Image(
        string="Reference Image",
        max_width=1920,
        max_height=1920,
    )
    image_ids = fields.One2many(
        comodel_name="b2b.buy.request.image",
        inverse_name="buy_request_id",
        string="Reference Gallery",
    )
    description_html = fields.Html(
        string="Product Description",
        translate=html_translate,
        sanitize_overridable=True,
        sanitize_attributes=False,
        sanitize_form=False,
    )
    requirements_html = fields.Html(
        string="Supplier Requirements",
        translate=html_translate,
        sanitize_overridable=True,
        sanitize_attributes=False,
        sanitize_form=False,
    )
    offer_ids = fields.One2many(
        comodel_name="b2b.buy.offer",
        inverse_name="buy_request_id",
        string="Supplier Offers",
    )
    offer_count = fields.Integer(
        string="Offer Count",
        compute="_compute_offer_count",
    )

    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for req in self:
            req.offer_count = len(req.offer_ids)

    @api.depends_context("lang")
    def _compute_website_url(self):
        super()._compute_website_url()
        for req in self:
            if req.id:
                slug_value = self.env["ir.http"]._slug(req)
                req.website_url = f"/san-pham-can-mua/{slug_value}"

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        new_label = _("New")
        for vals in vals_list:
            if not vals.get("code") or vals.get("code") == new_label:
                vals["code"] = seq.next_by_code("b2b.buy.request") or "RFQ-NEW"
        return super().create(vals_list)

    @api.constrains("date_published", "date_expiry", "quantity_needed")
    def _check_buy_request_constraints(self):
        for req in self:
            if req.quantity_needed <= 0:
                raise ValidationError(
                    _(
                        "Quantity needed for buy request '%(req_title)s' must be "
                        "greater than 0.",
                        req_title=req.name or "",
                    )
                )
            if (
                req.date_published
                and req.date_expiry
                and req.date_published > req.date_expiry
            ):
                raise ValidationError(
                    _(
                        "Expiry date of buy request '%(req_title)s' must be on or "
                        "after the published date.",
                        req_title=req.name or "",
                    )
                )

    def _is_accepting_offers(self):
        self.ensure_one()
        if self.state != "open":
            return False
        if self.date_expiry and self.date_expiry < fields.Date.context_today(self):
            return False
        return True
