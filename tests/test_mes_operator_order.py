from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError, UserError
from odoo import fields
from datetime import datetime, timedelta


@tagged('mes', 'mes_order')
class TestMesOperatorOrder(TransactionCase):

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
        })
        self.downtime_def = self.env['mes.downtime.definition'].create({
            'name': 'Arıza Duruşu',
            'code': 'D-001',
            'downtime_type': 'unplanned',
        })
        self.nc_def = self.env['mes.nonconformity.definition'].create({
            'name': 'Boyut Hatası',
            'code': 'NC-001',
            'category': 'dimensional',
        })
        self.order = self.env['mes.operator.order'].create({
            'product_id': self.product.id,
            'mold_id': self.mold.id,
            'planned_qty': 100.0,
            'scheduled_date': datetime.now() + timedelta(hours=1),
        })

    # --- Oluşturma Testleri ---

    def test_create_order(self):
        self.assertEqual(self.order.state, 'draft')
        self.assertEqual(self.order.planned_qty, 100.0)
        self.assertEqual(self.order.produced_qty, 0.0)

    def test_sequence_generated(self):
        self.assertNotEqual(self.order.name, 'Yeni')
        self.assertTrue(self.order.name.startswith('OE/'))

    def test_operator_defaults_to_current_user(self):
        self.assertEqual(self.order.operator_id, self.env.user)

    def test_planned_qty_must_be_positive(self):
        with self.assertRaises(ValidationError):
            self.env['mes.operator.order'].create({
                'product_id': self.product.id,
                'planned_qty': 0,
                'scheduled_date': datetime.now(),
            })

    def test_planned_qty_negative_raises(self):
        with self.assertRaises(ValidationError):
            self.env['mes.operator.order'].create({
                'product_id': self.product.id,
                'planned_qty': -10,
                'scheduled_date': datetime.now(),
            })

    # --- Workflow Testleri ---

    def test_full_workflow(self):
        self.assertEqual(self.order.state, 'draft')

        self.order.action_confirm()
        self.assertEqual(self.order.state, 'confirmed')

        self.order.action_start()
        self.assertEqual(self.order.state, 'in_progress')
        self.assertTrue(self.order.start_date)

        self.order.action_done()
        self.assertEqual(self.order.state, 'done')
        self.assertTrue(self.order.end_date)

    def test_confirm_from_draft_only(self):
        self.order.action_confirm()
        with self.assertRaises(UserError):
            self.order.action_confirm()

    def test_start_from_confirmed_only(self):
        with self.assertRaises(UserError):
            self.order.action_start()

    def test_done_from_in_progress_only(self):
        with self.assertRaises(UserError):
            self.order.action_done()

    def test_cancel_draft_order(self):
        self.order.action_cancel()
        self.assertEqual(self.order.state, 'cancelled')

    def test_cancel_confirmed_order(self):
        self.order.action_confirm()
        self.order.action_cancel()
        self.assertEqual(self.order.state, 'cancelled')

    def test_cannot_cancel_done_order(self):
        self.order.action_confirm()
        self.order.action_start()
        self.order.action_done()
        with self.assertRaises(UserError):
            self.order.action_cancel()

    def test_reset_to_draft_from_confirmed(self):
        self.order.action_confirm()
        self.order.action_reset_draft()
        self.assertEqual(self.order.state, 'draft')
        self.assertFalse(self.order.start_date)

    def test_reset_to_draft_from_cancelled(self):
        self.order.action_cancel()
        self.order.action_reset_draft()
        self.assertEqual(self.order.state, 'draft')

    # --- Hesaplanan Alan Testleri ---

    def test_efficiency_zero_when_no_production(self):
        self.assertEqual(self.order.efficiency, 0.0)

    def test_efficiency_calculation(self):
        self.order.produced_qty = 80.0
        self.order._compute_totals()
        self.assertAlmostEqual(self.order.efficiency, 80.0)

    def test_efficiency_over_100_percent(self):
        self.order.produced_qty = 110.0
        self.order._compute_totals()
        self.assertAlmostEqual(self.order.efficiency, 110.0)

    def test_total_downtime_zero_initially(self):
        self.assertEqual(self.order.total_downtime, 0.0)

    def test_total_downtime_calculated_from_lines(self):
        now = datetime.now()
        self.env['mes.operator.order.downtime'].create({
            'order_id': self.order.id,
            'downtime_definition_id': self.downtime_def.id,
            'start_time': now,
            'end_time': now + timedelta(minutes=30),
        })
        self.env['mes.operator.order.downtime'].create({
            'order_id': self.order.id,
            'downtime_definition_id': self.downtime_def.id,
            'start_time': now + timedelta(hours=1),
            'end_time': now + timedelta(hours=1, minutes=15),
        })
        self.order._compute_totals()
        self.assertAlmostEqual(self.order.total_downtime, 45.0, places=1)

    # --- Duruş Satırı Testleri ---

    def test_downtime_duration_computed(self):
        now = datetime.now()
        line = self.env['mes.operator.order.downtime'].create({
            'order_id': self.order.id,
            'downtime_definition_id': self.downtime_def.id,
            'start_time': now,
            'end_time': now + timedelta(minutes=45),
        })
        self.assertAlmostEqual(line.duration, 45.0, places=1)

    def test_downtime_duration_zero_without_end_time(self):
        now = datetime.now()
        line = self.env['mes.operator.order.downtime'].create({
            'order_id': self.order.id,
            'downtime_definition_id': self.downtime_def.id,
            'start_time': now,
        })
        self.assertEqual(line.duration, 0.0)

    # --- Uygunsuzluk Satırı Testleri ---

    def test_nonconformity_line_created(self):
        self.env['mes.operator.order.nonconformity'].create({
            'order_id': self.order.id,
            'nonconformity_definition_id': self.nc_def.id,
            'qty': 5.0,
        })
        self.assertEqual(len(self.order.nonconformity_ids), 1)
        self.assertEqual(self.order.nonconformity_ids.qty, 5.0)

    def test_multiple_nonconformity_lines(self):
        nc_def2 = self.env['mes.nonconformity.definition'].create({
            'name': 'Renk Hatası',
            'code': 'NC-002',
            'category': 'visual',
        })
        self.env['mes.operator.order.nonconformity'].create({
            'order_id': self.order.id,
            'nonconformity_definition_id': self.nc_def.id,
            'qty': 3.0,
        })
        self.env['mes.operator.order.nonconformity'].create({
            'order_id': self.order.id,
            'nonconformity_definition_id': nc_def2.id,
            'qty': 7.0,
        })
        self.assertEqual(len(self.order.nonconformity_ids), 2)
        total_nc = sum(self.order.nonconformity_ids.mapped('qty'))
        self.assertEqual(total_nc, 10.0)

    # --- Cascade Silme Testleri ---

    def test_downtime_lines_deleted_with_order(self):
        now = datetime.now()
        self.env['mes.operator.order.downtime'].create({
            'order_id': self.order.id,
            'downtime_definition_id': self.downtime_def.id,
            'start_time': now,
            'end_time': now + timedelta(minutes=10),
        })
        order_id = self.order.id
        self.order.unlink()
        lines = self.env['mes.operator.order.downtime'].search([('order_id', '=', order_id)])
        self.assertFalse(lines)
