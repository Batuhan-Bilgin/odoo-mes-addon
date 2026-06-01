from odoo.tests import TransactionCase, tagged
from psycopg2 import IntegrityError
from odoo.tools import mute_logger


@tagged('mes', 'mes_mold')
class TestMesMold(TransactionCase):

    def setUp(self):
        super().setUp()
        self.uom_unit = self.env.ref('uom.product_uom_unit')
        self.product = self.env['mes.product'].create({
            'name': 'Test Ürün',
            'code': 'P-001',
            'uom_id': self.uom_unit.id,
        })
        self.mold = self.env['mes.mold'].create({
            'name': 'Test Kalıp',
            'code': 'M-001',
            'product_id': self.product.id,
            'cavity_count': 4,
        })

    def test_create_mold(self):
        self.assertEqual(self.mold.name, 'Test Kalıp')
        self.assertEqual(self.mold.state, 'active')
        self.assertEqual(self.mold.cavity_count, 4)

    def test_default_state_is_active(self):
        self.assertEqual(self.mold.state, 'active')

    def test_mold_code_unique(self):
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(IntegrityError):
                self.env['mes.mold'].create({
                    'name': 'Başka Kalıp',
                    'code': 'M-001',
                    'product_id': self.product.id,
                })

    def test_cavity_count_must_be_positive(self):
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(IntegrityError):
                self.env['mes.mold'].create({
                    'name': 'Geçersiz Kalıp',
                    'code': 'M-999',
                    'product_id': self.product.id,
                    'cavity_count': 0,
                })

    def test_action_set_maintenance(self):
        self.mold.action_set_maintenance()
        self.assertEqual(self.mold.state, 'maintenance')

    def test_action_set_active_from_maintenance(self):
        self.mold.action_set_maintenance()
        self.mold.action_set_active()
        self.assertEqual(self.mold.state, 'active')

    def test_action_set_scrapped(self):
        self.mold.action_set_scrapped()
        self.assertEqual(self.mold.state, 'scrapped')

    def test_batch_state_change(self):
        mold2 = self.env['mes.mold'].create({
            'name': 'Kalıp 2',
            'code': 'M-002',
            'product_id': self.product.id,
        })
        molds = self.mold | mold2
        molds.action_set_maintenance()
        self.assertTrue(all(m.state == 'maintenance' for m in molds))

    def test_shot_count_default_zero(self):
        self.assertEqual(self.mold.shot_count, 0)
