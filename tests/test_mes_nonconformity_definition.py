from odoo.tests import TransactionCase, tagged
from psycopg2 import IntegrityError
from odoo.tools import mute_logger


@tagged('mes', 'mes_nonconformity')
class TestMesNonconformityDefinition(TransactionCase):

    def setUp(self):
        super().setUp()
        self.nc = self.env['mes.nonconformity.definition'].create({
            'name': 'Boyut Hatası',
            'code': 'NC-001',
            'category': 'dimensional',
            'severity': 'major',
            'disposition': 'scrap',
        })

    def test_create_nonconformity(self):
        self.assertEqual(self.nc.name, 'Boyut Hatası')
        self.assertEqual(self.nc.category, 'dimensional')
        self.assertEqual(self.nc.severity, 'major')
        self.assertEqual(self.nc.disposition, 'scrap')
        self.assertTrue(self.nc.active)

    def test_default_category_is_visual(self):
        nc = self.env['mes.nonconformity.definition'].create({
            'name': 'Görsel Hata',
            'code': 'NC-002',
        })
        self.assertEqual(nc.category, 'visual')

    def test_default_severity_is_minor(self):
        nc = self.env['mes.nonconformity.definition'].create({
            'name': 'Küçük Hata',
            'code': 'NC-003',
        })
        self.assertEqual(nc.severity, 'minor')

    def test_code_unique(self):
        with mute_logger('odoo.sql_db'):
            with self.assertRaises(IntegrityError):
                self.env['mes.nonconformity.definition'].create({
                    'name': 'Başka Uygunsuzluk',
                    'code': 'NC-001',
                })

    def test_all_categories_valid(self):
        categories = ['dimensional', 'visual', 'functional', 'material', 'packaging', 'other']
        for i, cat in enumerate(categories):
            nc = self.env['mes.nonconformity.definition'].create({
                'name': f'Uygunsuzluk {cat}',
                'code': f'NC-CAT-{i}',
                'category': cat,
            })
            self.assertEqual(nc.category, cat)

    def test_all_dispositions_valid(self):
        dispositions = ['scrap', 'rework', 'use_as_is', 'return']
        for i, disp in enumerate(dispositions):
            nc = self.env['mes.nonconformity.definition'].create({
                'name': f'NC {disp}',
                'code': f'NC-DISP-{i}',
                'disposition': disp,
            })
            self.assertEqual(nc.disposition, disp)

    def test_disposition_optional(self):
        nc = self.env['mes.nonconformity.definition'].create({
            'name': 'Karar Yok',
            'code': 'NC-NONE',
        })
        self.assertFalse(nc.disposition)
