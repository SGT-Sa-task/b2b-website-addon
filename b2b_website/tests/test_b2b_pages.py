import base64
import datetime
import json

from odoo import fields
from odoo.tests import HttpCase, tagged

TINY_PNG = base64.b64decode(
    b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
    b"+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


@tagged("post_install", "-at_install", "b2b_website")
class TestB2BPagesAndAPIs(HttpCase):
    """HTTP page rendering and JSON API workflow tests for B2B Portal."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        today = fields.Date.today()
        cls.category = cls.env["b2b.category"].create(
            {
                "name": "Test Industrial Pipes",
                "b2b_show_on_home": True,
                "b2b_icon_class": "fa-cogs",
            }
        )
        cls.company = cls.env["res.partner"].create(
            {
                "name": "Test Saigon Industrial Pipes Co",
                "is_company": True,
                "is_b2b_company": True,
                "b2b_is_published": True,
                "b2b_verified": True,
                "b2b_member_code": "SGT-TEST-01",
                "phone": "0939111222",
                "city": "TP. Hồ Chí Minh",
                "b2b_industry": "Nhựa công nghiệp",
                "b2b_founded_year": 2016,
                "b2b_joined_year": 2021,
            }
        )
        cls.product = cls.env["product.template"].create(
            {
                "name": "Test HDPE Pipe DN110",
                "sale_ok": True,
                "is_published": True,
                "b2b_is_sell_listing": True,
                "b2b_company_id": cls.company.id,
                "b2b_primary_category_id": cls.category.id,
                "b2b_price_min": 200000,
                "b2b_price_max": 1000000,
                "b2b_unit_label": "/Mét",
                "b2b_moq": "500 Mét",
                "image_1920": TINY_PNG,
            }
        )
        cls.env["b2b.product.spec"].create(
            {
                "product_tmpl_id": cls.product.id,
                "name": "Chất liệu",
                "value": "HDPE PE100",
            }
        )
        cls.env["b2b.company.content"].create(
            {
                "partner_id": cls.company.id,
                "content_type": "news",
                "name": "Test Expansion News",
                "summary": "New factory line launched.",
            }
        )
        cls.buy_open = cls.env["b2b.buy.request"].create(
            {
                "name": "Test Buy 10 Air Compressors",
                "category_id": cls.category.id,
                "buyer_partner_id": cls.company.id,
                "quantity_needed": 10,
                "unit_label": "Bộ",
                "delivery_location": "KCN Hiệp Phước",
                "date_published": today,
                "date_expiry": today + datetime.timedelta(days=15),
                "state": "open",
                "is_published": True,
            }
        )
        cls.buy_closed = cls.env["b2b.buy.request"].create(
            {
                "name": "Test Closed RFQ",
                "buyer_partner_id": cls.company.id,
                "quantity_needed": 2,
                "state": "closed",
                "is_published": True,
            }
        )

    def _call_json(self, route, params=None):
        res = self.url_open(
            route,
            data=json.dumps(
                {"jsonrpc": "2.0", "method": "call", "params": params or {}}
            ),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(res.status_code, 200)
        payload = res.json()
        self.assertNotIn("error", payload)
        return payload.get("result", {})

    def test_01_sell_buy_and_company_pages_render(self):
        for url in (
            "/san-pham-can-ban",
            f"/san-pham-can-ban/{self.product.id}",
            "/san-pham-can-mua",
            f"/san-pham-can-mua/{self.buy_open.id}",
            "/doanh-nghiep",
            f"/doanh-nghiep/{self.company.id}",
        ):
            res = self.url_open(url)
            self.assertEqual(res.status_code, 200, f"Expected 200 on {url}")

        sell_html = self.url_open(f"/san-pham-can-ban/{self.product.id}").text
        self.assertIn("Bảng thông số", sell_html)
        self.assertIn("HDPE PE100", sell_html)

        comp_html = self.url_open(f"/doanh-nghiep/{self.company.id}").text
        self.assertIn("THÔNG TIN CHUNG", comp_html)
        self.assertIn("Test Expansion News", comp_html)
        self.assertIn("YÊU CẦU BÁO GIÁ", comp_html)

    def test_02_submit_inquiry_and_buy_offer_apis(self):
        inq_res = self._call_json(
            "/b2b/api/inquiry/submit",
            {
                "inquiry_type": "company_quote",
                "salutation": "mr",
                "contact_name": "Tran Van B",
                "company_name": "Test Buyer Corp",
                "email": "buyer@example.com",
                "subject_topic": "wholesale_project",
                "target_partner_id": self.company.id,
                "message": "Need quote for 500m HDPE pipe.",
            },
        )
        self.assertTrue(inq_res.get("ok"))
        self.assertTrue((inq_res.get("code") or "").startswith("INQ-"))

        offer_ok = self._call_json(
            f"/b2b/api/buy-request/{self.buy_open.id}/offer",
            {
                "supplier_company_name": "Supplier Co",
                "contact_name": "Le Thi C",
                "contact_email": "sales@supplier.vn",
                "quoted_price": "65.000.000₫ / Bộ",
                "proposal_message": "In stock, CO/CQ ready.",
            },
        )
        self.assertTrue(offer_ok.get("ok"))
        self.assertTrue((offer_ok.get("code") or "").startswith("OFR-"))

        offer_closed = self._call_json(
            f"/b2b/api/buy-request/{self.buy_closed.id}/offer",
            {
                "supplier_company_name": "Supplier Co",
                "contact_name": "Le Thi C",
                "contact_email": "sales@supplier.vn",
                "proposal_message": "Late offer.",
            },
        )
        self.assertFalse(offer_closed.get("ok"))

    def test_03_company_phone_and_follow_apis(self):
        phone_res = self._call_json(f"/b2b/api/company/{self.company.id}/phone")
        self.assertTrue(phone_res.get("ok"))
        self.assertEqual(phone_res.get("phone"), "0939111222")

        initial = self.company.b2b_follower_count
        follow_res = self._call_json(
            f"/b2b/api/company/{self.company.id}/follow", {"action": "follow"}
        )
        self.assertTrue(follow_res.get("ok"))
        self.assertEqual(follow_res.get("follower_count"), initial + 1)
