# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields, api, _
from odoo.exceptions import UserError
import logging
from odoo import _
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

class OfferCreate(models.Model):
    _name = 'offer.create'
    _description = 'Real Estate Offer'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    # --- Sequence and Status Fields ---
    name = fields.Char(
        string='Offer Reference', 
        required=True, 
        copy=False, 
        readonly=True, 
        default=lambda self: _('New')
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('sent', 'Offer Sent'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
            ('deal_created','Deal Created')
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True, 
    )

    # --- Core Offer Fields ---
    opportunity_id = fields.Many2one('crm.lead', string='Buyer', required=True)
    property_id = fields.Many2one('property.property', string='Property')
    seller_id = fields.Many2one('crm.lead', string='Seller', store=True, )
    offer_date = fields.Date(string='Offer Date', default=fields.Date.context_today)
    offer_agreedate = fields.Date(string='Offer Agreement Date')
    offer_enddate = fields.Date(string='Offer Expiry Date')
    kyc_document_uploade= fields.Binary(string='Upload KYC Document')
    # --- Financial Fields ---
    currency_id = fields.Many2one(
        related='opportunity_id.company_id.currency_id', 
        store=True
    )
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )
    offer_amount = fields.Monetary(string='Listing Amount', currency_field="currency_id")
    final_offer_amount = fields.Monetary(string='Final Offer Amount', currency_field="currency_id")
    brokerage_amount = fields.Monetary(string="Brokerage Amount", compute='_compute_all_fees', store=True)
    brokerage_percent = fields.Float(string="Brokerage (%)")
    net_value = fields.Monetary(string="Net Value to Seller", compute='_compute_all_fees', store=True)
    
    # To link Offer With Deal
    deal_ids = fields.One2many('real.estate.deal', 'offer_id', string="Deals")
    deal_count = fields.Integer(compute='_compute_deal_count', string="Deal Count")
    dld_fees_percent = fields.Float(string='DLD Fees (%)', help="DLD Fees Percentage" )
    dld_fees = fields.Monetary(string='DLD Fees' ,currency_field="currency_id" ,compute = "_compute_dld_fees", store=True)
    noc_fees = fields.Monetary(string='NOC Fees' ,currency_field="currency_id") 

    
    deal_type  =  fields.Selection([
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
        ('tenant', 'Tenant'),
    ], string='Deal Type')
    
    notes = fields.Html(string='Notes')
    
    # --- Boolean Flags ---
    is_approved = fields.Boolean(string='Is Approved?')
    kyc_document_uploaded = fields.Boolean(string='KYC Document Uploaded?')
    offer_sent = fields.Boolean(string='Offer Sent?')
    is_deal_created = fields.Boolean(string='Is Deal Created?')
    
   # Creating The Sequence
    @api.model_create_multi
    def create(self, vals_list):
        """Override create to generate sequence number."""
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('offer.create.sequence') or _('New')
            
        return super().create(vals_list)

    # --- Button Actions for Status Bar ---
    def action_send_offer(self):
        self.write({'state': 'sent'})

    def action_approve_offer(self):
        for rec in self:
            # Update related seller record
            if rec.seller_id:
                rec.seller_id.brokerage_amount = rec.brokerage_amount
                print("DEBUG: Updated seller lead brokerage_amount for", rec.seller_id.id) 

            # Update related opportunity record
            if rec.opportunity_id:
                rec.opportunity_id.brokerage_amount = rec.brokerage_amount 
                print("DEBUG: Updated opportunity brokerage_amount for", rec.opportunity_id.id)

            # You can also update offer status, date, etc.
            rec.state = 'approved'



    def action_reject_offer(self):
        self.write({'state': 'rejected'})
        
        
    # Computing The Deal count      
    def _compute_deal_count(self):
        for offer in self:
            offer.deal_count = len(offer.deal_ids)

    def action_view_deals(self):
        self.ensure_one()
        return {
            'name': _('Deals'),
            'type': 'ir.actions.act_window',
            'res_model': 'real.estate.deal',
            'view_mode': 'list,form',
            'domain': [('id', 'in', self.deal_ids.ids)],
        }


    # Computing The Net Value On The Basis Of brokerage Percentage
    @api.depends('final_offer_amount','offer_amount','brokerage_percent')
    def _compute_all_fees(self):
        """
        Calculates DLD fees, Brokerage Amount, and the final Net Value in one method
        based on the final offer amount.
        """
        for offer in self:
            price = offer.final_offer_amount or offer.offer_amount or 0.0
            
            # 2. Calculate Brokerage Amount
            brokerage_amount = price * (offer.brokerage_percent / 100)
            offer.brokerage_amount = brokerage_amount
            
            # 3. Calculate Net Value
            offer.net_value = price - brokerage_amount

    # createing the record back In Opportunty stage to offer  
    def write(self, vals):
        """
        Overrides the write method to update the opportunity stage when an offer is approved.
        """
        # First, perform the standard write operation
        res = super(OfferCreate, self).write(vals)

        # Check if the 'state' was changed to 'approved' in this update
        if 'state' in vals and vals['state'] == 'approved':
            # Find the "Offer Accepted" stage in the CRM stages
            offer_accepted_stage = self.env['crm.stage'].search([
                ('name', '=', 'Conveyancing')
                
            ], limit=1)
            
            # If the stage exists, update the linked opportunities
            if offer_accepted_stage:
                for offer in self:
                    # Ensure the offer has a linked opportunity
                    if offer.opportunity_id:
                        offer.opportunity_id.stage_id = offer_accepted_stage.id
                        offer.seller_id.stage_id = offer_accepted_stage.id
            else:
                # Optional: Raise an error if the stage isn't found to alert admins
                raise UserError(_("The 'Conveyancing' stage could not be found. Please create it in the CRM configuration."))
        
        return res
        
    # Created the Action To View Opportunity In Smart Buttons
    def action_view_opportunity(self):
        """
        This function is called when the 'Opportunity' smart button is clicked.
        It returns an action that displays the related opportunity.
        """
        self.ensure_one()
        return {
            'name': _('Opportunity'),
            'type': 'ir.actions.act_window',
            'res_model': 'crm.lead',
            'view_mode': 'form',
            'res_id': self.opportunity_id.id,
            'target': 'current',
        }
    
    
    # Creating the DLD fees According to dld_feed_percentage 
    @api.depends('offer_amount','final_offer_amount', 'dld_fees_percent')
    def _compute_dld_fees(self):
        """ 
           Ths Function Is Created For the Auto Fill The dld fees according to the dld_fees_percent and final offer amount  if exist and not then we use offer amount
        """
        for record in self:
            price = record.final_offer_amount or record.offer_amount or 0.0
            if price and record.dld_fees_percent:
                record.dld_fees = (price * record.dld_fees_percent) / 100
            else:
                record.dld_fees = 0.0
                
    # creating the deal on click of deal button and sending the details  
    
    def action_create_deal(self):
        """Button used to create the Deal and send related data to the deal form.
        This version includes detailed debug logging and supports multi-record calls.
        """
        results = []
        for rec in self:
            try:
                _logger.info("DEBUG: action_create_deal called for Offer id=%s", rec.id)
                print("DEBUG: action_create_deal called for Offer id=", rec.id)

                # mark this offer as deal_created
                rec.write({'state': 'deal_created'})
                _logger.info("DEBUG: Offer %s state set to 'deal_created'", rec.id)
                print("DEBUG: Offer", rec.id, "state set to deal_created")

                # prepare values safely
                enquiry_id = rec.opportunity_id.id if rec.opportunity_id else False
                listing_id = rec.seller_id.id if rec.seller_id else False
                listing_price = rec.final_offer_amount if rec.final_offer_amount else rec.offer_amount
                brokerage_listing = rec.seller_id.brokerage_commission if rec.seller_id else 0.0
                brokerage_enquiry = rec.opportunity_id.brokerage_commission if rec.opportunity_id and rec.opportunity_id.brokerage_commission else 0.0
                agent_listing = rec.seller_id.agent_commission if rec.seller_id else 0.0
                agent_enquiry = rec.opportunity_id.agent_commission if rec.opportunity_id and rec.opportunity_id.agent_commission else 0.0

                _logger.debug("DEBUG: Values to create deal: enquiry=%s listing=%s listing_price=%s",
                            enquiry_id, listing_id, listing_price)
                print("DEBUG: Values to create deal:", enquiry_id, listing_id, listing_price)

                deal = self.env['real.estate.deal'].create({
                    'enquiry_opportunity_id': enquiry_id,
                    'listing_opportunity_id': listing_id,
                    'listing_price': listing_price,
                    'offer_id': rec.id,
                    'brokerage_commission_listing_percent': brokerage_listing,
                    'brokerage_commission_enquiry_percent': brokerage_enquiry,
                    'agent_commission_listing_percent': agent_listing,
                    'agent_commission_enquiry_percent': agent_enquiry,
                })

                _logger.info("DEBUG: Deal created with id=%s for offer id=%s", deal.id, rec.id)
                print("DEBUG: Deal created id=", deal.id, "for offer", rec.id)

                # find and set stage
                deal_stage = self.env['crm.stage'].search([('name', '=', 'Deal Created')], limit=1)
                _logger.info("DEBUG: crm.stage search result = %s", bool(deal_stage))
                print("DEBUG: crm.stage found?", bool(deal_stage), " -> ", deal_stage)

                if deal_stage:
                    if rec.opportunity_id:
                        rec.opportunity_id.write({'stage_id': deal_stage.id})
                        _logger.info("DEBUG: Updated opportunity (id=%s) stage to Deal Created", rec.opportunity_id.id)
                        print("DEBUG: Updated opportunity stage for", rec.opportunity_id.id)
                    if rec.seller_id:
                        rec.seller_id.write({'stage_id': deal_stage.id})
                        _logger.info("DEBUG: Updated seller lead (id=%s) stage to Deal Created", rec.seller_id.id)
                        print("DEBUG: Updated seller lead stage for", rec.seller_id.id)
                else:
                    # If you prefer to auto-create the stage, you can create it here.
                    _logger.error("ERROR: CRM Stage 'Deal Created' not found.")
                    print("ERROR: CRM Stage 'Deal Created' not found.")
                    # raise UserError("CRM Stage 'Deal Created' not found. Please create it in CRM settings.")
                    # (raise or not depends on your preference — raise will stop execution)

                # store result to use outside loop (open popup for last created deal)
                results.append(deal.id)

            except Exception as e:
                _logger.exception("EXCEPTION in action_create_deal for offer id=%s: %s", rec.id, e)
                print("EXCEPTION in action_create_deal for offer", rec.id, ":", e)
                # re-raise or continue depending on desired behavior
                raise

        # if you created at least one deal, open the form for the last one
        if results:
            last_deal_id = results[-1]
            return {
                'name': 'Create Deal',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'real.estate.deal',
                'res_id': last_deal_id,
                'target': 'new',
            }
        # fallback (shouldn't normally happen)
        return {'type': 'ir.actions.act_window_close'}