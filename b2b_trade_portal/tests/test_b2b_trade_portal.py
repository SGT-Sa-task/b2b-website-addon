import os
import re

from odoo import Command, fields
from odoo.exceptions import AccessError, ValidationError
from odoo.modules.module import get_module_path
from odoo.tests import Form, TransactionCase, tagged


@tagged('post_install', '-at_install', 'b2b_trade_portal')
class TestB2BTradePortal(TransactionCase):
    """Black-box acceptance & regression tests for b2b_trade_portal (Phase 1)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.IrModelData = cls.env['ir.model.data'].sudo()
        cls.Partner = cls.env['res.partner']
        cls.ProductTemplate = cls.env['product.template']
        cls.PublicCategory = cls.env['product.public.category']
        cls.ProductTag = cls.env['product.tag']

    def _get_module_records(self, model_name):
        """Return recordset of all records in `model_name` registered by b2b_trade_portal."""
        imd_records = self.IrModelData.search([
            ('module', '=', 'b2b_trade_portal'),
            ('model', '=', model_name),
        ])
        return self.env[model_name].browse(imd_records.mapped('res_id')).exists()

    def _create_test_user(self, login, group_xmlids):
        group_ids = [self.env.ref(xmlid).id for xmlid in group_xmlids]
        return self.env['res.users'].with_context(no_reset_password=True).create({
            'name': login,
            'login': login,
            'email': '%s@example.com' % login,
            'group_ids': [Command.set(group_ids)],
        })

    # -------------------------------------------------------------------------
    # 1. Model fields & behaviors
    # -------------------------------------------------------------------------

    def test_01_res_partner_fields_and_behaviors(self):
        """Verify res.partner B2B fields, onchange, year constraint, count, and smart button action."""
        expected_fields = (
            'is_b2b_company',
            'b2b_cover_image',
            'image_1920',
            'b2b_industry',
            'b2b_founded_year',
            'b2b_company_size',
            'b2b_intro_html',
            'b2b_product_ids',
            'b2b_product_count',
        )
        for field_name in expected_fields:
            self.assertIn(
                field_name,
                self.Partner._fields,
                f"Missing expected field '{field_name}' on res.partner",
            )

        current_year = fields.Date.context_today(self.Partner).year

        # Test _onchange_is_b2b_company via Form and direct .new() call
        with Form(self.Partner) as partner_form:
            partner_form.name = 'Test Onchange Partner'
            partner_form.company_type = 'person'
            self.assertFalse(partner_form.is_company)
            partner_form.is_b2b_company = True
            self.assertTrue(partner_form.is_company)
            self.assertEqual(partner_form.company_type, 'company')

        transient_partner = self.Partner.new({
            'name': 'Transient Partner',
            'is_company': False,
            'company_type': 'person',
        })
        transient_partner.is_b2b_company = True
        transient_partner._onchange_is_b2b_company()
        self.assertTrue(transient_partner.is_company)
        self.assertEqual(transient_partner.company_type, 'company')

        # Create valid B2B company
        company = self.Partner.create({
            'name': 'B2B Test Company',
            'is_b2b_company': True,
            'is_company': True,
            'company_type': 'company',
            'b2b_industry': 'Logistics & Export',
            'b2b_founded_year': 1800,
            'b2b_company_size': '51_200',
            'b2b_intro_html': '<p>Giới thiệu công ty kiểm thử.</p>',
        })
        self.assertEqual(company.b2b_product_count, 0)

        # Boundary valid years: current_year and 0/False (unset)
        company.write({'b2b_founded_year': current_year})
        self.assertEqual(company.b2b_founded_year, current_year)
        company.write({'b2b_founded_year': 0})
        self.assertEqual(company.b2b_founded_year, 0)

        # Invalid founded years (< 1800 or > current_year) must raise ValidationError
        with self.assertRaises(ValidationError):
            company.write({'b2b_founded_year': 1799})
        with self.assertRaises(ValidationError):
            company.write({'b2b_founded_year': current_year + 1})
        with self.assertRaises(ValidationError):
            self.Partner.create({
                'name': 'Invalid Year Co',
                'is_b2b_company': True,
                'b2b_founded_year': 1750,
            })

        # Link products and verify b2b_product_ids, b2b_product_count, and action_view_b2b_products
        p1 = self.ProductTemplate.create({
            'name': 'B2B Test Sell Post',
            'trade_type': 'sell',
            'company_partner_id': company.id,
        })
        p2 = self.ProductTemplate.create({
            'name': 'B2B Test Buy Post',
            'trade_type': 'buy',
            'company_partner_id': company.id,
        })
        self.env.invalidate_all()
        self.assertEqual(company.b2b_product_count, 2)
        self.assertEqual(set(company.b2b_product_ids.ids), {p1.id, p2.id})

        action = company.action_view_b2b_products()
        self.assertEqual(action.get('type'), 'ir.actions.act_window')
        self.assertEqual(action.get('res_model'), 'product.template')
        view_mode = action.get('view_mode', '')
        self.assertIn('list', view_mode)
        self.assertNotIn('tree', view_mode)
        self.assertIn(('company_partner_id', '=', company.id), action.get('domain', []))
        ctx = action.get('context', {})
        self.assertEqual(ctx.get('default_company_partner_id'), company.id)
        self.assertEqual(ctx.get('default_trade_type'), 'sell')

    def test_02_product_template_fields_and_behaviors(self):
        """Verify product.template B2B fields, view_count constraint, and stock quantity fields."""
        expected_fields = (
            'trade_type',
            'company_partner_id',
            'post_source',
            'view_count',
            'badge_label',
            'supply_capacity',
            'origin_country_id',
            'custom_detail_html',
            'public_categ_ids',
            'product_tag_ids',
            'b2b_qty_available',
            'b2b_free_qty',
            'qty_available',
        )
        for field_name in expected_fields:
            self.assertIn(
                field_name,
                self.ProductTemplate._fields,
                f"Missing expected field '{field_name}' on product.template",
            )

        self.assertTrue(self.ProductTemplate._fields['b2b_qty_available'].readonly)
        self.assertTrue(self.ProductTemplate._fields['b2b_free_qty'].readonly)

        # Standard non-B2B product keeps trade_type empty by default
        plain_product = self.ProductTemplate.create({'name': 'Standard Non-B2B Product'})
        self.assertFalse(plain_product.trade_type)
        self.assertEqual(plain_product.post_source, 'system')
        self.assertEqual(plain_product.view_count, 0)

        company = self.Partner.create({
            'name': 'Supplier Test Co',
            'is_b2b_company': True,
            'is_company': True,
            'company_type': 'company',
        })
        category = self.PublicCategory.create({'name': 'Test B2B Category'})
        tag = self.ProductTag.create({'name': 'Test B2B Tag'})
        vn_country = self.env.ref('base.vn')

        product = self.ProductTemplate.create({
            'name': 'Storable B2B Sell Item',
            'type': 'consu',
            'is_storable': True,
            'trade_type': 'sell',
            'company_partner_id': company.id,
            'post_source': 'member',
            'view_count': 10,
            'badge_label': 'B/L',
            'supply_capacity': '100 tấn/tháng',
            'origin_country_id': vn_country.id,
            'custom_detail_html': '<h3>1. Mô tả tổng quan</h3><p>Test</p>',
            'public_categ_ids': [Command.set([category.id])],
            'product_tag_ids': [Command.set([tag.id])],
        })
        self.assertEqual(product.view_count, 10)
        self.assertEqual(product.badge_label, 'B/L')

        # Negative view_count must raise ValidationError
        with self.assertRaises(ValidationError):
            product.write({'view_count': -1})
        with self.assertRaises(ValidationError):
            self.ProductTemplate.create({
                'name': 'Negative View Count Product',
                'trade_type': 'buy',
                'view_count': -5,
            })

        product.write({'view_count': 0})
        self.assertEqual(product.view_count, 0)

        transport_product = self.ProductTemplate.create({
            'name': 'B2B Test Transport Service',
            'type': 'service',
            'trade_type': 'transport',
            'company_partner_id': company.id,
        })
        self.assertEqual(transport_product.trade_type, 'transport')

        # Stock integration: b2b_qty_available and b2b_free_qty reflect stock.quant quantities
        warehouse = self.env['stock.warehouse'].search(
            [('company_id', '=', self.env.company.id)], limit=1
        )
        self.assertTrue(warehouse, "Expected a default stock.warehouse in test environment")
        self.env['stock.quant'].with_context(inventory_mode=True).create({
            'product_id': product.product_variant_id.id,
            'location_id': warehouse.lot_stock_id.id,
            'inventory_quantity': 42.0,
        }).action_apply_inventory()

        self.env.invalidate_all()
        self.assertAlmostEqual(product.qty_available, 42.0)
        self.assertAlmostEqual(product.b2b_qty_available, 42.0)
        self.assertAlmostEqual(product.b2b_free_qty, 42.0)

    # -------------------------------------------------------------------------
    # 2. Seed data assertions
    # -------------------------------------------------------------------------

    def test_03_seed_data_completeness(self):
        """Verify all seeded categories, tags, companies, products, stock, and HTML blocks."""
        # 5 product.public.category records with image_1920 populated
        categories = self._get_module_records('product.public.category')
        self.assertEqual(len(categories), 5, "Expected exactly 5 seeded B2B categories")
        for category in categories:
            self.assertTrue(
                bool(category.image_1920),
                f"Seeded category '{category.name}' is missing image_1920",
            )

        # 3 product.tag records (*Đơn hàng lớn*, *Đơn hàng nhỏ*, *Đơn hàng gấp*)
        tags = self._get_module_records('product.tag')
        self.assertGreaterEqual(len(tags), 3, "Expected at least 3 seeded quick-filter tags")
        expected_tag_names = {'Đơn hàng lớn', 'Đơn hàng nhỏ', 'Đơn hàng gấp'}
        self.assertTrue(
            expected_tag_names.issubset(set(tags.mapped('name'))),
            f"Missing expected quick-filter tags in {tags.mapped('name')}",
        )

        # 4 B2B res.partner companies
        companies = self._get_module_records('res.partner')
        self.assertEqual(len(companies), 4, "Expected exactly 4 seeded B2B companies")
        for company in companies:
            self.assertTrue(company.is_b2b_company, f"Company '{company.name}' must have is_b2b_company=True")
            self.assertTrue(company.is_company, f"Company '{company.name}' must have is_company=True")
            self.assertTrue(bool(company.image_1920), f"Company '{company.name}' is missing image_1920")
            self.assertTrue(bool(company.b2b_cover_image), f"Company '{company.name}' is missing b2b_cover_image")
            self.assertTrue(
                bool(company.b2b_intro_html and company.b2b_intro_html.strip()),
                f"Company '{company.name}' is missing non-empty b2b_intro_html",
            )

        # >= 16 B2B product.template records (6 sell, 6 buy, 4 transport), >= 4 per company
        products = self._get_module_records('product.template')
        self.assertGreaterEqual(len(products), 16, "Expected at least 16 seeded B2B products")

        sell_products = products.filtered(lambda p: p.trade_type == 'sell')
        buy_products = products.filtered(lambda p: p.trade_type == 'buy')
        transport_products = products.filtered(lambda p: p.trade_type == 'transport')
        self.assertGreaterEqual(len(sell_products), 6, "Expected at least 6 'sell' seeded products")
        self.assertGreaterEqual(len(buy_products), 6, "Expected at least 6 'buy' seeded products")
        self.assertGreaterEqual(len(transport_products), 4, "Expected at least 4 'transport' seeded products")
        self.assertEqual(len(sell_products), len(buy_products), "Seeded sell/buy products must be evenly split")

        for company in companies:
            company_products = products.filtered(lambda p: p.company_partner_id == company)
            self.assertGreaterEqual(
                len(company_products),
                4,
                f"Company '{company.name}' must have at least 4 seeded B2B products",
            )

        # B/L badges present on multiple records
        bl_products = products.filtered(lambda p: p.badge_label == 'B/L')
        self.assertGreaterEqual(len(bl_products), 2, "Expected multiple seeded products with 'B/L' badge")

        # >= 4 sell storable products with qty_available > 0, b2b_qty_available > 0, b2b_free_qty > 0
        stocked_sell_products = sell_products.filtered(
            lambda p: (
                p.is_storable
                and p.qty_available > 0
                and p.b2b_qty_available > 0
                and p.b2b_free_qty > 0
            )
        )
        self.assertGreaterEqual(
            len(stocked_sell_products),
            4,
            "Expected at least 4 seeded storable 'sell' products with positive stock quantities",
        )

        # All seeded products must have 4 required B2B blocks, <table, and brand-kit image path
        for product in products:
            self.assertTrue(bool(product.image_1920), f"Product '{product.name}' is missing image_1920")
            self.assertTrue(bool(product.public_categ_ids), f"Product '{product.name}' is missing public_categ_ids")
            self.assertTrue(bool(product.product_tag_ids), f"Product '{product.name}' is missing product_tag_ids")
            self.assertTrue(bool(product.origin_country_id), f"Product '{product.name}' is missing origin_country_id")
            self.assertTrue(bool(product.supply_capacity), f"Product '{product.name}' is missing supply_capacity")

            html = product.custom_detail_html or ''
            self.assertIn('Mô tả tổng quan', html, f"Product '{product.name}' missing block 1 in custom_detail_html")
            self.assertIn('Thông số quy cách', html, f"Product '{product.name}' missing block 2 in custom_detail_html")
            self.assertIn('Năng lực cung ứng', html, f"Product '{product.name}' missing block 3 in custom_detail_html")
            self.assertIn('Ghi chú hình ảnh lô hàng', html, f"Product '{product.name}' missing block 4 in custom_detail_html")
            self.assertIn('<table', html.lower(), f"Product '{product.name}' missing <table> in custom_detail_html")
            self.assertIn(
                '/b2b_trade_portal/static/src/img/',
                html,
                f"Product '{product.name}' missing brand-kit static image reference in custom_detail_html",
            )

    # -------------------------------------------------------------------------
    # 3. View & Phase 1 boundary checks
    # -------------------------------------------------------------------------

    def test_04_views_actions_and_phase1_boundaries(self):
        """Verify Odoo 19 <list> view compliance, view compilation, and strict Phase 1 boundaries."""
        views = self._get_module_records('ir.ui.view')
        self.assertTrue(views, "Expected ir.ui.view records owned by b2b_trade_portal")
        self.assertTrue(views.filtered(lambda v: v.model == 'res.partner'), "Missing res.partner views")
        self.assertTrue(views.filtered(lambda v: v.model == 'product.template'), "Missing product.template views")

        for view in views:
            self.assertNotEqual(view.type, 'tree', f"View '{view.name}' must not use legacy type 'tree'")
            self.assertNotEqual(view.type, 'qweb', f"Phase 1 must not define QWeb view '{view.name}'")
            arch_lower = (view.arch_db or '').lower()
            self.assertIsNone(
                re.search(r'<tree[\s>]', arch_lower),
                f"View '{view.name}' arch_db contains forbidden <tree> tag",
            )
            target_view_id = view.inherit_id.id if view.inherit_id else view.id
            compiled = self.env[view.model].get_view(view_id=target_view_id, view_type=view.type)
            self.assertIn('arch', compiled)

        actions = self._get_module_records('ir.actions.act_window')
        self.assertTrue(actions, "Expected ir.actions.act_window records owned by b2b_trade_portal")
        for action in actions:
            view_mode = action.view_mode or ''
            self.assertNotIn('tree', view_mode, f"Action '{action.name}' uses forbidden 'tree' in view_mode")
            self.assertIn('list', view_mode, f"Action '{action.name}' must include 'list' in view_mode")

        # Zero website.page records owned by b2b_trade_portal
        website_pages = self._get_module_records('website.page')
        self.assertFalse(website_pages, "Phase 1 must have zero website.page records")

        # Filesystem Phase 1 boundary & static asset checks
        module_path = get_module_path('b2b_trade_portal')
        self.assertTrue(module_path and os.path.isdir(module_path))
        self.assertFalse(
            os.path.exists(os.path.join(module_path, 'controllers')),
            "Phase 1 must not contain a controllers/ directory",
        )
        self.assertTrue(
            os.path.isfile(os.path.join(module_path, 'static', 'description', 'icon.png')),
            "Missing module icon static/description/icon.png",
        )
        self.assertTrue(
            os.path.isdir(os.path.join(module_path, 'static', 'src', 'img', 'imagery')),
            "Missing static/src/img/imagery directory",
        )
        self.assertTrue(
            os.path.isdir(os.path.join(module_path, 'static', 'src', 'img', 'logos')),
            "Missing static/src/img/logos directory",
        )

        for root, _dirs, files in os.walk(module_path):
            for filename in files:
                if filename.endswith('.xml'):
                    filepath = os.path.join(root, filename)
                    with open(filepath, encoding='utf-8') as xml_file:
                        content = xml_file.read().lower()
                    self.assertIsNone(
                        re.search(r'<tree[\s>]', content),
                        f"XML file '{filepath}' contains forbidden <tree> tag",
                    )
                    self.assertIsNone(
                        re.search(r'<template[\s>]', content),
                        f"XML file '{filepath}' contains forbidden frontend <template> tag in Phase 1",
                    )

    # -------------------------------------------------------------------------
    # 4. Security & non-stock AccessError regression test
    # -------------------------------------------------------------------------

    def test_05_security_and_non_stock_access_regression(self):
        """Verify ACL least-privilege and no AccessError for non-stock B2B users."""
        b2b_user = self._create_test_user(
            'b2b_trade_user_test',
            ['base.group_user', 'b2b_trade_portal.group_b2b_trade_user'],
        )
        b2b_manager = self._create_test_user(
            'b2b_trade_manager_test',
            ['base.group_user', 'b2b_trade_portal.group_b2b_trade_manager'],
        )
        portal_user = self._create_test_user(
            'b2b_portal_user_test',
            ['base.group_portal'],
        )
        public_user = self.env.ref('base.public_user')

        # Confirm group boundaries
        self.assertTrue(b2b_user.has_group('b2b_trade_portal.group_b2b_trade_user'))
        self.assertFalse(b2b_user.has_group('b2b_trade_portal.group_b2b_trade_manager'))
        self.assertFalse(b2b_user.has_group('stock.group_stock_user'))

        self.assertTrue(b2b_manager.has_group('b2b_trade_portal.group_b2b_trade_manager'))
        self.assertTrue(b2b_manager.has_group('b2b_trade_portal.group_b2b_trade_user'))
        self.assertFalse(b2b_manager.has_group('website.group_website_designer'))
        self.assertFalse(b2b_manager.has_group('sales_team.group_sale_manager'))

        seeded_company = self._get_module_records('res.partner')[:1]
        seeded_product = self._get_module_records('product.template').filtered(
            lambda p: p.trade_type == 'sell' and p.is_storable
        )[:1]
        seeded_category = self._get_module_records('product.public.category')[:1]
        seeded_tag = self._get_module_records('product.tag')[:1]

        self.assertTrue(seeded_company and seeded_product and seeded_category and seeded_tag)

        # Non-stock B2B user MUST be able to read partners, products (incl. b2b_qty_available, b2b_free_qty),
        # and render views without raising AccessError
        partner_data = seeded_company.with_user(b2b_user).read([
            'name', 'is_b2b_company', 'b2b_industry', 'b2b_founded_year',
            'b2b_company_size', 'b2b_intro_html', 'b2b_product_count',
        ])
        self.assertTrue(partner_data)

        product_data = seeded_product.with_user(b2b_user).read([
            'name', 'trade_type', 'company_partner_id', 'post_source',
            'view_count', 'badge_label', 'supply_capacity', 'origin_country_id',
            'custom_detail_html', 'public_categ_ids', 'product_tag_ids',
            'b2b_qty_available', 'b2b_free_qty',
        ])
        self.assertTrue(product_data)

        partner_list_view = self.env.ref('b2b_trade_portal.b2b_partner_list_view')
        partner_form_view = self.env.ref('base.view_partner_form')
        product_list_view = self.env.ref('b2b_trade_portal.b2b_product_template_list_view')
        product_form_view = self.env.ref('product.product_template_only_form_view')

        self.Partner.with_user(b2b_user).get_view(view_id=partner_list_view.id, view_type='list')
        self.Partner.with_user(b2b_user).get_view(view_id=partner_form_view.id, view_type='form')
        self.ProductTemplate.with_user(b2b_user).get_view(view_id=product_list_view.id, view_type='list')
        self.ProductTemplate.with_user(b2b_user).get_view(view_id=product_form_view.id, view_type='form')

        # group_b2b_trade_user MUST NOT have write/create/unlink on B2B models
        for model_env, record, create_vals, write_vals in (
            (self.Partner, seeded_company, {'name': 'Forbidden Partner', 'is_b2b_company': True}, {'b2b_industry': 'X'}),
            (self.ProductTemplate, seeded_product, {'name': 'Forbidden Product', 'trade_type': 'sell'}, {'badge_label': 'X'}),
            (self.PublicCategory, seeded_category, {'name': 'Forbidden Category'}, {'name': 'X'}),
            (self.ProductTag, seeded_tag, {'name': 'Forbidden Tag'}, {'name': 'X'}),
        ):
            with self.assertRaises(AccessError):
                model_env.with_user(b2b_user).create(create_vals)
            with self.assertRaises(AccessError):
                record.with_user(b2b_user).write(write_vals)
            with self.assertRaises(AccessError):
                record.with_user(b2b_user).unlink()

        # group_b2b_trade_manager CAN create/write B2B partners and create/write/unlink products/categories/tags
        mgr_partner = self.Partner.with_user(b2b_manager).create({
            'name': 'Manager Created B2B Co',
            'is_b2b_company': True,
            'is_company': True,
            'company_type': 'company',
            'b2b_founded_year': 2020,
        })
        mgr_partner.with_user(b2b_manager).write({'b2b_industry': 'Updated Industry'})
        self.assertEqual(mgr_partner.b2b_industry, 'Updated Industry')

        mgr_cat = self.PublicCategory.with_user(b2b_manager).create({'name': 'Manager B2B Category'})
        mgr_cat.with_user(b2b_manager).write({'name': 'Manager B2B Category Updated'})
        mgr_tag = self.ProductTag.with_user(b2b_manager).create({'name': 'Manager B2B Tag'})
        mgr_tag.with_user(b2b_manager).write({'name': 'Manager B2B Tag Updated'})
        mgr_prod = self.ProductTemplate.with_user(b2b_manager).create({
            'name': 'Manager Created B2B Post',
            'trade_type': 'buy',
            'company_partner_id': mgr_partner.id,
            'public_categ_ids': [Command.set([mgr_cat.id])],
            'product_tag_ids': [Command.set([mgr_tag.id])],
        })
        mgr_prod.with_user(b2b_manager).write({'supply_capacity': '20 tấn/tháng'})
        self.assertEqual(mgr_prod.supply_capacity, '20 tấn/tháng')

        mgr_prod.with_user(b2b_manager).unlink()
        mgr_tag.with_user(b2b_manager).unlink()
        mgr_cat.with_user(b2b_manager).unlink()

        # base.group_portal & base.group_public MUST NOT have write/create/unlink access
        for restricted_user in (portal_user, public_user):
            for model_env, record, create_vals, write_vals in (
                (self.Partner, seeded_company, {'name': 'Denied Partner'}, {'name': 'Denied'}),
                (self.ProductTemplate, seeded_product, {'name': 'Denied Product'}, {'name': 'Denied'}),
                (self.PublicCategory, seeded_category, {'name': 'Denied Cat'}, {'name': 'Denied'}),
                (self.ProductTag, seeded_tag, {'name': 'Denied Tag'}, {'name': 'Denied'}),
            ):
                with self.assertRaises(AccessError):
                    model_env.with_user(restricted_user).create(create_vals)
                with self.assertRaises(AccessError):
                    record.with_user(restricted_user).write(write_vals)
                with self.assertRaises(AccessError):
                    record.with_user(restricted_user).unlink()
