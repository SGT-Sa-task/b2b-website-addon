import datetime

from odoo import fields
from odoo.exceptions import AccessError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install", "b2b_website")
class TestB2BModels(TransactionCase):
    """Model constraint, sequence, and ACL tests for B2B Portal models."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.public_user = cls.env.ref("base.public_user")
        cls.Partner = cls.env["res.partner"]
        cls.Product = cls.env["product.template"]
        cls.BuyRequest = cls.env["b2b.buy.request"]
        cls.BuyOffer = cls.env["b2b.buy.offer"]
        cls.Inquiry = cls.env["b2b.inquiry"]
        cls.Banner = cls.env["b2b.promo.banner"]

        cls.company = cls.Partner.create(
            {
                "name": "Test B2B Plastic Corp",
                "is_company": True,
                "is_b2b_company": True,
                "b2b_is_published": True,
                "b2b_founded_year": 2015,
                "b2b_joined_year": 2021,
                "phone": "0909123456",
            }
        )

    def test_01_product_price_and_date_constraints(self):
        today = fields.Date.today()
        with self.assertRaises(ValidationError):
            self.Product.create(
                {
                    "name": "Invalid Price Range Product",
                    "b2b_price_min": 500000,
                    "b2b_price_max": 100000,
                }
            )
        with self.assertRaises(ValidationError):
            self.Product.create(
                {
                    "name": "Invalid Dates Product",
                    "b2b_date_published": today,
                    "b2b_date_expiry": today - datetime.timedelta(days=2),
                }
            )

    def test_02_partner_founded_year_and_rate_constraints(self):
        with self.assertRaises(ValidationError):
            self.Partner.create(
                {
                    "name": "Bad Year Co",
                    "is_b2b_company": True,
                    "b2b_founded_year": 1700,
                }
            )
        with self.assertRaises(ValidationError):
            self.Partner.create(
                {
                    "name": "Bad Rate Co",
                    "is_b2b_company": True,
                    "b2b_response_rate": 150.0,
                }
            )

    def test_03_buy_request_sequences_and_constraints(self):
        today = fields.Date.today()
        req = self.BuyRequest.create(
            {
                "name": "Need 5 CNC Lathes",
                "buyer_partner_id": self.company.id,
                "quantity_needed": 5,
                "date_published": today,
                "date_expiry": today + datetime.timedelta(days=10),
                "is_published": True,
                "state": "open",
            }
        )
        self.assertTrue(req.code.startswith("RFQ-"))
        self.assertTrue(req._is_accepting_offers())

        with self.assertRaises(ValidationError):
            self.BuyRequest.create(
                {
                    "name": "Zero Qty Request",
                    "quantity_needed": 0,
                }
            )

    def test_04_inquiry_requires_contact_and_public_acl_blocked(self):
        with self.assertRaises(ValidationError):
            self.Inquiry.create(
                {
                    "inquiry_type": "consult",
                    "contact_name": "Missing Contact Info",
                }
            )

        inq = self.Inquiry.create(
            {
                "inquiry_type": "company_quote",
                "contact_name": "Nguyen Van A",
                "email": "a@example.com",
                "target_partner_id": self.company.id,
            }
        )
        self.assertTrue(inq.name.startswith("INQ-"))

        with self.assertRaises(AccessError):
            self.Inquiry.with_user(self.public_user).search([])

        with self.assertRaises(AccessError):
            self.BuyOffer.with_user(self.public_user).search([])
