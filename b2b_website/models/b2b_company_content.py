from odoo import fields, models
from odoo.tools.translate import html_translate


class B2BCompanyContent(models.Model):
    """Company Catalogs, Videos, and News displayed on Company Profile tabs."""

    _name = "b2b.company.content"
    _description = "B2B Company Catalog, Video & News"
    _order = "published_date desc, sequence, id desc"

    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Company",
        domain="[('is_b2b_company', '=', True)]",
        required=True,
        ondelete="cascade",
        index=True,
    )
    content_type = fields.Selection(
        selection=[
            ("catalog", "Catalog PDF"),
            ("video", "Video"),
            ("news", "News"),
        ],
        string="Content Type",
        required=True,
        default="catalog",
        index=True,
    )
    name = fields.Char(
        string="Title",
        required=True,
        translate=True,
    )
    summary = fields.Text(
        string="Summary",
        translate=True,
    )
    body_html = fields.Html(
        string="Article Body",
        translate=html_translate,
        sanitize_overridable=True,
        sanitize_attributes=False,
        sanitize_form=False,
    )
    cover_image = fields.Image(
        string="Cover Image",
        max_width=1200,
        max_height=800,
    )
    attachment_file = fields.Binary(
        string="Catalog PDF File",
        attachment=True,
    )
    attachment_filename = fields.Char(
        string="File Name",
    )
    video_url = fields.Char(
        string="Video URL",
        help="YouTube/Vimeo or direct video URL.",
    )
    published_date = fields.Date(
        string="Published Date",
        default=fields.Date.context_today,
    )
    sequence = fields.Integer(
        string="Sequence",
        default=10,
    )
    active = fields.Boolean(
        string="Active",
        default=True,
    )
