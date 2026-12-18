from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    is_b2b_consultant = fields.Boolean(
        string="B2B Support Consultant",
        default=False,
        index=True,
        help="Show this user in the Saigon Trade consultant support sidebar.",
    )
    b2b_consultant_title = fields.Char(
        string="Consultant Role Title",
        translate=True,
    )
