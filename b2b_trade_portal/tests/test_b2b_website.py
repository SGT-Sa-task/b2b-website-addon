import json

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
        cls.company = cls.Partner.create({
            'name': 'HTTP Test B2B Co',
            'is_b2b_company': True,
            'is_company': True,
            'company_type': 'company',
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
            'origin_country_id': cls.vn_country.id,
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

    def test_01_shop_trade_type_filtering_and_b2b_ui(self):
        """Verify /shop renders B2B 5-column UI and filters by trade_type."""
        res_all = self.url_open('/shop')
        self.assertEqual(res_all.status_code, 200)
        html_all = res_all.text
        self.assertIn('b2b_portal_wrapper', html_all)
        self.assertIn('b2b_grid_5col', html_all)
        self.assertIn('Liên hệ', html_all)
        self.assertNotIn(self.unpublished_product.name, html_all)

        res_sell = self.url_open('/shop?trade_type=sell')
        self.assertEqual(res_sell.status_code, 200)
        self.assertIn(self.sell_product.name, res_sell.text)
        self.assertNotIn(self.transport_product.name, res_sell.text)
        self.assertNotIn(self.unpublished_product.name, res_sell.text)

        res_buy = self.url_open('/shop?trade_type=buy')
        self.assertEqual(res_buy.status_code, 200)
        self.assertIn(self.buy_product.name, res_buy.text)
        self.assertNotIn(self.sell_product.name, res_buy.text)

        res_transport = self.url_open('/shop?trade_type=transport')
        self.assertEqual(res_transport.status_code, 200)
        self.assertIn(self.transport_product.name, res_transport.text)
        self.assertNotIn(self.sell_product.name, res_transport.text)

    def test_02_product_detail_view_count_and_hidden_cart(self):
        """Verify product detail increments view_count once per session and hides cart/price."""
        initial_views = self.sell_product.view_count
        url = self.sell_product.website_url

        res1 = self.url_open(url)
        self.assertEqual(res1.status_code, 200)
        self.assertIn('b2b_detail_summary_card', res1.text)
        self.assertIn('Liên hệ', res1.text)
        self.assertIn('id="o_wsale_cta_wrapper" class="d-none"', res1.text)

        self.env.invalidate_all()
        self.assertEqual(self.sell_product.view_count, initial_views + 1)

        # Reloading in the same session should not double-count
        res2 = self.url_open(url)
        self.assertEqual(res2.status_code, 200)
        self.env.invalidate_all()
        self.assertEqual(self.sell_product.view_count, initial_views + 1)

    def test_03_cart_endpoints_disabled(self):
        """Verify /shop/cart redirects to /shop and /shop/cart/add is forbidden."""
        res_cart = self.url_open('/shop/cart')
        self.assertEqual(res_cart.status_code, 200)
        self.assertTrue(res_cart.url.rstrip('/').endswith('/shop'))

        payload = {
            'jsonrpc': '2.0',
            'method': 'call',
            'params': {
                'product_template_id': self.sell_product.id,
                'product_id': self.sell_product.product_variant_id.id,
                'quantity': 1,
            },
            'id': 1,
        }
        res_add = self.opener.post(
            f'{self.base_url()}/shop/cart/add',
            data=json.dumps(payload),
            headers={'Content-Type': 'application/json'},
            timeout=10,
        )
        self.assertTrue(
            res_add.status_code == 403 or 'Forbidden' in res_add.text,
            f"Expected 403 Forbidden from /shop/cart/add, got {res_add.status_code}: {res_add.text}",
        )
