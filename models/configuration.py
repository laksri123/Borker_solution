
# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import fields, models, api, _



class PropertyAmenity(models.Model):
    _name = 'property.amenity'
    _description = 'Property Amenity'
    name = fields.Char(required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

class PropertyView(models.Model):
    _name = 'property.view'
    _description = 'Property Views'
    name = fields.Char(required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

class PropertyCommunity(models.Model):
    _name = 'property.community'
    _description = 'Property Community'
    name = fields.Char(required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

class PropertyBedroomType(models.Model):
    _name = 'property.bedroom_type'
    _description = 'Bedroom Type'
    name = fields.Char(required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

class PropertyLifestyle(models.Model):
    _name = 'property.lifestyle'
    _description = 'Lifestyle Preferences'
    name = fields.Char(required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

class PurposeBuying(models.Model):
    _name = 'purpose.buying'
    _description = 'Purpose of Buying'
    name = fields.Char(required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

class LanguageConf(models.Model):
    _name = 'language.conf'
    _description = 'Language Configuration'
    name = fields.Char(required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

class ParkingType(models.Model):
    _name = 'parking.type'
    _description = 'Parking Type'

    name = fields.Char(string="Name", required=True)
    description = fields.Char(string="Description", required=True)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )
    
class ExternalPortal(models.Model):
    _name = 'external.portal'
    _description = 'Portal Type'
    
    name = fields.Char(string="Portal Name")
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

