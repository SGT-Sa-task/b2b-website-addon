from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.translate import _


class B2BPromoBanner(models.Model):
    """Promotion banners for Homepage carousel and Company Offer tabs."""

    _name = "b2b.promo.banner"
    _description = "B2B Promotion Banner"
    _order = "sequence, id desc"

    name = fields.Char(
        string="Title",
        required=True,
        translate=True,
    )
    subtitle = fields.Char(
        string="Subtitle",
        translate=True,
    )
    badge_label = fields.Char(
        string="Badge Label",
        translate=True,
        help="Short tag such as 'Ưu đãi quý IV/2026' or 'Hội chợ giao thương'.",
    )
    image = fields.Image(
        string="Banner Image",
        max_width=1200,
        max_height=600,
        required=True,
    )
    target_url = fields.Char(
        string="Target URL",
        default="/san-pham-can-ban",
        required=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="B2B Company",
        domain="[('is_b2b_company', '=', True)]",
        ondelete="cascade",
        index=True,
        help="Optional company link to display this offer under the Company Offers tab.",
    )
    show_on_homepage = fields.Boolean(
        string="Show on Homepage",
        default=True,
        index=True,
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
    )
    active = fields.Boolean(
        string="Active",
        default=True,
    )
    date_start = fields.Date(string="Start Date")
    date_end = fields.Date(string="End Date")

    @api.constrains("date_start", "date_end")
    def _check_date_range(self):
        for banner in self:
            if banner.date_start and banner.date_end and banner.date_start > banner.date_end:  # noqa: E501
                raise ValidationError(
                    _(
                        "End date of promotion '%(promo_title)s' must be on or "
                        "after the start date.",
                        promo_title=banner.name or "",
                    )
                )
