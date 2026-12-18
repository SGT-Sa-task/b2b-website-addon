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
class TestB2BHomepage(HttpCase):
    """HTTP and API integration tests for the modular B2B Homepage."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Category = cls.env["b2b.category"]
        cls.Product = cls.env["product.template"]
        cls.Banner = cls.env["b2b.promo.banner"]
        cls.Keyword = cls.env["b2b.search.keyword"]

        cls.home_cat = cls.Category.create(
            {
                "name": "Test Industrial Pumps",
                "b2b_show_on_home": True,
                "b2b_icon_class": "fa-cogs",
            }
        )
        cls.hidden_cat = cls.Category.create(
            {
                "name": "Test Hidden Category",
                "b2b_show_on_home": False,
            }
        )

        cls.trending_prod = cls.Product.create(
            {
                "name": "Test Trending Pump",
                "default_code": "TP-100",
                "list_price": 1200.0,
                "sale_ok": True,
                "is_published": True,
                "b2b_highlight_group": "trending",
                "b2b_spec_summary": "Stainless Steel, 10 bar",
            }
        )
        cls.offer_prod = cls.Product.create(
            {
                "name": "Test Best Offer Valve",
                "list_price": 450.0,
                "sale_ok": True,
                "is_published": True,
                "b2b_highlight_group": "best_offer",
                "b2b_discount_percent": 20,
            }
        )
        cls.new_prod = cls.Product.create(
            {
                "name": "Test New Arrival Sensor",
                "sale_ok": True,
                "is_published": True,
                "b2b_highlight_group": "new_arrival",
                "b2b_supplier_name": "Saigon Sensor Co",
            }
        )
        cls.draft_prod = cls.Product.create(
            {
                "name": "Test Unpublished Secret Product",
                "sale_ok": True,
                "is_published": False,
                "b2b_highlight_group": "trending",
            }
        )

        today = fields.Date.today()
        cls.valid_banner = cls.Banner.create(
            {
                "name": "Test Active Promo",
                "image": TINY_PNG,
                "target_url": "/san-pham-can-ban",
                "date_start": today - datetime.timedelta(days=1),
                "date_end": today + datetime.timedelta(days=5),
            }
        )
        cls.expired_banner = cls.Banner.create(
            {
                "name": "Test Expired Promo",
                "image": TINY_PNG,
                "target_url": "/san-pham-can-ban",
                "date_end": today - datetime.timedelta(days=1),
            }
        )
        cls.keyword = cls.Keyword.create({"name": "Test Steel Pipe"})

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

    def test_01_homepage_renders_all_snippets(self):
        """Verify / returns 200 OK and renders all 5 modular B2B snippets."""
        res = self.url_open("/")
        self.assertEqual(res.status_code, 200)
        html = res.text
        for snippet_cls in (
            "s_b2b_hero_search",
            "s_b2b_category_grid",
            "s_b2b_product_showcase",
            "s_b2b_highlight_groups",
            "s_b2b_promo_carousel",
        ):
            self.assertIn(snippet_cls, html)

    def test_02_hero_and_categories_api(self):
        """Verify hero and category endpoints only expose home-flagged categories."""
        hero = self._call_json("/b2b/api/homepage/hero")
        cat_names = [c["name"] for c in hero.get("categories", [])]
        kw_names = [k["name"] for k in hero.get("keywords", [])]
        self.assertIn(self.home_cat.name, cat_names)
        self.assertNotIn(self.hidden_cat.name, cat_names)
        self.assertIn(self.keyword.name, kw_names)

        cats = self._call_json("/b2b/api/homepage/categories")
        grid_names = [c["name"] for c in cats.get("categories", [])]
        self.assertIn(self.home_cat.name, grid_names)
        self.assertNotIn(self.hidden_cat.name, grid_names)

    def test_03_products_and_highlights_hide_unpublished(self):
        """Verify public product and highlight APIs never leak unpublished items."""
        products = self._call_json("/b2b/api/homepage/products", {"limit": 50})
        names = [p["name"] for p in products.get("products", [])]
        featured_names = [p["name"] for p in products.get("featured_products", [])]
        self.assertIn(self.trending_prod.name, names)
        self.assertNotIn(self.draft_prod.name, names)
        self.assertNotIn(self.draft_prod.name, featured_names)

        highlights = self._call_json("/b2b/api/homepage/highlights", {"per_group": 20})
        groups = highlights.get("groups", {})
        trending_names = [p["name"] for p in groups.get("trending", [])]
        offer_names = [p["name"] for p in groups.get("best_offer", [])]
        new_names = [p["name"] for p in groups.get("new_arrival", [])]

        self.assertIn(self.trending_prod.name, trending_names)
        self.assertNotIn(self.draft_prod.name, trending_names)
        self.assertIn(self.offer_prod.name, offer_names)
        self.assertIn(self.new_prod.name, new_names)

    def test_04_promotions_filter_expired_banners(self):
        """Verify promotions API excludes expired banners."""
        promos = self._call_json("/b2b/api/homepage/promotions", {"limit": 20})
        banner_names = [b["name"] for b in promos.get("banners", [])]
        self.assertIn(self.valid_banner.name, banner_names)
        self.assertNotIn(self.expired_banner.name, banner_names)
