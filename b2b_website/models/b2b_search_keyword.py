from odoo import fields, models


class B2BSearchKeyword(models.Model):
    _name = "b2b.search.keyword"
    _description = "B2B Homepage Search Suggestion Keyword"
    _order = "sequence, id"

    name = fields.Char(
        string="Keyword",
        required=True,
        translate=True,
    )
    target_url = fields.Char(
        string="Target URL",
        help=(
            "Optional custom URL. Defaults to /san-pham-can-ban?search=<keyword> "
            "when empty."
        ),
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
    )
    active = fields.Boolean(
        string="Active",
        default=True,
    )
