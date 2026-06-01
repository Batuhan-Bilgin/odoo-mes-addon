from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MesMold(models.Model):
    _name = 'mes.mold'
    _description = 'Kalıp'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(string='Kalıp Adı', required=True, tracking=True)
    code = fields.Char(string='Kalıp Kodu', required=True, copy=False, tracking=True)
    product_id = fields.Many2one(
        'mes.product',
        string='Ürün',
        required=True,
        ondelete='restrict',
        tracking=True,
    )
    cavity_count = fields.Integer(string='Göz Sayısı', default=1, tracking=True)
    state = fields.Selection([
        ('active', 'Aktif'),
        ('maintenance', 'Bakımda'),
        ('passive', 'Pasif'),
        ('scrapped', 'Hurdaya Ayrıldı'),
    ], string='Durum', default='active', tracking=True)
    shot_count = fields.Integer(string='Atış Sayısı', default=0, tracking=True)
    max_shot_count = fields.Integer(string='Maksimum Atış Sayısı')
    last_maintenance_date = fields.Date(string='Son Bakım Tarihi', tracking=True)
    next_maintenance_date = fields.Date(string='Sonraki Bakım Tarihi', tracking=True)
    location = fields.Char(string='Konum')
    description = fields.Text(string='Açıklama')
    active = fields.Boolean(string='Aktif', default=True)

    _sql_constraints = [
        ('code_uniq', 'UNIQUE(code)', 'Kalıp kodu benzersiz olmalıdır!'),
        ('cavity_count_positive', 'CHECK(cavity_count > 0)', 'Göz sayısı 0\'dan büyük olmalıdır!'),
    ]

    def action_set_maintenance(self):
        self.write({'state': 'maintenance'})

    def action_set_active(self):
        self.write({'state': 'active'})

    def action_set_scrapped(self):
        self.write({'state': 'scrapped'})
