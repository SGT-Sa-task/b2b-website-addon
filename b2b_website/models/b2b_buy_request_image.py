from odoo import fields, models


class B2BBuyRequestImage(models.Model):
    _name = "b2b.buy.request.image"
    _description = "B2B Buy Request Reference Image"
    _order = "sequence, id"

    buy_request_id = fields.Many2one(
        comodel_name="b2b.buy.request",
        string="Buy Request",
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
