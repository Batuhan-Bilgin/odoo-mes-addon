from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError


class MesOperatorOrder(models.Model):
    _name = 'mes.operator.order'
    _description = 'Operatör Emri'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name desc'

    name = fields.Char(
        string='Emir No',
        required=True,
        copy=False,
        readonly=True,
        default='Yeni',
        tracking=True,
    )
    product_id = fields.Many2one(
        'mes.product',
        string='Ürün',
        required=True,
        ondelete='restrict',
        tracking=True,
    )
    mold_id = fields.Many2one(
        'mes.mold',
        string='Kalıp',
        ondelete='restrict',
        tracking=True,
        domain="[('product_id', '=', product_id), ('state', '=', 'active')]",
    )
    operator_id = fields.Many2one(
        'res.users',
        string='Operatör',
        required=True,
        default=lambda self: self.env.user,
        tracking=True,
    )
    workcenter = fields.Char(string='İş Merkezi', tracking=True)
    planned_qty = fields.Float(string='Planlanan Miktar', required=True, default=0.0, tracking=True)
    produced_qty = fields.Float(string='Üretilen Miktar', default=0.0, tracking=True)
    scrap_qty = fields.Float(string='Hurda Miktarı', default=0.0, tracking=True)
    uom_id = fields.Many2one(
        'uom.uom',
        string='Birim',
        related='product_id.uom_id',
        store=True,
    )
    scheduled_date = fields.Datetime(string='Planlanan Tarih', required=True, tracking=True)
    start_date = fields.Datetime(string='Başlangıç Tarihi', tracking=True)
    end_date = fields.Datetime(string='Bitiş Tarihi', tracking=True)
    state = fields.Selection([
        ('draft', 'Taslak'),
        ('confirmed', 'Onaylandı'),
        ('in_progress', 'Devam Ediyor'),
        ('done', 'Tamamlandı'),
        ('cancelled', 'İptal'),
    ], string='Durum', default='draft', tracking=True)
    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Yüksek'),
        ('2', 'Acil'),
    ], string='Öncelik', default='0', tracking=True)
    note = fields.Text(string='Notlar')

    downtime_ids = fields.One2many(
        'mes.operator.order.downtime',
        'order_id',
        string='Duruşlar',
    )
    nonconformity_ids = fields.One2many(
        'mes.operator.order.nonconformity',
        'order_id',
        string='Uygunsuzluklar',
    )

    total_downtime = fields.Float(
        string='Toplam Duruş (dk)',
        compute='_compute_totals',
        store=True,
    )
    efficiency = fields.Float(
        string='Verimlilik (%)',
        compute='_compute_totals',
        store=True,
    )

    @api.depends('downtime_ids.duration', 'produced_qty', 'planned_qty')
    def _compute_totals(self):
        for rec in self:
            rec.total_downtime = sum(rec.downtime_ids.mapped('duration'))
            rec.efficiency = (rec.produced_qty / rec.planned_qty * 100) if rec.planned_qty > 0 else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Yeni') == 'Yeni':
                vals['name'] = self.env['ir.sequence'].next_by_code('mes.operator.order') or 'Yeni'
        return super().create(vals_list)

    def action_confirm(self):
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Sadece taslak emirler onaylanabilir.')
        self.write({'state': 'confirmed'})

    def action_start(self):
        for rec in self:
            if rec.state != 'confirmed':
                raise UserError('Sadece onaylanmış emirler başlatılabilir.')
        self.write({'state': 'in_progress', 'start_date': fields.Datetime.now()})

    def action_done(self):
        for rec in self:
            if rec.state != 'in_progress':
                raise UserError('Sadece devam eden emirler tamamlanabilir.')
        self.write({'state': 'done', 'end_date': fields.Datetime.now()})

    def action_cancel(self):
        for rec in self:
            if rec.state == 'done':
                raise UserError('Tamamlanmış emirler iptal edilemez.')
        self.write({'state': 'cancelled'})

    def action_reset_draft(self):
        self.write({'state': 'draft', 'start_date': False, 'end_date': False})

    @api.constrains('planned_qty')
    def _check_planned_qty(self):
        for rec in self:
            if rec.planned_qty <= 0:
                raise ValidationError('Planlanan miktar 0\'dan büyük olmalıdır!')


class MesOperatorOrderDowntime(models.Model):
    _name = 'mes.operator.order.downtime'
    _description = 'Emir Duruş Kaydı'

    order_id = fields.Many2one('mes.operator.order', string='Emir', required=True, ondelete='cascade')
    downtime_definition_id = fields.Many2one(
        'mes.downtime.definition',
        string='Duruş Tipi',
        required=True,
        ondelete='restrict',
    )
    start_time = fields.Datetime(string='Başlangıç', required=True)
    end_time = fields.Datetime(string='Bitiş')
    duration = fields.Float(string='Süre (dk)', compute='_compute_duration', store=True)
    note = fields.Char(string='Not')

    @api.depends('start_time', 'end_time')
    def _compute_duration(self):
        for rec in self:
            if rec.start_time and rec.end_time:
                delta = rec.end_time - rec.start_time
                rec.duration = delta.total_seconds() / 60.0
            else:
                rec.duration = 0.0


class MesOperatorOrderNonconformity(models.Model):
    _name = 'mes.operator.order.nonconformity'
    _description = 'Emir Uygunsuzluk Kaydı'

    order_id = fields.Many2one('mes.operator.order', string='Emir', required=True, ondelete='cascade')
    nonconformity_definition_id = fields.Many2one(
        'mes.nonconformity.definition',
        string='Uygunsuzluk Tipi',
        required=True,
        ondelete='restrict',
    )
    qty = fields.Float(string='Miktar', required=True, default=1.0)
    note = fields.Char(string='Not')
