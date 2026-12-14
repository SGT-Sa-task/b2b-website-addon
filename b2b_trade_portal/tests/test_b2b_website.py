import json
import re

from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install', 'b2b_trade_portal')
class TestB2BWebsite(HttpCase):
    """HTTP integration tests for B2B Trade Portal Website Frontend."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Partner = cls.env['res.partner']
        cls.ProductTemplate = cls.env['product.template']
        cls.vn_country = cls.env.ref('base.vn')
        cls.us_country = cls.env.ref('base.us')
        cls.company = cls.Partner.create({
            'name': 'HTTP Test B2B Co',
            'is_b2b_company': True,
            'is_company': True,
            'company_type': 'company',
            'country_id': cls.vn_country.id,
            'email': 'secret-partner@example.com',
            'phone': '+84999888777',
            'b2b_founded_year': 2016,
            'b2b_main_products': 'Gạo & Nông sản',
            'b2b_company_size': '51_200',
            'b2b_export_markets': 'EU, Nhật Bản',
            'b2b_certificates': 'ISO 22000, HACCP',
            'b2b_intro_html': '<p>Nhà máy chế biến đạt chuẩn xuất khẩu.</p>',
        })
        cls.sell_product = cls.ProductTemplate.create({
            'name': 'HTTP Test Sell Rice',
            'trade_type': 'sell',
            'company_partner_id': cls.company.id,
            'origin_country_id': cls.vn_country.id,
            'supply_capacity': '100 tấn/tháng',
            'badge_label': 'B/L',
            'view_count': 5,
            'is_published': True,
            'sale_ok': True,
        })
        cls.buy_product = cls.ProductTemplate.create({
            'name': 'HTTP Test Buy Carton',
            'trade_type': 'buy',
            'company_partner_id': cls.company.id,
            'origin_country_id': cls.us_country.id,
            'is_published': True,
            'sale_ok': True,
        })
        cls.transport_product = cls.ProductTemplate.create({
            'name': 'HTTP Test Transport FCL',
            'type': 'service',
            'trade_type': 'transport',
            'company_partner_id': cls.company.id,
            'origin_country_id': cls.vn_country.id,
            'is_published': True,
            'sale_ok': True,
        })
        cls.unpublished_product = cls.ProductTemplate.create({
            'name': 'HTTP Test Unpublished Draft',
            'trade_type': 'sell',
            'company_partner_id': cls.company.id,
            'is_published': False,
            'sale_ok': True,
        })

    def test_01_homepage_b2b_sections(self):
        """Verify / renders B2B Hybrid Gateway homepage sections."""
        res = self.url_open('/')
        self.assertEqual(res.status_code, 200)
        html = res.text
        self.assertIn('b2b_hero_section', html)
        self.assertIn('b2b_pulse_grid', html)
        self.assertIn('b2b_board_panel', html)
        self.assertIn('b2b_consult_section', html)
        self.assertIn('0939 632 525', html)

    def test_02_shop_trade_type_country_and_view_switcher(self):
        """Verify /shop renders Trade Row, 3-col Grid switcher, and filters."""
        res_all = self.url_open('/shop')
        self.assertEqual(res_all.status_code, 200)
        html_all = res_all.text
        self.assertIn('b2b_trade_feed', html_all)
        self.assertIn('b2b_shop_sidebar', html_all)
        self.assertIn('Yêu cầu báo giá', html_all)
        self.assertNotIn(self.unpublished_product.name, html_all)

        res_grid = self.url_open('/shop?view=grid')
        self.assertEqual(res_grid.status_code, 200)
        self.assertIn('b2b_grid_3col', res_grid.text)

        res_sell = self.url_open('/shop?trade_type=sell')
        self.assertEqual(res_sell.status_code, 200)
        self.assertIn(self.sell_product.name, res_sell.text)
        self.assertNotIn(self.buy_product.name, res_sell.text)
        self.assertNotIn(self.transport_product.name, res_sell.text)

        res_buy = self.url_open('/shop?trade_type=buy')
        self.assertEqual(res_buy.status_code, 200)
        self.assertIn(self.buy_product.name, res_buy.text)
        self.assertNotIn(self.sell_product.name, res_buy.text)

        res_transport = self.url_open('/shop?trade_type=transport')
        self.assertEqual(res_transport.status_code, 200)
        self.assertIn(self.transport_product.name, res_transport.text)
        self.assertNotIn(self.sell_product.name, res_transport.text)

        res_us = self.url_open(f'/shop?country_id={self.us_country.id}')
        self.assertEqual(res_us.status_code, 200)
        self.assertIn(self.buy_product.name, res_us.text)
        self.assertNotIn(self.sell_product.name, res_us.text)

    def test_03_product_detail_spec_rfq_and_view_count(self):
        """Verify detail page renders spec table, sticky RFQ card, and increments view_count."""
        initial_views = self.sell_product.view_count
        url = f'/shop/{self.sell_product.id}'

        res = self.url_open(url)
        self.assertEqual(res.status_code, 200)
        html = res.text
        self.assertIn('b2b_spec_table', html)
        self.assertIn('b2b_detail_sticky_card', html)
        self.assertIn('Gửi Yêu Cầu Báo Giá (RFQ)', html)
        self.assertIn('HTTP Test B2B Co', html)
        self.assertIn('100 tấn/tháng', html)

        self.sell_product.invalidate_recordset(['view_count'])
        self.assertEqual(self.sell_product.view_count, initial_views + 1)

        # Second request in the same HTTP session must not double-count
        res_second = self.url_open(url)
        self.assertEqual(res_second.status_code, 200)
        self.sell_product.invalidate_recordset(['view_count'])
        self.assertEqual(self.sell_product.view_count, initial_views + 1)

    def test_04_public_inquiry_submission(self):
        """Verify public user can submit consultation / RFQ form to b2b.inquiry."""
        home = self.url_open('/')
        self.assertEqual(home.status_code, 200)
        match = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', home.text)
        self.assertTrue(match, "Expected CSRF token on homepage inquiry form")

        res = self.url_open(
            '/b2b/inquiry',
            data={
                'csrf_token': match.group(1),
                'name': 'Công ty Test RFQ',
                'contact_info': '0939632525',
                'inquiry_type': 'buy',
                'product_id': str(self.sell_product.id),
                'message': 'Cần báo giá FOB 2 container',
                'redirect_url': '/shop',
            },
            allow_redirects=False,
        )
        self.assertIn(res.status_code, (302, 303))
        self.assertIn('inquiry_sent=1', res.headers.get('Location', ''))

        inquiry = self.env['b2b.inquiry'].search([('name', '=', 'Công ty Test RFQ')], limit=1)
        self.assertTrue(inquiry)
        self.assertEqual(inquiry.product_id, self.sell_product)
        self.assertEqual(inquiry.inquiry_type, 'buy')

    def test_05_cart_endpoints_disabled(self):
        """Verify /shop/cart redirects to /shop and JSON-RPC cart endpoints return 403."""
        res_cart = self.url_open('/shop/cart', allow_redirects=False)
        self.assertIn(res_cart.status_code, (302, 303))
        self.assertTrue(res_cart.headers.get('Location', '').endswith('/shop'))

        res_add = self.url_open(
            '/shop/cart/add',
            data=json.dumps({
                'jsonrpc': '2.0',
                'method': 'call',
                'params': {'product_id': self.sell_product.product_variant_id.id, 'quantity': 1},
            }),
            headers={'Content-Type': 'application/json'},
        )
        payload = res_add.json()
        self.assertIn('error', payload)
        self.assertEqual(payload['error']['data']['name'], 'werkzeug.exceptions.Forbidden')

    def test_06_partner_showcase_on_sell_and_partner_page(self):
        """Verify dedicated /sell/<product> 2-tab showcase without /shop detail block."""
        shop_sell = self.url_open('/shop?trade_type=sell')
        self.assertEqual(shop_sell.status_code, 200)
        self.assertIn(f'/sell/', shop_sell.text)

        initial_views = self.sell_product.view_count
        res_sell = self.url_open(f'/sell/{self.sell_product.id}')
        self.assertEqual(res_sell.status_code, 200)
        sell_html = res_sell.text
        self.assertIn('b2b_partner_showcase', sell_html)
        self.assertNotIn('b2b_detail_sticky_card', sell_html)
        self.assertNotIn('id="product_detail_main"', sell_html)
        self.assertIn('Giới thiệu công ty đối tác', sell_html)
        self.assertIn('Sản phẩm của công ty', sell_html)
        self.assertIn('Gạo &amp; Nông sản', sell_html)
        self.assertIn('EU, Nhật Bản', sell_html)
        self.assertIn('ISO 22000', sell_html)
        self.assertIn('HACCP', sell_html)
        self.assertIn('Nhà máy chế biến đạt chuẩn xuất khẩu.', sell_html)
        self.assertIn('b2b_product_subtabs', sell_html)
        self.assertIn(self.sell_product.name, sell_html)
        self.assertIn(self.buy_product.name, sell_html)
        self.assertNotIn('secret-partner@example.com', sell_html)
        self.assertNotIn('+84999888777', sell_html)

        self.sell_product.invalidate_recordset(['view_count'])
        self.assertEqual(self.sell_product.view_count, initial_views + 1)
        res_sell_again = self.url_open(f'/sell/{self.sell_product.id}')
        self.assertEqual(res_sell_again.status_code, 200)
        self.sell_product.invalidate_recordset(['view_count'])
        self.assertEqual(self.sell_product.view_count, initial_views + 1)

        res_partner = self.url_open(f'/partner/{self.company.id}')
        self.assertEqual(res_partner.status_code, 200)
        partner_html = res_partner.text
        self.assertIn('b2b_partner_showcase', partner_html)
        self.assertIn('HTTP Test B2B Co', partner_html)
        self.assertIn('b2b_product_subtabs', partner_html)
        self.assertIn(self.sell_product.name, partner_html)
        self.assertNotIn('secret-partner@example.com', partner_html)
        self.assertNotIn('+84999888777', partner_html)

        orphan_sell = self.ProductTemplate.create({
            'name': 'HTTP Test Orphan Sell',
            'trade_type': 'sell',
            'is_published': True,
            'sale_ok': True,
        })
        res_orphan_redirect = self.url_open(f'/sell/{orphan_sell.id}', allow_redirects=False)
        self.assertIn(res_orphan_redirect.status_code, (302, 303))
        res_orphan = self.url_open(f'/shop/{orphan_sell.id}')
        self.assertEqual(res_orphan.status_code, 200)
        self.assertNotIn('b2b_partner_showcase', res_orphan.text)
