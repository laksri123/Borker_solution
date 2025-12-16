# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import models, fields,api

class CrmStage(models.Model):
    _inherit = 'crm.stage'

    lead_type = fields.Selection(
        selection=[
            ('listing', 'Listing Only'),
            ('enquiry', 'Enquiry Only'),
            ('both', 'Both Listing and Enquiry')
        ],
        string="Visible For",
        default='both',
        required=True,
    )
    
    company_ids = fields.Many2many(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

