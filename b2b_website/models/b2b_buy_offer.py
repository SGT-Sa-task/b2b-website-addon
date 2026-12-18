from odoo import api, fields, models
from odoo.tools.translate import _


class B2BBuyOffer(models.Model):
    """Supplier quotation submitted against a B2B Buy Request (RFQ)."""

    _name = "b2b.buy.offer"
    _description = "B2B Supplier Offer"
    _order = "create_date desc, id desc"

    name = fields.Char(
        string="Offer Code",
        readonly=True,
        copy=False,
        default=lambda self: _("New"),
        index=True,
    )
    buy_request_id = fields.Many2one(
        comodel_name="b2b.buy.request",
        string="Buy Request",
        required=True,
        ondelete="cascade",
        index=True,
    )
    supplier_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Matched Supplier",
        domain="[('is_b2b_company', '=', True)]",
        ondelete="set null",
    )
    supplier_company_name = fields.Char(
        string="Supplier Company Name",
        required=True,
    )
    contact_name = fields.Char(
        string="Contact Person",
        required=True,
    )
    contact_phone = fields.Char(
        string="Phone",
    )
    contact_email = fields.Char(
        string="Email",
        required=True,
    )
    quoted_price = fields.Char(
        string="Quoted Price / Range",
    )
    delivery_lead_time = fields.Char(
        string="Estimated Delivery",
    )
    proposal_message = fields.Text(
        string="Proposal Details",
        required=True,
    )
    state = fields.Selection(
        selection=[
            ("new", "Mới gửi"),
            ("reviewed", "Đã xem"),
            ("forwarded", "Đã chuyển người mua"),
            ("archived", "Lưu trữ"),
        ],
        string="Status",
        default="new",
        required=True,
        index=True,
    )
    assigned_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Assigned Consultant",
    )

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        new_label = _("New")
        for vals in vals_list:
            if not vals.get("name") or vals.get("name") == new_label:
                vals["name"] = seq.next_by_code("b2b.buy.offer") or "OFR-NEW"
        return super().create(vals_list)
