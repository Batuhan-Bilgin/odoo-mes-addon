from odoo import models, fields


class MesDowntimeDefinition(models.Model):
    _name = 'mes.downtime.definition'
    _description = 'Duruş Tanımı'
    _inherit = ['mail.thread']
    _order = 'sequence, name'

    name = fields.Char(string='Duruş Adı', required=True, tracking=True)
    code = fields.Char(string='Duruş Kodu', required=True, copy=False)
    sequence = fields.Integer(string='Sıra', default=10)
    downtime_type = fields.Selection([
        ('planned', 'Planlı'),
        ('unplanned', 'Plansız'),
        ('quality', 'Kalite'),
        ('changeover', 'Setup/Ayar'),
        ('break', 'Mola'),
        ('other', 'Diğer'),
    ], string='Duruş Tipi', required=True, default='unplanned', tracking=True)
    is_productive = fields.Boolean(
        string='Üretken mi?',
        default=False,
        help='Planlı duruşlar için üretken sayılabilir (vardiya sonu, bakım vb.)',
    )
    description = fields.Text(string='Açıklama')
    active = fields.Boolean(string='Aktif', default=True)

    _sql_constraints = [
        ('code_uniq', 'UNIQUE(code)', 'Duruş kodu benzersiz olmalıdır!'),
    ]
