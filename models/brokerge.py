# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024
#
##############################################################################

from odoo import models, fields, api, _

class BrokerageRecord(models.Model):
    _name = 'brokerage.record'
    _description = 'Brokerage Record'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    # --- Main Fields ---
    name = fields.Char(
        string='Brokerage ID',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New')
    )
    state = fields.Selection(
        selection=[
            ('pending', 'Pending'),
            ('paid', 'Paid'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='pending',
        required=True,
        tracking=True
    )
    deal_id = fields.Many2one('real.estate.deal', string='Deal')
    user_id = fields.Many2one('res.users', string='Owner', default=lambda self: self.env.user)
    company_name = fields.Char(related='user_id.company_id.name', string="Owner", store=True, readonly=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

    opportunity_id = fields.Many2one(
        'crm.lead',
        string='Opportunity',
        domain="[('type', '=', 'opportunity')]",
        required=True
    )

    # --- Dates ---
    due_date = fields.Date(string='Due Date')
    paid_date = fields.Date(string='Paid Date', readonly=True)

    # --- Financials ---
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id,
        readonly=True
    )
    total_brokerage = fields.Monetary(string='Total Brokerage')

    total_brokerage_received = fields.Monetary(
        string='Total Brokerage Received',
        compute='_compute_total_brokerage_received',
        store=True,
        readonly=True
    )

    # ----------------------------------------------------------------------
    # 🚀 INSTALLMENT SCHEMA
    # ----------------------------------------------------------------------
    installment_ids = fields.One2many(
        'brokerage.installment',
        'brokerage_id',
        string="Installments"
    )

    installment_count = fields.Integer(
        compute="_compute_installment_count",
        string="Installment Count"
    )

    @api.depends('installment_ids.amount_received')
    def _compute_total_brokerage_received(self):
        for rec in self:
            rec.total_brokerage_received = sum(rec.installment_ids.mapped('amount_received'))

    @api.depends('installment_ids')
    def _compute_installment_count(self):
        for rec in self:
            rec.installment_count = len(rec.installment_ids)

    # Created the sequence
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to generate a unique sequence ID."""
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('brokerage.record.sequence') or _('New')
        return super().create(vals_list)

    def action_mark_as_paid(self):
        """Marks the record as paid and sets the paid date."""
        self.write({
            'state': 'paid',
            'paid_date': fields.Date.context_today(self)
        })

    def action_cancel(self):
        """Marks the record as cancelled."""
        self.write({'state': 'cancelled'})

    def action_reset_to_pending(self):
        """Resets the record back to the pending state."""
        self.write({
            'state': 'pending',
            'paid_date': False
        })


# ----------------------------------------------------------------------
# 📌 INSTALLMENT MODEL
# ----------------------------------------------------------------------
class BrokerageInstallment(models.Model):
    _name = 'brokerage.installment'
    _description = 'Brokerage Installment'

    brokerage_id = fields.Many2one('brokerage.record', string="Brokerage Record", ondelete="cascade")
    payment_date = fields.Date(string="Payment Date", default = fields.Date.context_today)
    currency_id = fields.Many2one(
        related='brokerage_id.currency_id',
        store=True,
        readonly=True
    )
    amount_received = fields.Monetary(string="Amount Received", default=0.0)
    company_id = fields.Many2one(
        related="brokerage_id.company_id",
        store=True,
        readonly=True
    )


