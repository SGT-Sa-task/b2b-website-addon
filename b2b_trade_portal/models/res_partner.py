from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.translate import html_translate


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_b2b_company = fields.Boolean(
        string='Công ty B2B',
        default=False,
        index=True,
        tracking=True,
    )
    b2b_cover_image = fields.Image(
        string='Ảnh bìa doanh nghiệp',
        max_width=1920,
        max_height=720,
    )
    b2b_industry = fields.Char(
        string='Ngành nghề chính',
        translate=True,
        index=True,
    )
    b2b_main_products = fields.Char(
        string='Sản phẩm chính',
        translate=True,
    )
    b2b_export_markets = fields.Char(
        string='Thị trường xuất khẩu chính',
        translate=True,
    )
    b2b_certificates = fields.Char(
        string='Chứng chỉ chất lượng',
    )
    b2b_founded_year = fields.Integer(
        string='Năm thành lập',
        tracking=True,
    )
    b2b_company_size = fields.Selection(
        selection=[
            ('1_10', '1 – 10 nhân sự'),
            ('11_50', '11 – 50 nhân sự'),
            ('51_200', '51 – 200 nhân sự'),
            ('201_500', '201 – 500 nhân sự'),
            ('500_plus', 'Trên 500 nhân sự'),
        ],
        string='Quy mô công ty',
        tracking=True,
    )
    b2b_intro_html = fields.Html(
        string='Giới thiệu công ty (Website)',
        translate=html_translate,
        sanitize_overridable=True,
        sanitize_attributes=False,
        sanitize_form=False,
    )
    b2b_product_ids = fields.One2many(
        comodel_name='product.template',
        inverse_name='company_partner_id',
        string='Tin đăng B2B',
    )
    b2b_product_count = fields.Integer(
        string='Số tin đăng B2B',
        compute='_compute_b2b_product_count',
    )

    @api.depends('b2b_product_ids')
    def _compute_b2b_product_count(self):
        for partner in self:
            partner.b2b_product_count = len(partner.b2b_product_ids)

    @api.onchange('is_b2b_company')
    def _onchange_is_b2b_company(self):
        if self.is_b2b_company and not self.is_company:
            self.is_company = True
            self.company_type = 'company'

    @api.constrains('b2b_founded_year')
    def _check_b2b_founded_year(self):
        for partner in self:
            if partner.b2b_founded_year:
                current_year = fields.Date.context_today(partner).year
                if not (1800 <= partner.b2b_founded_year <= current_year):
                    raise ValidationError(
                        _(
                            "Năm thành lập %(founded_year)d của công ty '%(partner_name)s' "
                            "phải nằm trong khoảng từ 1800 đến %(max_year)d.",
                            founded_year=partner.b2b_founded_year,
                            partner_name=partner.name or '',
                            max_year=current_year,
                        )
                    )

    def action_view_b2b_products(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _("Tin đăng B2B - %(partner_name)s", partner_name=self.name or ''),
            'res_model': 'product.template',
            'view_mode': 'list,kanban,form',
            'domain': [('company_partner_id', '=', self.id)],
            'context': {
                'default_company_partner_id': self.id,
                'default_trade_type': 'sell',
                'list_view_ref': 'b2b_trade_portal.b2b_product_template_list_view',
            },
        }
