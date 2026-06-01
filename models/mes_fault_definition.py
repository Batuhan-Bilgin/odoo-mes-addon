from odoo import models, fields


class MesFaultDefinition(models.Model):
    _name = 'mes.fault.definition'
    _description = 'Arıza Tanımı'
    _inherit = ['mail.thread']
    _order = 'sequence, name'

    name = fields.Char(string='Arıza Adı', required=True, tracking=True)
    code = fields.Char(string='Arıza Kodu', required=True, copy=False)
    sequence = fields.Integer(string='Sıra', default=10)
    category = fields.Selection([
        ('mechanical', 'Mekanik'),
        ('electrical', 'Elektrik'),
        ('hydraulic', 'Hidrolik'),
        ('pneumatic', 'Pnömatik'),
        ('software', 'Yazılım'),
        ('other', 'Diğer'),
    ], string='Kategori', required=True, default='mechanical', tracking=True)
    severity = fields.Selection([
        ('low', 'Düşük'),
        ('medium', 'Orta'),
        ('high', 'Yüksek'),
        ('critical', 'Kritik'),
    ], string='Ciddiyet', default='medium', tracking=True)
    description = fields.Text(string='Açıklama')
    corrective_action = fields.Text(string='Düzeltici Faaliyet')
    active = fields.Boolean(string='Aktif', default=True)

    _sql_constraints = [
        ('code_uniq', 'UNIQUE(code)', 'Arıza kodu benzersiz olmalıdır!'),
    ]
