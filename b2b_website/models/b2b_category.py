from odoo import api, fields, models


class B2BCategory(models.Model):
    """Website B2B category hierarchy replacing website_sale public categories."""

    _name = "b2b.category"
    _description = "B2B Website Category"
    _parent_name = "parent_id"
    _parent_store = True
    _order = "sequence, name, id"

    name = fields.Char(
        string="Category Name",
        required=True,
        translate=True,
    )
    parent_id = fields.Many2one(
        comodel_name="b2b.category",
        string="Parent Category",
        ondelete="cascade",
        index=True,
    )
    child_id = fields.One2many(
        comodel_name="b2b.category",
        inverse_name="parent_id",
        string="Child Categories",
    )
    parent_path = fields.Char(index=True)
    sequence = fields.Integer(
        string="Sequence",
        default=10,
    )
    active = fields.Boolean(
        string="Active",
        default=True,
    )
    website_id = fields.Many2one(
        comodel_name="website",
        string="Website",
        ondelete="cascade",
        index=True,
    )
    b2b_icon_class = fields.Char(
        string="B2B Icon Class",
        default="fa-cube",
        help="FontAwesome icon class shown on Homepage sidebar and category grid.",
    )
    b2b_icon_image = fields.Image(
        string="B2B Category Icon Image",
        max_width=128,
        max_height=128,
    )
    b2b_show_on_home = fields.Boolean(
        string="Show on B2B Homepage",
        default=False,
        index=True,
    )
    website_url = fields.Char(
        string="Website URL",
        compute="_compute_website_url",
    )

    @api.depends("name")
    def _compute_website_url(self):
        for category in self:
            if not category.id:
                category.website_url = "/san-pham-can-ban"
            else:
                category.website_url = f"/san-pham-can-ban?category={category.id}"
