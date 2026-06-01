from odoo import models, fields, api
from odoo.exceptions import ValidationError


class MesProduct(models.Model):
    _name = 'mes.product'
    _description = 'MES Ürün'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(string='Ürün Adı', required=True, tracking=True)
    code = fields.Char(string='Ürün Kodu', required=True, copy=False, tracking=True)
    product_tmpl_id = fields.Many2one(
        'product.template',
        string='Odoo Ürünü',
        ondelete='restrict',
    )
    uom_id = fields.Many2one(
        'uom.uom',
        string='Birim',
        required=True,
        default=lambda self: self.env.ref('uom.product_uom_unit'),
    )
    description = fields.Text(string='Açıklama')
    active = fields.Boolean(string='Aktif', default=True)
    mold_ids = fields.One2many('mes.mold', 'product_id', string='Kalıplar')
    mold_count = fields.Integer(string='Kalıp Sayısı', compute='_compute_mold_count')

    _sql_constraints = [
        ('code_uniq', 'UNIQUE(code)', 'Ürün kodu benzersiz olmalıdır!'),
    ]

    @api.depends('mold_ids')
    def _compute_mold_count(self):
        for rec in self:
            rec.mold_count = len(rec.mold_ids)

    def action_view_molds(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Kalıplar',
            'res_model': 'mes.mold',
            'view_mode': 'list,form',
            'domain': [('product_id', '=', self.id)],
            'context': {'default_product_id': self.id},
        }
