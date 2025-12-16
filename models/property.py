# -- encoding: utf-8 --
##############################################################################
#
#    Cloud Science Labs
#    Copyright (C) 2024 (https://www.cloudsciencelabs.com/)
#
##############################################################################
from odoo import fields, models, api, _
from odoo.exceptions import UserError, ValidationError


class PropertyProperty(models.Model):
    _name = 'property.property'
    _description = 'Real Estate Property'
    _inherit = ['mail.thread']
    _rec_name = ''

    listing_lead_count = fields.Integer(
        string="Listing Leads",
        compute="_compute_listing_lead_count"
    )
    enquiry_lead_count = fields.Integer(
        string="Enquiry Leads",
        compute="_compute_enquiry_lead_count"
    )
    listing_opp_count = fields.Integer(
        string="Listing Leads",
        compute="_compute_listing_opp_count"
    )
    enquiry_opp_count = fields.Integer(
        string="Enquiry Leads",
        compute="_compute_enquiry_opp_count"
    )
    property_image_ids = fields.One2many(
        "property.image", "property_id", string="Property Images"
    )
    property_reference_no = fields.Char(string="Property Reference No.",readonly=True,copy=False,)
    property_name = fields.Char("Property Name", size=80)
    property_type = fields.Selection([('residential', 'Residential'),('commercial', 'Commercial'),('off_plan', 'Off Plan'),], string="Property Type")
    property_sub_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('villa', 'Villa'),
        ('townhouse', 'Townhouse'),
        ('office', 'Office'),
        ('retail', 'Retail'),
        ('plot_land', 'Plot/Land'),
    ], string='Property Sub Type', tracking=True)
    property_category = fields.Selection([
        ('general', 'General Sales'),
        ('odyssey', 'Odyssey Collection'),
        ('exceptional', 'Exceptional Collection'),
        ('heritage', 'Heritage Collection'),
        ('iconic', 'Iconic Collection'),
        ('institutional', 'Institutional Collection')
    ], string="Property Category", default='general', tracking=True)
    community = fields.Many2one('property.community',"Community")
    community_1 = fields.Many2one('property.community',"Community #1")
    community_2 = fields.Many2one('property.community',"Community #2")
    community_3 = fields.Many2one('property.community',"Community #3")
    community_4 = fields.Many2one('property.community',"Community #4")
    community_5 = fields.Many2one('property.community',"Community #5")
    sub_community = fields.Many2one('property.community',"Sub Community")
    property_group = fields.Char("Property Group")
    property_tower = fields.Char("Property/Tower")
    unit_number = fields.Char("Unit Number", size=10)
    shared = fields.Boolean(string="Shared", help="Indicates if property is shared or private.")

    # Basic address & geo
    street_number = fields.Char("Street Number")
    street_name = fields.Char("Street Name")
    city = fields.Char("City")
    state = fields.Char("State/Province")
    country = fields.Many2one("res.country", string="Country")
    postal_code = fields.Char("Postal Code")
    full_address = fields.Char("Full Address", compute="_compute_full_address", store=True)
    latitude = fields.Float("Latitude")
    longitude = fields.Float("Longitude")

    # Size / pricing
    built_up_area = fields.Float("Built-Up Area")
    starting_price = fields.Monetary("Starting price", currency_field="currency_id")
    max_price = fields.Monetary("Max. Price", currency_field="currency_id")
    min_price = fields.Monetary("Min. Price", currency_field="currency_id")
    transaction_value = fields.Monetary("Transaction Value", currency_field="currency_id")
    escrow_details = fields.Text("Escrow Details")
    procedure_type = fields.Selection([
        ('sale', 'Sale'),
        ('lease_to_own', 'Lease to Own Registration'),
        ('development', 'Development Registration')
    ], string="Procedure Type")

    # currency_id = fields.Many2one('res.currency', string="Currency", default=lambda self: self.env.ref('base.USD').id)
    currency_id = fields.Many2one(
    'res.currency', 
    string="Currency",
    # default function ko company ki currency return karne ke liye update karein
    default=lambda self: self.env.company.currency_id.id
)
    company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company,
        required=True
    )

    # Rooms & counts
    bedrooms = fields.Integer("No. of Bedrooms")
    bathrooms = fields.Integer(string="No. of Bathrooms")
    lounges = fields.Integer("No. of Lounges")
    dining_rooms = fields.Integer("No. of Dining Rooms")
    kitchens = fields.Integer("No. of Kitchen")
    store_room = fields.Integer("No. of Store Room")
    domestic_accommodation = fields.Integer(string="Domestic Accommodation", help="Maid’s or domestic helper’s room count.")
    laundry = fields.Integer("No. of Laundry")
    study = fields.Integer("No. of Study")
    security = fields.Integer("Security Count", help="Security facilities or staff count.")
    carports = fields.Integer("No. of Carports")
    garages = fields.Integer("No. of Garages")
    parking = fields.Integer("No. of Parking spaces")
    parking_type_ids = fields.Many2many("parking.type", string="Parking Type")
    patios = fields.Integer("No. of Patio")
    pools = fields.Integer("No. of Pool")
    reception = fields.Integer("No. of Reception")
    rooms = fields.Integer("Total Rooms", compute='_compute_rooms', store = True ,help="Total rooms in the property.")
    balcony = fields.Integer("No. of Balcony")

    # Amenities & views
    amenities = fields.Many2many('property.amenity', string="Amenities")
    views = fields.Many2many('property.view', string="Views")
    pets_allowed = fields.Boolean("Pets Allowed?")

    # Furnish & completion
    furnished_condition = fields.Selection(
        [('fully', 'Fully Furnished'), ('semi', 'Semi Furnished'), ('none', 'Unfurnished')],
        string="Furnished Condition")
    property_stage = fields.Selection([
        ('new', 'New'),
        ('verification', 'Verification Pending'),
        ('photoshoot_req', 'Photoshoot Required'),
        ('photoshoot_done', 'Photoshoot Completed'),
        ('published', 'Published'),
        ('negotiation', 'Under Negotiation'),
        ('reserved', 'Reserved'),
        ('sold', 'Sold'),
        ('rented', 'Rented'),
        ('inactive', 'Inactive'),
        ('archived', 'Archived')
    ], string="Property Stage", default='new', tracking=True)
    building_age = fields.Selection([
        ('new', 'New'),
        ('1_5', '1-5 years'),
        ('6_10', '6-10 years'),
        ('11_20', '11-20 years'),
        ('20_plus', '20+ years'),
    ], string="Building Age", default='new', tracking=True)
    build_up_area = fields.Float(string="Built-Up Area")
    builtup_area_unit = fields.Selection([
        ('sqft', 'Square Feet (sq. ft)'),
        ('sqm', 'Square Meters (sq. m)'),
        ('sqyd', 'Square Yards (sq. yd)'),
        ('acre', 'Acres'),
        ('hectare', 'Hectares'),
    ], string="Built Up Area Unit")
    completion_date = fields.Date("Completion Date")
    completion_status = fields.Selection([('completed', 'Completed'), ('off_plan', 'Off Plan')], string="Completion Status", default='completed')
    launch_date = fields.Date("Launch Date")
    possession_date = fields.Date("Possession Date")
    year_built = fields.Date("Year Built")

    # ---- Compliance / Permits ----
    rera_registered = fields.Boolean("RERA Registered")
    rera_reg_no = fields.Char("RERA Registration Number")
    trakheesi_no = fields.Char("Trakheesi Permit No.")
    title_deed_no = fields.Char("Title Deed No.")
    old_crm_property_permit = fields.Char("Old CRM: Property Permit")

    # ---- Floor / Building Details ----
    no_of_floors = fields.Integer("No. Of Floors")
    floors = fields.Char("Floors")  # e.g., Ground+12
    floor_height = fields.Selection([
        ('low', 'Low-rise'),
        ('mid', 'Mid-rise'),
        ('high', 'High-rise')
    ], string="Floor Height")
    floor_plan_urls = fields.Text("Floor Plan URLs")

    # ---- External Portals ----
    external_portal_status = fields.Selection([
        ('draft', 'Draft'),
        ('live', 'Live'),
        ('updated', 'Updated'),
        ('sold', 'Sold'),
        ('failed', 'Failed')
    ], string="External Portal Status")
    external_portals = fields.Many2many('external.portal',string="External Portals")
    external_portal_ref_id = fields.Char("External Portal Reference ID", size=255)
    external_portal_last_synced = fields.Datetime("External Portal Last Synced")
    external_portal_error_msg = fields.Text("External Portal Error Message")

    # ---- Location / Landmarks ----
    nearest_landmark = fields.Char("Nearest Landmark")
    nearest_mall = fields.Char("Nearest Mall")
    nearest_metro = fields.Char("Nearest Metro")
    proximity = fields.Selection([
        ('near_metro', 'Near Metro'),
        ('near_school', 'Near School'),
    ], string="Proximity")
    description_sale = fields.Text("Property Description for Sales",
                                   help="Description used in sales documents and listings.")

    
    def action_print_property_brochure(self):
        """Generate the Property Brochure PDF"""
        return self.env.ref('real_estate_broker_solutions.action_report_property_brochure').report_action(self)


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('property_reference_no', 'New') == 'New':
                vals['property_reference_no'] = self.env['ir.sequence'].next_by_code('property.no') or '/'
        return super(PropertyProperty, self).create(vals)

    def _compute_listing_lead_count(self):
        for rec in self:
            rec.listing_lead_count = self.env['crm.lead'].search_count([
                ('property_id', '=', rec.id),
                ('lead_type', '=', 'listing'),
                ('type','=','lead')
            ])

    def _compute_enquiry_lead_count(self):
    
        for rec in self:
            rec.enquiry_lead_count = self.env['crm.lead'].search_count([
                ('property_id', '=', rec.id),
                ('lead_type', '=', 'enquiry'),
                ('type' ,'=', 'lead'),
            ])
            
    
    def _compute_listing_opp_count(self):
        for rec in self:
            rec.listing_opp_count = self.env['crm.lead'].search_count([
                ('property_id', '=', rec.id),
                ('lead_type', '=', 'listing'),
                ('type','=','opportunity')
            ])

    def _compute_enquiry_opp_count(self):
  
        for rec in self:
            rec.enquiry_opp_count = self.env['crm.lead'].search_count([
                ('property_id', '=', rec.id),
                ('lead_type', '=', 'enquiry'),
                ('type' ,'=', 'opportunity'),
            ])
            
    
    def action_open_listing_leads(self):
        # Ensure this method is called on a single record
        self.ensure_one()

        # CORRECTED: Use .read() instead of ._read()
        action = self.env.ref('crm.crm_lead_all_leads').read()[0]

        # Add your custom domain to filter the records
        action['domain'] = [
            ('property_id', '=', self.id),
            ('lead_type', '=', 'listing'),
            ('type', '=', 'lead')
        ]

        # Add your custom context to set default values
        action['context'] = {
            'default_property_id': self.id,
            'default_lead_type': 'listing',
            'default_type': 'lead'
        }
        
        # Return the modified action
        return action
    
    
    def action_open_enquiry_leads(self):
        # Ensure this method is called on a single record
        self.ensure_one()

        # CORRECTED: Use .read() instead of ._read()
        action = self.env.ref('crm.crm_lead_all_leads').read()[0]

        # Add your custom domain to filter the records
        action['domain'] = [
            ('property_id', '=', self.id),
            ('lead_type', '=', 'enquiry'),
            ('type', '=', 'lead')
        ]

        # Add your custom context to set default values
        action['context'] = {
            'default_property_id': self.id,
            'default_lead_type': 'enquiry',
            'default_type': 'lead'
        }
        
        # Return the modified action
        return action
    
    
    def action_open_listing_opp(self):
        # Ensure this method is called on a single record
        self.ensure_one()

        # CORRECTED: Use .read() instead of ._read()
        action = self.env.ref('crm.crm_lead_action_pipeline').read()[0]

        # Add your custom domain to filter the records
        action['domain'] = [
            ('property_id', '=', self.id),
            ('lead_type', '=', 'listing'),
            ('type', '=', 'opportunity')
        ]

        # Add your custom context to set default values
        action['context'] = {
            'default_property_id': self.id,
            'default_lead_type': 'listing',
            'default_type': 'opportunity'
        }
        
        # Return the modified action
        return action
    
    
    def action_open_enquiry_opp(self):
        # Ensure this method is called on a single record
        self.ensure_one()

        # CORRECTED: Use .read() instead of ._read()
        action = self.env.ref('crm.crm_lead_action_pipeline').read()[0]

        # Add your custom domain to filter the records
        action['domain'] = [
            ('property_id', '=', self.id),
            ('lead_type', '=', 'enquiry'),
            ('type', '=', 'opportunity')
        ]

        # Add your custom context to set default values
        action['context'] = {
            'default_property_id': self.id,
            'default_lead_type': 'enquiry',
            'default_type': 'opportunity'
        }
        
        # Return the modified action
        return action


    @api.depends('street_number', 'street_name', 'city', 'state', 'postal_code', 'country')
    def _compute_full_address(self):
        for rec in self:
            parts = [
                rec.street_number or '',
                rec.street_name or '',
                rec.city or '',
                rec.state or '',
                rec.postal_code or '',
                rec.country.name if rec.country else ''
            ]
            # Remove empty strings and join the rest with commas
            rec.full_address = ', '.join(filter(None, parts))
            

    @api.depends('full_address', 'latitude', 'longitude')
    def _compute_location(self):
        for rec in self:
            if rec.latitude and rec.longitude:
                rec.location = "https://www.google.com/maps/search/?api=1&query=%s,%s" % (rec.latitude, rec.longitude)
            else:
                rec.location = rec.full_address or ''
                
                
    # For Rec Name        
    def _compute_display_name(self):
        for record in self:
            record.display_name = f"{record.unit_number}/{record.property_name}/{record.property_reference_no}"
        
    
    @api.depends('bedrooms', 'bathrooms', 'dining_rooms', 'study','store_room')
    def _compute_rooms(self):
        """This method calculates the total number of rooms."""
        for record in self:
     
            record.rooms = (record.bedrooms or 0) + \
                           (record.bathrooms or 0) + \
                           (record.dining_rooms or 0) + \
                           (record.study or 0) + \
                           (record.store_room or 0)

