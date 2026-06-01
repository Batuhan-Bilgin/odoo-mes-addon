from odoo.tests import TransactionCase, tagged
from psycopg2 import IntegrityError
from odoo.tools import mute_logger


@tagged('mes', 'mes_fault')
class TestMesFaultDefinition(TransactionCase):

    def setUp(self):
        super().setUp()
        self.fault = self.env['mes.fault.definition'].create({
            'name': 'Hidrolik Kaçak',
            'code': 'F-001',
            'category': 'hydraulic',
            'severity': 'high',
        })

    def test_create_fault(self):
        self.assertEqual(self.fault.name, 'Hidrolik Kaçak')
        self.assertEqual(self.fault.category, 'hydraulic')
        self.assertEqual(self.fault.severity, 'high')
        self.assertTrue(self.fault.active)

    def test_default_category_is_mechanical(self):
        fault = self.env['mes.fault.definition'].create({
            'name': 'Genel Arıza',
            'code': 'F-002',
        })
        self.assertEqual(fault.category, 'mechanical')

    def test_default_severity_is_medium(self):
        fault = self.env['mes.fault.definition'].create({
            'name': 'Genel Arıza',
            'code': 'F-003',
        })
        self.assertEqual(fault.severity, 'medium')

    def test_code_unique(self):
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(IntegrityError):
                self.env['mes.fault.definition'].create({
                    'name': 'Başka Arıza',
                    'code': 'F-001',
                })

    def test_corrective_action_optional(self):
        self.assertFalse(self.fault.corrective_action)
        self.fault.corrective_action = 'Hidrolik sistemi kontrol et.'
        self.assertEqual(self.fault.corrective_action, 'Hidrolik sistemi kontrol et.')

    def test_all_categories_valid(self):
        categories = ['mechanical', 'electrical', 'hydraulic', 'pneumatic', 'software', 'other']
        for i, cat in enumerate(categories):
            fault = self.env['mes.fault.definition'].create({
                'name': f'Arıza {cat}',
                'code': f'F-CAT-{i}',
                'category': cat,
            })
            self.assertEqual(fault.category, cat)

    def test_all_severities_valid(self):
        severities = ['low', 'medium', 'high', 'critical']
        for i, sev in enumerate(severities):
            fault = self.env['mes.fault.definition'].create({
                'name': f'Arıza {sev}',
                'code': f'F-SEV-{i}',
                'severity': sev,
            })
            self.assertEqual(fault.severity, sev)
