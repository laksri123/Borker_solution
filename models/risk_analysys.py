# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################

from odoo import fields, models, api, _

class RiskAnalysis(models.Model):
    _name = 'risk.analysis'
    _description = 'KYC Risk Analysis'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'
    _order = 'create_date desc'
    
    name = fields.Char(
        string='Reference', 
        required=True, 
        copy=False, 
        readonly=True, 
        default=lambda self: _('New')
    )
    
    # For Linking 
    lead_id = fields.Many2one('crm.lead', string="Lead", ondelete="cascade")
    analyst_id = fields.Many2one('res.users', string="Analyst", default=lambda self: self.env.user)
    


    # --- Risk Factor Questions ---
    is_non_resident = fields.Boolean(string="Non-Resident?")
    is_pep = fields.Boolean(string="Politically Exposed Person or Related?")
    has_adverse_media = fields.Boolean(string="Negative News / Adverse Media?")
    is_from_high_risk_country = fields.Boolean(string="Customer belongs to a High-Risk Country?")
    transaction_involves_high_risk_country = fields.Boolean(string="Transaction involves a High-Risk Country?")
    is_large_cash_transaction = fields.Boolean(string="Cash Transaction > AED 55,000?")
    involves_virtual_assets = fields.Boolean(string="Payment involves Virtual Assets or Crypto?")
    involves_third_party = fields.Boolean(string="Third party or Power of Attorney involved?")
    is_large_transaction_value = fields.Boolean(string="Total Transaction value > AED 5M?")
    is_non_face_to_face = fields.Boolean(string="Customer acquired through a non-face-to-face channel?")
    involves_dual_use_goods = fields.Boolean(string="Involves Dual-Use goods or Proliferation Financing?")
    has_sanctions_risk = fields.Boolean(string="Sanctions Risk?")

    # --- Assessment Results ---
    approval_date = fields.Date(string="Approval Date")
    screening_result = fields.Selection([
        ('clear', 'Clear'),
        ('not_clear', 'Not Clear'),
        ('pending', 'Pending Review'),
    ], string="Screening Check Result")
    
    remark = fields.Text(string="Remark")

    risk_level = fields.Selection([
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
    ], string="Risk Level", compute='_compute_risk_level', store=True, readonly=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )
    
    # Computing the Risk Level On The Basis Of Record
    @api.depends(
        'is_non_resident', 'is_pep', 'has_adverse_media', 'is_from_high_risk_country',
        'transaction_involves_high_risk_country', 'is_large_cash_transaction',
        'involves_virtual_assets', 'involves_third_party', 'is_large_transaction_value',
        'is_non_face_to_face', 'involves_dual_use_goods', 'has_sanctions_risk'
    )
    def _compute_risk_level(self):
        """Calculates the risk level based on a simple scoring system."""
        for record in self:
            score = 0
            risk_factors = [
                record.is_non_resident, record.is_pep, record.has_adverse_media,
                record.is_from_high_risk_country, record.transaction_involves_high_risk_country,
                record.is_large_cash_transaction, record.involves_virtual_assets,
                record.involves_third_party, record.is_large_transaction_value,
                record.is_non_face_to_face, record.involves_dual_use_goods,
                record.has_sanctions_risk
            ]
            # Each 'Yes' (True) adds 1 to the score
            score = sum(1 for factor in risk_factors if factor)

            if score >= 5:
                record.risk_level = 'high'
            elif score >= 2:
                record.risk_level = 'medium'
            else:
                record.risk_level = 'low'
    
    
    # Creted The Sequence         
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('risk.id.sequence') or _('New')
        return super().create(vals_list)