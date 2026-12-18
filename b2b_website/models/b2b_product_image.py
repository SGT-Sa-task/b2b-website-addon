from odoo import fields, models


class B2BProductImage(models.Model):
    """Extra product gallery images replacing website_sale product.image."""

    _name = "b2b.product.image"
    _description = "B2B Product Gallery Image"
    _order = "sequence, id"

    product_tmpl_id = fields.Many2one(
        comodel_name="product.template",
        string="Product",
        required=True,
        ondelete="cascade",
        index=True,
    )
    name = fields.Char(
        string="Caption",
        translate=True,
    )
    image_1920 = fields.Image(
        string="Image",
        max_width=1920,
        max_height=1920,
        required=True,
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
    )
