from odoo.tests import TransactionCase, tagged
from psycopg2 import IntegrityError
from odoo.tools import mute_logger


@tagged('mes', 'mes_downtime')
class TestMesDowntimeDefinition(TransactionCase):

    def setUp(self):
        super().setUp()
        self.downtime = self.env['mes.downtime.definition'].create({
            'name': 'Makine Arızası',
            'code': 'D-001',
            'downtime_type': 'unplanned',
        })

    def test_create_downtime(self):
        self.assertEqual(self.downtime.name, 'Makine Arızası')
        self.assertEqual(self.downtime.downtime_type, 'unplanned')
        self.assertFalse(self.downtime.is_productive)
        self.assertTrue(self.downtime.active)

    def test_planned_downtime_can_be_productive(self):
        planned = self.env['mes.downtime.definition'].create({
            'name': 'Planlı Bakım',
            'code': 'D-002',
            'downtime_type': 'planned',
            'is_productive': True,
        })
        self.assertTrue(planned.is_productive)

    def test_code_unique(self):
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(IntegrityError):
                self.env['mes.downtime.definition'].create({
                    'name': 'Başka Duruş',
                    'code': 'D-001',
                })

    def test_default_type_is_unplanned(self):
        downtime = self.env['mes.downtime.definition'].create({
            'name': 'Varsayılan Duruş',
            'code': 'D-003',
        })
        self.assertEqual(downtime.downtime_type, 'unplanned')

    def test_all_downtime_types_valid(self):
        types = ['planned', 'unplanned', 'quality', 'changeover', 'break', 'other']
        for i, dtype in enumerate(types):
            dt = self.env['mes.downtime.definition'].create({
                'name': f'Duruş {dtype}',
                'code': f'D-T-{i}',
                'downtime_type': dtype,
            })
            self.assertEqual(dt.downtime_type, dtype)
