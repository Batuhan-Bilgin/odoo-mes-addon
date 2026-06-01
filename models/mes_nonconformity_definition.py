from odoo import models, fields


class MesNonconformityDefinition(models.Model):
    _name = 'mes.nonconformity.definition'
    _description = 'Uygunsuzluk Tanımı'
    _inherit = ['mail.thread']
    _order = 'sequence, name'

    name = fields.Char(string='Uygunsuzluk Adı', required=True, tracking=True)
    code = fields.Char(string='Uygunsuzluk Kodu', required=True, copy=False)
    sequence = fields.Integer(string='Sıra', default=10)
    category = fields.Selection([
        ('dimensional', 'Boyutsal'),
        ('visual', 'Görsel'),
        ('functional', 'Fonksiyonel'),
        ('material', 'Malzeme'),
        ('packaging', 'Ambalaj'),
        ('other', 'Diğer'),
    ], string='Kategori', required=True, default='visual', tracking=True)
    severity = fields.Selection([
        ('minor', 'Minör'),
        ('major', 'Majör'),
        ('critical', 'Kritik'),
    ], string='Ciddiyet', default='minor', tracking=True)
    disposition = fields.Selection([
        ('scrap', 'Hurda'),
        ('rework', 'Yeniden İşlem'),
        ('use_as_is', 'Aynen Kullan'),
        ('return', 'İade'),
    ], string='Karar', tracking=True)
    description = fields.Text(string='Açıklama')
    active = fields.Boolean(string='Aktif', default=True)

    _sql_constraints = [
        ('code_uniq', 'UNIQUE(code)', 'Uygunsuzluk kodu benzersiz olmalıdır!'),
    ]
