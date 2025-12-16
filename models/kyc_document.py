# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields, api,_ # type: ignore
from odoo.exceptions import ValidationError # type: ignore
from dateutil.relativedelta import relativedelta
import re
from datetime import date
from datetime import datetime
import logging

class GovernmentID(models.Model):
    _name = 'government.id'
    _description = 'Government Identification Documents'
    _rec_name = ''
    _inherit = ['mail.thread']


    name = fields.Char(
        string='Reference', 
        required=True, 
        copy=False, 
        readonly=True, 
        default=lambda self: _('New')
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('pending', 'Pending'),
            ('verified', 'Verified'),
            ('rejected', 'Rejected'),
        ],
        string='Status',
        default='draft',
        required=True,
        tracking=True # Logs state changes in the chatter
    )
     # Relationship
    lead_id = fields.Many2one('crm.lead', string='Lead Name')
    company_id = fields.Many2one(
        'res.company', 
        string='Company', 
        default=lambda self: self.env.company.id,
        readonly=True,
        index=True
    )
    
    
    # Main Fields
    id_type = fields.Selection(
        selection=[
            ('passport', 'Passport'),
            ('emirated_id', 'Emirates ID'),
            ('other', 'Other')
        ],
        string='ID Type',
        default='passport',
        required=True
    )
    
    # Common Fields
    issue_date = fields.Date(string='Issue Date')
    expiry_date = fields.Date(string='Expiry Date')
    document_copy = fields.Binary(string='Document Copy' ,store=True)
    filename = fields.Char(string='Filename')

    # Passport Details
    name_as_per_passport=fields.Char(string="Name as per Passport")
    passport_number=fields.Char(string="Passport Number")
    passport_issue_country = fields.Many2one('res.country',string='Issuing Country')
    
    #Emirates ID Details
    name_as_per_emirates_id=fields.Char(string="Name as per Emirates ID")
    emirates_id_number=fields.Char(string="Emirates ID Number")

    #other Id_Number
    other_id_name = fields.Char(string='ID Name')
    other_id_number=fields.Char(string="ID Number") 

    # Computed field for tree view
    display_id_number = fields.Char(string='ID Number', compute='_compute_display_id_number', store=True)
    
 
    @api.depends('id_type', 'passport_number', 'emirates_id_number','other_id_number')
    def _compute_display_id_number(self):
        for record in self:
        
            if record.id_type == 'passport':
                record.display_id_number = record.passport_number
            elif record.id_type == "emirated_id":
                record.display_id_number = record.emirates_id_number
            elif record.id_type == 'other':
                record.display_id_number = record.other_id_number
            else:
                record.display_id_number = False
                
     # --- NEW COMPUTE METHOD for the display_name ---
    @api.depends(
        'id_type', 'name_as_per_passport', 'passport_number',
        'name_as_per_emirates_id', 'emirates_id_number',
        'other_id_name', 'other_id_number'
    )
    def _compute_display_name(self):
        for record in self:
            # Get the human-readable label for the ID type (e.g., 'Passport')
            id_type_label = dict(record._fields['id_type'].selection).get(record.id_type, '')
            name = ''
            
            if record.id_type == 'passport':
                name = record.name_as_per_passport
            elif record.id_type == 'emirated_id':
                name = record.name_as_per_emirates_id
            elif record.id_type == 'other':
                name = record.other_id_name

            # Combine the parts, filtering out any that are empty
            parts = [id_type_label,name]
            record.display_name = ' - '.join(filter(None, parts))
            
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('government.id.sequence') or _('New')
        return super().create(vals_list)
