# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields, api, _

class RealEstateDeal(models.Model):
    _name = 'real.estate.deal'
    _description = 'Real Estate Deal'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    # --- Information ---
    name = fields.Char(string='Deal ID', required=True, copy=False, readonly=True, default=lambda self: _('New'))
    state = fields.Selection(
        selection=[
            ('new', 'New'),
            ('fund_ready', 'Fund Ready'),
            ('noc_applied', 'Noc Applied'),
            ('noc_issued', 'Noc Issued'),
            ('deal_closed', 'Deal Closed'),
        
        ],
        string='Deal Status',
        default='new',
        tracking=True
    )
    listing_opportunity_id = fields.Many2one(
        'crm.lead', 
        string='Listing Opportunity', 
        domain="[('lead_type', '=', 'listing'), ('type', '=', 'opportunity')]"
        )
    enquiry_opportunity_id = fields.Many2one(
        'crm.lead', 
        string='Enquiry Opportunity', 
        domain="[('lead_type', '=', 'enquiry'), ('type', '=', 'opportunity')]"
        )
    
    # 1. Brokerage Smart Button fields
    brokerage_ids = fields.One2many('brokerage.record', 'deal_id', string="Brokerage Records")
    brokerage_count = fields.Integer(compute='_compute_brokerage_count', string="Brokerage Count")

    # 2. Commission Smart Button fields
    commission_ids = fields.One2many('commission.log', 'deal_id', string="Commission Logs")
    commission_count = fields.Integer(compute='_compute_commission_count', string="Commission Count")
    
    offer_id = fields.Many2one('offer.create', string='Offer')
    user_id = fields.Many2one('res.users', string='Owner', default=lambda self: self.env.user)
    submission_date = fields.Date(string='Deal Submission Date', default=fields.Date.context_today)
    move_in_date = fields.Date(related = "enquiry_opportunity_id.moving_in_date",string='Move-In Date')
    currency_id = fields.Many2one('res.currency', related='listing_opportunity_id.company_id.currency_id', store=True)

    # --- Property Information (Related Fields) ---
    # These fields pull data directly from the selected Listing Opportunity.
    property_name = fields.Char(related ="enquiry_opportunity_id.property_id.property_name" ,string='Property Name', store=True, readonly=True)
    project_tower = fields.Char(related = "enquiry_opportunity_id.property_id.property_tower",string='Project Tower', store=True, readonly=True)
    bathrooms = fields.Integer( related = "enquiry_opportunity_id.property_id.bathrooms",string='Number of Bathrooms', store=True, readonly=True)
    bedrooms = fields.Integer(related = "enquiry_opportunity_id.property_id.bedrooms",string='Number of Bedrooms', store=True, readonly=True)
    # transaction_type = fields.Selection(string='Transaction Type', store=True, readonly=True)
    # sales_type = fields.Selection( string='Sales Type', store=True, readonly=True)
    property_type = fields.Selection(related = "enquiry_opportunity_id.property_id.property_type",
                                     string="Property Type",
                                     store=True,)
    source_type = fields.Selection(related = "enquiry_opportunity_id.source_type",
                                   string="Source Type",
                                   store=True,)
    
    address = fields.Text( string='Address', readonly=True)
    # completion_status = fields.Selection( string='Completion Status', store=True, readonly=True)
    expected_completion_date = fields.Date( related = "enquiry_opportunity_id.property_id.possession_date",string='Expected Completion Date', store=True, readonly=True)
    listing_price = fields.Monetary(string='Final Deal Price', store=True, readonly=True)


    # --- Brokerage Information ---
    brokerage_commission_listing_percent = fields.Float(string='Brokerage Commission % (Listing)')
    brokerage_commission_listing_amount = fields.Monetary(string='Brokerage Amount (Listing)', compute='_compute_commission_amounts', store=True)
    brokerage_commission_enquiry_percent = fields.Float(string='Brokerage Commission % (Enquiry)')
    brokerage_commission_enquiry_amount = fields.Monetary(string='Brokerage Amount (Enquiry)', compute='_compute_commission_amounts', store=True)

    # --- Agent Commission Information ---
    agent_commission_listing_percent = fields.Float(string='Agent Commission % (Listing)')
    agent_commission_listing_amount = fields.Monetary(string='Agent Commission (Listing)', compute='_compute_commission_amounts', store=True)
    agent_commission_enquiry_percent = fields.Float(string='Agent Commission % (Enquiry)')
    agent_commission_enquiry_amount = fields.Monetary(string='Agent Commission (Enquiry)', compute='_compute_commission_amounts', store=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )
    
    
    # Creating the sequence
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('real.estate.deal.sequence') or _('New')
        return super().create(vals_list)

    
    #computing the Comission of Agen And Broker
    @api.depends(
        'listing_price',
        'brokerage_commission_listing_percent', 'brokerage_commission_enquiry_percent',
        'agent_commission_listing_percent', 'agent_commission_enquiry_percent'
    )
    def _compute_commission_amounts(self):
        """Calculate all commission amounts based on percentages and listing price."""
        for deal in self:
            price = deal.listing_price
            deal.brokerage_commission_listing_amount = price * (deal.brokerage_commission_listing_percent / 100)
            deal.brokerage_commission_enquiry_amount = price * (deal.brokerage_commission_enquiry_percent / 100)
            deal.agent_commission_listing_amount = deal.brokerage_commission_listing_amount * (deal.agent_commission_listing_percent / 100)
            deal.agent_commission_enquiry_amount = deal.brokerage_commission_enquiry_amount * (deal.agent_commission_enquiry_percent / 100)
    
    
    # Creating The Deal Close Button 
    def acton_deal_close(self):
        """Action to mark the deal as closed. and created the commissionn and brokerage on click of this button and in linked opportunity creating the stage won """
        for record in self:
            record.state = 'deal_closed'
            
        total_brokerage = self.brokerage_commission_listing_amount + self.brokerage_commission_enquiry_amount
        brokerage_obj = self.env['brokerage.record'].create({
            'deal_id': self.id,
            'opportunity_id': self.enquiry_opportunity_id.id,
            'total_brokerage': total_brokerage,
            
        })
        commision_obj = self.env['commission.log'].create({
            'deal_id': self.id,
            'opportunity_id': self.enquiry_opportunity_id.id,
            'sold_amount': total_brokerage,
            'total_commission_amount': self.agent_commission_listing_amount + self.agent_commission_enquiry_amount,
        })
        
        won_stage_id = self.env['crm.stage'].search([('is_won', '=', True)], limit=1)
        if won_stage_id:
            self.enquiry_opportunity_id.stage_id = won_stage_id.id
            self.listing_opportunity_id.stage_id = won_stage_id.id
        return True
    
    
    
    # Brokerage Count
    def _compute_brokerage_count(self):
        for deal in self:
            deal.brokerage_count = len(deal.brokerage_ids)

    # Commision Count 
    def _compute_commission_count(self):
        for deal in self:
            deal.commission_count = len(deal.commission_ids)

    
    # Action To see The Brokerage Link Through Smart Buttons
    def action_view_brokerage(self):
        return {
            'name': _('Brokerage Records'),
            'type': 'ir.actions.act_window',
            'res_model': 'brokerage.record',
            'view_mode': 'list,form',
            'domain': [('deal_id', '=', self.id)],
        }

     # Action to  see the Commision link through smart buttons
    def action_view_commission(self):
        return {
            'name': _('Commission Logs'),
            'type': 'ir.actions.act_window',
            'res_model': 'commission.log',
            'view_mode': 'list,form',
            'domain': [('deal_id', '=', self.id)],
        }
            
            
