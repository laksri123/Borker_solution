# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import fields, models, api, _


class LeadDocumentsConfig(models.Model):
    _name = 'lead.documents'
    _description = 'Lead Document Configuration'

    name = fields.Char(string="Document Name", required=True)
    related_enquiry = fields.Selection([('enquiry', 'Enquiry'), ('listing', 'Listing'),], string="Lead Type", default="listing")
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )


class LeadDocumentAttachment(models.Model):
    _name = 'lead.documents.attachment'
    _description = 'Lead Document Attachment'
    
    
    
    name = fields.Char(
        string='Form ID',
        copy=False,
        readonly=True,
        default=lambda self: _('New')
    )
    lead_id = fields.Many2one('crm.lead', string="Lead", ondelete="cascade")
    lead_document_id = fields.Many2one('lead.documents', string="Document Name")
    file = fields.Binary(string='File', attachment=True)
    filename = fields.Char(string="Filename")
    is_contract_document = fields.Boolean(string="Is Contract Document")
    contract_start_date = fields.Date(string="Contract Start Date")
    contract_end_date = fields.Date(string="Contract End Date")
    notes = fields.Html(string="Notes")
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )
    
    # creating the sequence
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('lead.document.attachment.sequence') or _('New')
        return super().create(vals_list)
