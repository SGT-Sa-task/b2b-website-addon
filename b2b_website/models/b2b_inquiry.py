from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.translate import _


class B2BInquiry(models.Model):
    """Customer RFQ, Company Quote Request, and General Consultation leads."""

    _name = "b2b.inquiry"
    _description = "B2B Inquiry & Quote Request"
    _order = "create_date desc, id desc"

    name = fields.Char(
        string="Reference",
        readonly=True,
        copy=False,
        default=lambda self: _("New"),
        index=True,
    )
    inquiry_type = fields.Selection(
        selection=[
            ("product_rfq", "Báo giá sản phẩm"),
            ("company_quote", "Yêu cầu báo giá công ty"),
            ("consult", "Tư vấn chung SGT"),
        ],
        string="Inquiry Type",
        default="consult",
        required=True,
        index=True,
    )
    salutation = fields.Selection(
        selection=[
            ("mr", "Ông"),
            ("ms", "Bà"),
        ],
        string="Salutation",
    )
    contact_name = fields.Char(
        string="Contact Name",
        required=True,
    )
    company_name = fields.Char(
        string="Company Name",
    )
    email = fields.Char(
        string="Business Email",
    )
    phone = fields.Char(
        string="Phone",
    )
    subject_topic = fields.Selection(
        selection=[
            ("wholesale_project", "Báo giá đơn hàng sỉ / dự án"),
            ("distributor", "Đăng ký làm đại lý phân phối"),
            ("sample_catalog", "Yêu cầu gửi mẫu thử & Catalogue"),
            ("technical_consult", "Tư vấn kỹ thuật sản phẩm"),
            ("other", "Khác"),
        ],
        string="Request Topic",
    )
    product_tmpl_id = fields.Many2one(
        comodel_name="product.template",
        string="Related Product",
        ondelete="set null",
        index=True,
    )
    target_partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Target B2B Company",
        domain="[('is_b2b_company', '=', True)]",
        ondelete="set null",
        index=True,
    )
    quantity = fields.Float(
        string="Quantity",
        default=0.0,
    )
    unit_label = fields.Char(
        string="Unit",
    )
    message = fields.Text(
        string="Message",
    )
    state = fields.Selection(
        selection=[
            ("new", "Mới"),
            ("in_progress", "Đang xử lý"),
            ("quoted", "Đã phản hồi"),
            ("done", "Hoàn tất"),
            ("cancelled", "Đã hủy"),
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
    internal_note = fields.Text(
        string="Internal Note",
    )

    @api.model_create_multi
    def create(self, vals_list):
        seq = self.env["ir.sequence"]
        new_label = _("New")
        for vals in vals_list:
            if not vals.get("name") or vals.get("name") == new_label:
                vals["name"] = seq.next_by_code("b2b.inquiry") or "INQ-NEW"
        return super().create(vals_list)

    @api.constrains("email", "phone", "quantity")
    def _check_inquiry_contact_and_qty(self):
        for inq in self:
            if not (inq.email or inq.phone):
                raise ValidationError(
                    _(
                        "Inquiry '%(inquiry_ref)s' must include at least an email "
                        "address or phone number.",
                        inquiry_ref=inq.name or inq.contact_name or "",
                    )
                )
            if inq.quantity < 0:
                raise ValidationError(
                    _(
                        "Requested quantity on inquiry '%(inquiry_ref)s' cannot be "
                        "negative.",
                        inquiry_ref=inq.name or "",
                    )
                )
