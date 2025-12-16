# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from odoo import models, fields, api, _

class CommissionLog(models.Model):
    _name = 'commission.log'
    _description = 'Agent Commission Log'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    # --- Main Fields ---
    name = fields.Char(
        string='Commission Logs ID',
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
    opportunity_id = fields.Many2one(
        'crm.lead',
        string='Opportunity',
        domain="[('type', '=', 'opportunity')]",
        required=True
    )
    agent_id = fields.Many2one('res.users', string='Agent', default=lambda self: self.env.user)
    deal_id = fields.Many2one('real.estate.deal', string='Deal')


    # --- Dates ---
    due_date = fields.Date(string='Due Date')
    month = fields.Selection(
        selection=[
            ('01', 'January'), ('02', 'February'), ('03', 'March'), ('04', 'April'),
            ('05', 'May'), ('06', 'June'), ('07', 'July'), ('08', 'August'),
            ('09', 'September'), ('10', 'October'), ('11', 'November'), ('12', 'December'),
        ],
        string='Month'
    )
    paid_date = fields.Date(string='Paid Date', readonly=True)

    # --- Financials ---
    currency_id = fields.Many2one(
        'res.currency',
        related='opportunity_id.company_id.currency_id',
        store=True,
        readonly=True
    )
    sold_amount = fields.Monetary(string='Sold Amount')
    total_commission_amount = fields.Monetary(string='Total Commission Amount')
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

  # Creating the sequence 
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to generate a unique sequence ID."""
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('commission.log.sequence') or _('New')
        return super().create(vals_list)

    # --- Button Actions ---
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