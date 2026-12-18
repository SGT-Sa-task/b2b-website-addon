from odoo import fields, models


class B2BInquiry(models.Model):
    """Store B2B consultation and Request for Quotation (RFQ) inquiries."""

    _name = "b2b.inquiry"
    _description = "Yêu cầu báo giá & Tư vấn B2B"
    _order = "create_date desc, id desc"

    name = fields.Char(
        string="Tên doanh nghiệp / Người liên hệ",
        required=True,
    )
    contact_info = fields.Char(
        string="Số điện thoại / Email",
        required=True,
    )
    inquiry_type = fields.Selection(
        selection=[
            ("sell", "Cần bán"),
            ("buy", "Cần mua"),
            ("transport", "Vận tải"),
            ("consult", "Tư vấn chung"),
        ],
        string="Nhu cầu",
        default="consult",
        required=True,
        index=True,
    )
    product_id = fields.Many2one(
        comodel_name="product.template",
        string="Tin giao dịch liên quan",
        ondelete="set null",
        index=True,
    )
    message = fields.Text(string="Nội dung chi tiết")
    state = fields.Selection(
        selection=[
            ("new", "Mới"),
            ("in_progress", "Đang xử lý"),
            ("done", "Hoàn tất"),
        ],
        string="Trạng thái",
        default="new",
        required=True,
        index=True,
    )
