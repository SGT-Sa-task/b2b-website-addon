from odoo import fields, models


class B2BProductSpec(models.Model):
    """Structured technical specification rows for Sell Product detail page."""

    _name = "b2b.product.spec"
    _description = "B2B Product Technical Specification"
    _order = "sequence, id"

    product_tmpl_id = fields.Many2one(
        comodel_name="product.template",
        string="Product",
        required=True,
        ondelete="cascade",
        index=True,
    )
    name = fields.Char(
        string="Specification",
        required=True,
        translate=True,
        help="Specification attribute name (e.g. Chất liệu, Ứng dụng, Chứng nhận).",
    )
    value = fields.Char(
        string="Value",
        required=True,
        translate=True,
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
    )
