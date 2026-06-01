from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError
from psycopg2 import IntegrityError
from odoo.tools import mute_logger


@tagged('mes', 'mes_product')
class TestMesProduct(TransactionCase):

    def setUp(self):
        super().setUp()
        self.uom_unit = self.env.ref('uom.product_uom_unit')
        self.product = self.env['mes.product'].create({
            'name': 'Test Ürün',
            'code': 'TST-001',
            'uom_id': self.uom_unit.id,
        })

    def test_create_product(self):
        self.assertEqual(self.product.name, 'Test Ürün')
        self.assertEqual(self.product.code, 'TST-001')
        self.assertTrue(self.product.active)

    def test_product_code_unique(self):
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(IntegrityError):
                self.env['mes.product'].create({
                    'name': 'Başka Ürün',
                    'code': 'TST-001',
                    'uom_id': self.uom_unit.id,
                })

    def test_mold_count_zero_initially(self):
        self.assertEqual(self.product.mold_count, 0)

    def test_mold_count_increments(self):
        self.env['mes.mold'].create({
            'name': 'Kalıp 1',
            'code': 'KLP-001',
            'product_id': self.product.id,
        })
        self.env['mes.mold'].create({
            'name': 'Kalıp 2',
            'code': 'KLP-002',
            'product_id': self.product.id,
        })
        self.assertEqual(self.product.mold_count, 2)

    def test_action_view_molds_returns_window_action(self):
        action = self.product.action_view_molds()
        self.assertEqual(action['type'], 'ir.actions.act_window')
        self.assertEqual(action['res_model'], 'mes.mold')
        self.assertIn(('product_id', '=', self.product.id), action['domain'])

    def test_archive_product(self):
        self.product.active = False
        self.assertFalse(self.product.active)

    def test_product_with_odoo_product_link(self):
        odoo_product = self.env['product.template'].create({'name': 'Odoo Ürün'})
        self.product.product_tmpl_id = odoo_product
        self.assertEqual(self.product.product_tmpl_id, odoo_product)
