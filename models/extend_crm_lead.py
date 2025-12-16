from odoo import fields, models,api,_
from odoo.exceptions import UserError, ValidationError


class ListingLead(models.Model):

    """
    Inherit the CRM Lead model to add custom fields.
    """
    # The _inherit attribute tells Odoo which model you want to modify.
    _inherit = 'crm.lead'
    _rec_name = ''  # Use lead_no as the display name
    _description = 'Extended CRM Lead for Real Estate Brokerage'

    
    passport = fields.Boolean(string="Passport")
    signed_noc = fields.Boolean(string="Signed NOC")
    emirates_id = fields.Boolean(string="Emirates ID")
    signed_form_b = fields.Boolean(string="Signed Form B")
    signed_form_a = fields.Boolean(string="Signed Form A")

    brokerage_amount = fields.Float(string="Brokerage Amount")
    risk_analysis_ids = fields.One2many('risk.analysis', 'lead_id', string="Risk Analysis History")
    document_ids = fields.One2many('lead.documents.attachment', 'lead_id', string="Documents")
    government_ids = fields.One2many(
        'government.id',
        'lead_id',
        string='Government IDs',
        help="Patient's Governments Id records",
        tracking=True
    )
    listing_opportunity_id = fields.Many2one(
        'crm.lead', 
        string='Listing Opportunity', 
        domain="[('lead_type', '=', 'listing'), ('type', '=', 'opportunity')]"
        )
    
    # 1. Create the One2many relationship to link to the offers
    offer_ids = fields.One2many(
        'offer.create', 
        'opportunity_id', 
        string="Offers"
    )

    # 2. Create a field to count the number of offers
    offer_count = fields.Integer(
        compute='_compute_offer_count', 
        string="Offer Count"
    )
    
    # --- 1. ADD THIS One2many field ---
    # This creates the relationship to the deal records.
    deal_ids = fields.One2many(
        'real.estate.deal', 
        'enquiry_opportunity_id', 
        string="Deals"
    )

    # --- 2. ADD THIS computed counter field ---
    deal_count = fields.Integer(
        compute='_compute_deal_count', 
        string="Deal Count"
    )


    # seller_id = fields.Many2one('res.partner', string="Seller Contact")
    # buyer_id = fields.Many2one('res.partner', string="Buyer Contact")
    
    
    buyer_lead_id = fields.Many2one('crm.lead', string="Buyer (Enquiry)", domain=[('lead_type', '=', 'enquiry')])
    seller_lead_id = fields.Many2one('crm.lead', string="Seller (Listing)", domain=[('lead_type', '=', 'listing')])
    
    name = fields.Char(string="Title", required=False) # Or just remove the required attribute
    lead_no = fields.Char(string="Lead No",  copy=False)
    opportunity_no = fields.Char(string="Opportunity No",  copy=False)

    
    property_id = fields.Many2one(
        "property.property",
        string="Property",
        tracking=True,
        help="Select the related property for this lead.",

    )
    
    
    state = fields.Selection([
        ('new_lead', 'New Lead'),
        ('contacted', 'Contacted'),
        ('kyc', 'KYC'),
        ('risk_review','Risk Review'),
        ('qualified', 'Qualified')], string="state", default="new_lead", tracking=True)
 

    lead_source = fields.Selection([('local_portal', 'Local Portals'),('international_portal', 'International Portals'),
        ('digital_ads', 'Digital Ads'),('call_center', 'Call Center / Direct'),], string="Lead Source")
    lead_sub_source = fields.Selection([
        ('propertyfinder', 'PropertyFinder'),('bayut', 'Bayut'),('dubizzle', 'Dubizzle'),
        ('dialmydata', 'DialMyData'),('barnes_dubai', 'Barnes Dubai Website'),('reference', 'Reference'),
        ('networking', 'Networking'),('cold_call', 'Cold Call'),
        ], string="Lead Sub Source")

    lead_type = fields.Selection([('enquiry', 'Enquiry'), ('listing', 'Listing'),], string="Lead Type", default="listing")

    client_kyc_confirmed = fields.Boolean(
        string="KYC & Risk Assessment",
        help="I confirm that the client's KYC and Risk Assessment have been completed, signed, and provided to the AML officer."
    )
    
    buyer_kyc_confirmed=fields.Boolean(
        string="KYC & Risk Assessment",
        help="I confirm that the client's KYC and Risk Assessment have been completed, signed, and provided to the AML officer."
    )

    language_known = fields.Many2many('language.conf', string="Languages Known")
    preferred_languages = fields.Many2one('language.conf', string="Preferred Languages")


    lead_scoring = fields.Selection([
        ('critical', 'Critical'),
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
        ('minimal', 'Minimal')
    ], string="Lead Scoring")

    rating = fields.Selection([
        ('hot', 'Hot'),
        ('cold', 'Cold'),
    ], string="Rating")

    reason_for_lost = fields.Text("Reason for Lost")

    working_with_other_brokers = fields.Boolean("Working With Other Brokers")

    # Preferences
    amenities_preference_ids = fields.Many2many('property.amenity', string="Amenities Preference")
    community_preferences_ids = fields.Many2many('property.community', string="Community Preferences")
    bedroom_preferences_ids = fields.Many2many('property.bedroom_type', string="Bedroom Preferences")

    budget_preference = fields.Float("Budget Preference")

    finance_position = fields.Selection([
        ('self_funded', 'Self-funded'),
        ('loan_required', 'Loan Required'),
    ], string="Finance Position")

    floor_height = fields.Selection([
        ('low', 'Low'),
        ('mid', 'Mid'),
        ('high', 'High'),
    ], string="Preferred Floor Height")
    no_of_floors = fields.Integer(string="No of Floors")

    lifestyle_preferences_ids = fields.Many2many('property.lifestyle', string="Lifestyle Preferences")

    max_bathrooms = fields.Selection([
        ('1', '1'), ('2', '2'), ('3', '3+')
    ], string="Max. Bathrooms")

    max_bed = fields.Integer("Max. Bed")
    max_price = fields.Float("Max. Price")
    max_size = fields.Float("Max. Size (sq.m)")

    min_bathroom = fields.Selection([
        ('1', '1'), ('2', '2+')
    ], string="Min. Bathroom")
    # starting_price = fields.Monetary("Starting price", currency_field="currency_id")
    unit_number = fields.Char("Unit Number", size=10)
    currency_id = fields.Many2one('res.currency', string="Currency", default=lambda self: self.env.ref('base.USD').id)
    min_bed = fields.Integer("Min. Bed")
    min_price = fields.Float("Min. Price")
    min_size = fields.Float("Min. Size (sq.m)")

    moving_in_date = fields.Date("Moving In Date")
    project_interested = fields.Char("Project Interested")

    purpose_of_buying_ids = fields.Many2many('purpose.buying', string="Purpose of Buying")
    type_of_property_preference = fields.Char("Type of Property Preference")
    view_preference = fields.Many2many('property.view', string="View Preference")

    viewed_any_properties = fields.Selection([
        ('yes', 'Yes'), ('no', 'No')
    ], string="Viewed Any Properties")

    enquiry_type = fields.Selection([
        ('res_buyer', 'Residential Buyer'),
        ('res_tenant', 'Residential Tenant'),
        ('off_plan', 'Off-plan'),
        ('com_buyer', 'Commercial Buyer'),
        ('com_tenant', 'Commercial Tenant')
    ], string="Enquiry Type")
    potential_recruitment = fields.Selection([
        ('yes', 'Yes'),
        ('no', 'No')
    ], string="Potential Recruitment")

    # ---------------- PROPERTY INFO ----------------
    shared = fields.Boolean(string="Shared", help="Indicates if property is shared or private.")
    dewa_premise_number = fields.Char(string="DEWA Premise Number")

    availability = fields.Selection([
        ('available', 'Available'),
        ('rented', 'Rented'),
        ('sold', 'Sold'),
    ], string="Availability")
    availability_date = fields.Date("Availability Date")
    balcony = fields.Integer("No. of Balconies")
    bathrooms = fields.Integer("No. of Bathrooms")
    bedrooms = fields.Integer("No. of Bedrooms")
    built_up_area = fields.Float("Built-Up Area")
    furnishing_status = fields.Selection(
        [('fully', 'Fully Furnished'), ('semi', 'Semi Furnished'), ('none', 'Unfurnished')], string="Furnishing Status")
    garages = fields.Integer("No. of Garages")
    kitchen = fields.Integer("No. of Kitchens")
    dining_rooms = fields.Integer("No. of Dining Rooms")
    security = fields.Integer("Security Count", help="Security facilities or staff count.")
    domestic_accommodation = fields.Integer(string="Domestic Accommodation",help="Maid’s or domestic helper’s room count.")
    laundry = fields.Integer("No. of Laundry Rooms")
    parking = fields.Integer("No. of Parking Spaces")
    parking_type_ids = fields.Many2many("parking.type", string="Parking Type")
    pets_allowed = fields.Boolean("Pets Allowed?")
    store_room = fields.Integer("Store Rooms")
    study = fields.Integer("Study Rooms")
    rooms = fields.Integer("Total Rooms", help="Total rooms in the property.")
    year_built = fields.Date("Year Built")
    building_age = fields.Selection([
        ('new', 'New'),
        ('1_5', '1-5 years'),
        ('6_10', '6-10 years'),
        ('11_20', '11-20 years'),
        ('20_plus', '20+ years'),
    ], string="Building Age")
    build_up_area = fields.Float(string="Built-Up Area")
    builtup_area_unit = fields.Selection([
        ('sqft', 'Square Feet (sq. ft)'),
        ('sqm', 'Square Meters (sq. m)'),
        ('sqyd', 'Square Yards (sq. yd)'),
        ('acre', 'Acres'),
        ('hectare', 'Hectares'),
    ], string="Built Up Area Unit")
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('villa', 'Villa'),
        ('townhouse', 'Townhouse'),
        ('office', 'Office'),
        ('retail', 'Retail'),
        ('plot_land', 'Plot/Land'),
    ], string="Property Type")
    listing_type = fields.Selection([
        ('res_sale', 'Residential Sale'),
        ('res_rent', 'Residential Rent'),
        ('com_sale', 'Commercial Sale'),
        ('com_rent', 'Commercial Rent')
    ], string="Listing Sale Type")
    transaction_type = fields.Selection([
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
        ('tenant', 'Tenant'),
    ], string="Transaction Type")
    # sales_type = fields.Selection([
    #     ('residential', 'Residential'),
    #     ('commercial', 'Commercial'),
    #     ('off_plan', 'Off Plan'),
    # ], string="Sales Type")
    completion_status = fields.Selection([
        ('completed', 'Completed'),
        ('off_plan', 'Off-Plan'),
    ], string="Completion Status")
    expected_completion_date = fields.Date(string="Expected Completion Date")
    patios = fields.Integer("No. of Patio")
    reception = fields.Integer("No. of Reception")

    # ---------------- OWNER INFO ----------------
    owner_first_name = fields.Char("First Name")
    owner_last_name = fields.Char("Last Name")
    owner_phone = fields.Char("Phone")
    owner_email = fields.Char("Email")


    # ---------------- Address ----------------
    city = fields.Char("City")
    country = fields.Many2one("res.country", string="Country")
    community = fields.Many2one('property.community', "Community")
    street_number = fields.Char("Street Number")
    street_name = fields.Char("Street Name")
    state_Province = fields.Char("State/Province")
    postal_code = fields.Char("Postal Code")
    full_address = fields.Char("Full Address", store=True, readonly=True)
    latitude = fields.Float("Latitude")
    longitude = fields.Float("Longitude")

    # ---------------- Lead META ----------------
    # title = fields.Char("Title")
    description = fields.Text("Description")
    title_arabic = fields.Char("Title Arabic")
    description_arabic = fields.Text("Description Arabic")
    virtual_tour_url = fields.Char("Virtual Tour URL")
    tour_360 = fields.Char("360 Tour")
    url_main = fields.Char("URL (Main)")
    url_secondary = fields.Char("URL (Secondary)")
    url_other = fields.Char("URL (Other)")


    source_type = fields.Selection([
        ('from_developer', 'From Developer'),
        ('secondary_sale', 'Secondary Sale'),
    ], string="Source Type")

    # ---- Compliance / Permits ----
    rera_reg_no = fields.Char("RERA Registration Number")
    trakheesi_number = fields.Char("Trakheesi Number")
    title_deed_no = fields.Char("Title Deed No.")

    proximity = fields.Selection([
        ('near_metro', 'Near Metro'),
        ('near_school', 'Near School'),
    ], string="Proximity")

    # referral_by_id = fields.Many2one('res.users', string="Referral By")
    
    # Brokerage / Commission
    brokerage_commission = fields.Float("Brokerage Commission (%)")
    agent_commission = fields.Float("Agent Commission (%)")
    listing_price = fields.Monetary(string="Listing Price", currency_field="currency_id")
    budget = fields.Monetary(related ='linked_listing_opportunity_id.listing_price', string="Budget", currency_field="currency_id")
    
    # Opportunity 
    # brokerage_ammount = fields.Float("Brokerage Ammount")
    # agent_ammount = fields.Float("Agent Ammount")
    preferred_contact_method = fields.Selection([
        ('email', 'Email'),
        ('phone', 'Phone'),
        ('whatsapp', 'WhatsApp'),
        ('in_person', 'In Person'),], string="Preferred Contact Method")
    
    move_in_date = fields.Date(string='Move-In Date')
    # Linking Through SMart Button in the lead enquiry and lead opportunity according to property
    linked_listing_opportunity_id = fields.Many2one(
        'crm.lead',
        string="Linked Listing Opportunity",
        compute='_compute_linked_listing_opportunity',

        index=True,
        readonly=True,)


    # --- 3. ADD THIS compute method ---
    def _compute_deal_count(self):
        for lead in self:
            lead.deal_count = len(lead.deal_ids)

    # 3. Create the compute method for the counter
    def _compute_offer_count(self):
        for lead in self:
            lead.offer_count = len(lead.offer_ids)

    # 4. Create the action method for the button
    def action_view_offers(self):
        """
        This function is called when the 'Offers' smart button is clicked.
        It returns an action that displays the related offers.
        """
        self.ensure_one()
        return {
            'name': _('Offers'),
            'type': 'ir.actions.act_window',
            'res_model': 'offer.create',
            'view_mode': 'list,form',
            'domain': [('opportunity_id', '=', self.id)],
            'context': {'default_opportunity_id': self.id}
        }

    def action_view_deal(self):
        """
        This function is called when the 'Offers' smart button is clicked.
        It returns an action that displays the related offers.
        """
        self.ensure_one()
        return {
            'name': _('Deal'),
            'type': 'ir.actions.act_window',
            'res_model': 'real.estate.deal',
            'view_mode': 'list,form',
            'domain': [('enquiry_opportunity_id', '=', self.id)],
            'context': {'default_enquiry_opportunity_id': self.id}
        }

    @api.onchange('property_id')
    def _onchange_property_id(self):
        if self.property_id:
            self.unit_number = self.property_id.unit_number
            self.shared = self.property_id.shared
            self.balcony = self.property_id.balcony
            self.bathrooms = self.property_id.bathrooms
            self.bedrooms = self.property_id.bedrooms
            self.built_up_area = self.property_id.built_up_area
            self.furnishing_status = self.property_id.furnished_condition
            self.garages = self.property_id.garages
            self.kitchen = self.property_id.kitchens
            self.dining_rooms = self.property_id.dining_rooms
            self.security = self.property_id.security
            self.domestic_accommodation = self.property_id.domestic_accommodation
            self.laundry = self.property_id.laundry
            self.parking = self.property_id.parking
            self.pets_allowed = self.property_id.pets_allowed
            self.store_room = self.property_id.store_room
            self.study = self.property_id.study
            self.rooms = self.property_id.rooms
            self.year_built = self.property_id.year_built
            self.building_age = self.property_id.building_age
            self.build_up_area = self.property_id.build_up_area
            self.builtup_area_unit = self.property_id.builtup_area_unit
            # self.sales_type = self.property_id.property_type
            self.property_type = self.property_id.property_sub_type
            self.completion_status = self.property_id.completion_status
            self.expected_completion_date = self.property_id.completion_date
            self.patios = self.property_id.patios
            self.reception = self.property_id.reception
            self.city = self.property_id.city
            self.country = self.property_id.country
            self.community = self.property_id.community
            self.street_number = self.property_id.street_number
            self.street_name = self.property_id.street_name
            self.state_Province = self.property_id.state
            self.postal_code = self.property_id.postal_code
            self.full_address = self.property_id.full_address
            self.latitude = self.property_id.latitude
            self.longitude = self.property_id.longitude
            self.rera_reg_no = self.property_id.rera_reg_no
            self.trakheesi_number = self.property_id.trakheesi_no
            self.title_deed_no = self.property_id.title_deed_no
            self.proximity = self.property_id.proximity
            self.parking_type_ids = self.property_id.parking_type_ids
            self.amenities_preference_ids = self.property_id.amenities
            
        else:
            self.unit_number = False
            self.shared = False
            self.balcony = 0
            self.bathrooms = 0
            self.bedrooms = 0
            self.built_up_area = 0.0
            self.furnishing_status = False
            self.garages = 0
            self.kitchen = 0
            self.dining_rooms = 0
            self.security = False
            self.domestic_accommodation = False
            self.laundry = False
            self.parking = 0
            self.pets_allowed = False
            self.store_room = False
            self.study = False
            self.rooms = 0
            self.year_built = False
            self.building_age = 0
            self.build_up_area = 0.0
            self.builtup_area_unit = False
            # self.sales_type = False
            self.property_type = False
            self.completion_status = False
            self.expected_completion_date = False
            self.patios = 0
            self.reception = 0
            self.city = False
            self.country = False
            self.community = False
            self.street_number = False
            self.street_name = False
            self.state_Province = False
            self.postal_code = False
            self.full_address = False
            self.latitude = 0.0
            self.longitude = 0.0
            self.rera_reg_no = False
            self.trakheesi_number = False
            self.title_deed_no = False
            self.proximity = False
            # For Many2many fields, you can set it to an empty list or use the
            # special command to clear all links.
            self.parking_type_ids = [(5, 0, 0)]
            self.amenities_preference_ids = [(5, 0, 0)]


    @api.model_create_multi
    def create(self, vals_list):
        # --- 0. ACCESS CONTROL CHECK ---
        # Check if the current user belongs to the required group
        is_broker_user = self.env.user.has_group('real_estate_broker_solutions.group_broker_user')

        # Create new list for modified vals
        modified_vals_list = []

        for vals in vals_list:
            record_type = vals.get('type')
            current_vals = vals.copy()  # Use a copy to safely modify the dictionary

            if is_broker_user:
                # --- A. CUSTOM SEQUENCE GENERATION (Only for Broker Users) ---

                # 1. Handle Lead Type sequence
                if record_type == 'lead':
                    if current_vals.get('lead_no', '/') == '/':
                        seq = self.env['ir.sequence'].next_by_code('lead.no') or '/'

                        property_id = current_vals.get('property_id')
                        property_name = ''

                        if property_id:
                            # Use sudo() here if the current user (broker) might not have
                            # direct read access to 'property.property'
                            property_rec = self.env['property.property'].sudo().browse(property_id)

                            # Safely get the name fields
                            unit_number = property_rec.unit_number or ''
                            prop_name = property_rec.property_name or ''

                            # Remove spaces for clean format
                            property_name = f"{unit_number}-{prop_name}".replace(' ', '')

                        # Assign sequence
                        if property_name:
                            current_vals['lead_no'] = f"{property_name}-{seq}"
                        else:
                            current_vals['lead_no'] = seq

                # 2. Handle Opportunity Type sequence (only if created directly)
                elif record_type == 'opportunity':
                    if current_vals.get('opportunity_no', '/') == '/':
                        # Note: If the opportunity is created via lead conversion,
                        # the sequence is better handled in convert_opportunity or write.
                        seq = self.env['ir.sequence'].next_by_code('opportunity.no') or '/'
                        current_vals['opportunity_no'] = seq

            modified_vals_list.append(current_vals)

        # --- B. SUPER CALL (Performs the actual creation) ---
        leads = super(ListingLead, self).create(modified_vals_list)

        # --- C. CUSTOM POST-CREATION LOGIC (Only for Broker Users) ---
        if is_broker_user:
            # Handle lead documents attachment (Auto-create documents for Leads/Opportunities)
            all_attachment_vals = []
            for lead in leads:
                if lead.lead_type:
                    # Note: Use self.env.su or self.env.user.sudo() if 'lead.documents' model
                    # is restricted, as the standard user might not have access to it.
                    required_docs = self.env['lead.documents'].search([
                        ('related_enquiry', '=', lead.lead_type)
                    ])
                    for doc in required_docs:
                        all_attachment_vals.append({
                            'lead_id': lead.id,
                            'lead_document_id': doc.id,
                        })

            if all_attachment_vals:
                self.env['lead.documents.attachment'].create(all_attachment_vals)

        return leads

    def _resequence_lead(self, leads):
        """Generates and sets the lead_no sequence safely."""
        for lead in leads:
            seq_code = 'lead.no'
            prefix = ""
            if lead.property_id:
                unit = lead.property_id.unit_number or ''
                name = lead.property_id.property_name or ''
                # Sanitize prefix creation
                prefix = f"{unit}-{name}".replace(' ', '').replace('None', '')

            # Use the sequence code directly
            seq = self.env['ir.sequence'].next_by_code(seq_code) or '/'
            new_val = f"{prefix}-{seq}" if prefix else seq

            # Safely write the sequence number using the low-level write
            # by passing a context key to prevent re-entering this logic.
            lead.with_context(bypass_sequence_write=True).write({'lead_no': new_val})

    def _resequence_opportunity(self, opportunities):
        """Generates and sets the opportunity_no sequence safely."""
        for opp in opportunities:
            seq_code = 'opportunity.no'
            prefix = ""
            if opp.property_id:
                unit = opp.property_id.unit_number or ''
                name = opp.property_id.property_name or ''
                # Sanitize prefix creation
                prefix = f"{unit}-{name}".replace(' ', '').replace('None', '')

            seq = self.env['ir.sequence'].next_by_code(seq_code) or '/'
            new_val = f"{prefix}-{seq}" if prefix else seq

            # Safely write the sequence number using the low-level write
            opp.with_context(bypass_sequence_write=True).write({'opportunity_no': new_val})

    def write(self, vals):
        # -----------------------------
        # 0. AVOID RECURSION
        # -----------------------------
        if self.env.context.get('bypass_sequence_write'):
            return super().write(vals)

        # -----------------------------
        # 1. VALIDATIONS BEFORE WRITE
        # -----------------------------
        if vals.get('state') == 'kyc_risk_review' or 'document_ids' in vals:
            for lead in self:
                lead_type = vals.get('lead_type', lead.lead_type)

                # A. KYC validation for document upload
                if 'document_ids' in vals:
                    # Note: You must ensure 'client_kyc_confirmed' and 'buyer_kyc_confirmed'
                    # are correctly defined fields on crm.lead
                    if lead_type == 'listing' and not lead.client_kyc_confirmed:
                        raise UserError(_("You must confirm Client KYC before uploading Documents."))
                    if lead_type == 'enquiry' and not lead.buyer_kyc_confirmed:
                        raise UserError(_("You must confirm Buyer KYC before uploading Documents."))

                # B. Required document check for moving to KYC Risk Review
                if vals.get('state') == 'kyc_risk_review':
                    required_doc_name = 'Form A' if lead_type == 'listing' else 'Form B'
                    required_doc = self.env['lead.documents'].search([('name', '=', required_doc_name)], limit=1)

                    if required_doc:
                        uploaded_docs = lead.document_ids.filtered(
                            lambda d: d.file and d.lead_document_id == required_doc)
                        if not uploaded_docs:
                            raise UserError(
                                _("You cannot move to 'KYC Risk Review' until the required document is uploaded.\n"
                                  "Missing document: %s") % required_doc.name
                            )

        # --------------------------------
        # 2. SUPER → SAVE CHANGES
        # --------------------------------
        result = super(ListingLead, self).write(vals)

        # -----------------------------------------------------
        # POST-WRITE LOGIC (After changes are committed/saved)
        # -----------------------------------------------------

        # 3. REGENERATE DOCUMENTS IF TYPE CHANGES
        if 'lead_type' in vals:
            for lead in self:
                lead.document_ids.unlink()
                if lead.lead_type:
                    required_docs = self.env['lead.documents'].search([
                        ('related_enquiry', '=', lead.lead_type)
                    ])
                    attachment_vals = [
                        {'lead_id': lead.id, 'lead_document_id': doc.id}
                        for doc in required_docs
                    ]
                    if attachment_vals:
                        # Use the safer context for create too, just in case.
                        self.env['lead.documents.attachment'].with_context(bypass_sequence_write=True).create(
                            attachment_vals)

        # 4. HANDLE SEQUENCES (Safely calling dedicated methods)

        # Leads that were just converted (type changed to opportunity)
        converted_to_opportunity = self.filtered(
            lambda l: l.type == 'opportunity' and (not l.opportunity_no or l.opportunity_no == '/')
                      and ('type' in vals or 'opportunity_no' not in vals)
        )
        self._resequence_opportunity(converted_to_opportunity)

        # Leads/Opportunities whose property changed
        if 'property_id' in vals:
            # 4B — Regenerate sequence when PROPERTY CHANGES (Lead)
            leads_to_resequence = self.filtered(lambda l: l.type == 'lead')
            self._resequence_lead(leads_to_resequence)

            # 4C — Regenerate sequence when PROPERTY CHANGES (Opportunity)
            opportunities_to_resequence = self.filtered(lambda l: l.type == 'opportunity')
            self._resequence_opportunity(opportunities_to_resequence)

        return result



    # Creating the Offer Buttton Functionality
    def action_create_offer(self):
        
        offer = self.env['offer.create'].create({
            'opportunity_id': self.id,
            'seller_id':self.linked_listing_opportunity_id.id,
            'offer_amount': self.expected_revenue,
            'deal_type':self.transaction_type,
            'brokerage_percent' :self.brokerage_commission,
            'property_id': self.property_id.id,
        })
        offered_stage = self.env['crm.stage'].search([('name', '=', 'Offered')], limit=1)
        
        # 2. If the stage is found, update the current opportunity
        if offered_stage:
            self.stage_id = offered_stage.id
        return {
            'name': 'Create Offer',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'offer.create',
            'res_id': offer.id,
            'target': 'new',
        }

    @api.returns('self', lambda value: value.id)
    def convert_opportunity(self, partner_id, user_ids=None, team_id=None):
        """
        Overrides the conversion process to add:
        1. Validation: Checks for KYC and Risk Analysis before converting.
        2. Auto-Linking: Links the new Enquiry Opportunity to its Listing Opportunity.
        3. ACCESS CONTROL: Only executes custom logic for users in the specific group.
        """

        # --- ACCESS CONTROL CHECK ---
        # Check if the current user belongs to the required group
        is_broker_user = self.env.user.has_group('real_estate_broker_solutions.group_broker_user')

        # If the user is *not* in the specified group, skip all custom logic
        # and immediately call the super method.
        if not is_broker_user:
            return super(ListingLead, self).convert_opportunity(partner_id, user_ids=user_ids, team_id=team_id)

        # --- If the user *is* in the group, proceed with custom logic: ---

        # --- 1. VALIDATION ---
        for lead in self:
            if lead.lead_type in ('enquiry', 'listing'):
                if not lead.government_ids:
                    raise UserError(_("You cannot convert this to an opportunity without at least one KYC record."))
                if not lead.risk_analysis_ids:
                    raise UserError(
                        _("You cannot convert this to an opportunity without at least one Risk Analysis record."))

        # --- 2. SUPER CALL (Performs the actual conversion) ---
        # Note: 'self' is the recordset of leads being converted.
        # The super call modifies 'self' to become the new opportunities.
        res = super(ListingLead, self).convert_opportunity(partner_id, user_ids=user_ids, team_id=team_id)

        # --- 3. POST-CONVERSION AUTO-LINKING ---
        # 'self' now holds the newly created opportunities after the super call
        for opportunity in self:
            print("Post-conversion opportunity:", opportunity)  # Keep for debugging
            if opportunity.lead_type == 'enquiry' and opportunity.property_id:
                # Search for the corresponding Listing Opportunity for the same property
                listing_opp = self.env['crm.lead'].search([
                    ('property_id', '=', opportunity.property_id.id),
                    ('lead_type', '=', 'listing'),
                    ('type', '=', 'opportunity')  # Ensure it's an opportunity, not a lead
                ], limit=1)
                print("Found listing opportunity:", listing_opp)  # Keep for debugging

                # If found, link it automatically
                if listing_opp:
                    opportunity.write({
                        # The commented-out line below is likely a custom field you need to uncomment/ensure exists
                        # 'listing_opportunity_id': listing_opp.id,
                        'expected_revenue': listing_opp.listing_price
                    })

        return res
    
    # smart button action to view linked listing opportunity
    
    def action_view_listing_opportunity(self):
        """
        This function is called when the 'Listing Opportunity' smart button is clicked.
        It opens the form view of the linked listing record.
        """
        self.ensure_one()
        return {
            'name': _('Listing Opportunity'),
            'type': 'ir.actions.act_window',
            'res_model': 'crm.lead',
            'view_mode': 'form',
            'res_id': self.listing_opportunity_id.id,
            'target': 'current',
        }

    def _compute_display_name(self):
        # Cache the group check result once per call
        is_group1_user = self.env.user.has_group('real_estate_broker_solutions.group_broker_user')

        for record in self:
            # 1. First, check if the custom logic should run at all
            if is_group1_user:
                # --- Custom Logic for Group1 Users ---

                # Opportunity Logic
                if record.type == 'opportunity':
                    if record.lead_type == 'listing':
                        record.display_name = f"{record.partner_id.name or 'No Name'} - {record.opportunity_no or 'No Lead No'}-Seller"
                    elif record.lead_type == 'enquiry':
                        record.display_name = f"{record.partner_id.name or 'No Name'} - {record.opportunity_no or 'No Opportunity No'} - Buyer"
                    else:
                        # Fallback for Opportunity with unknown lead_type
                        record.display_name = super(ListingLead, record)._compute_display_name()

                # Lead Logic
                elif record.type == 'lead':
                    if record.lead_type == 'listing':
                        print("DEBUG: Computing display name for listing lead")
                        print("DEBUG: Partner Name:", record.partner_id.name)
                        record.display_name = f"{record.partner_id.name or 'No Name'} - {record.lead_no or 'No Lead No'} - Seller"
                    elif record.lead_type == 'enquiry':
                        print("DEBUG: Computing display name for enquiry lead")
                        record.display_name = f"{record.partner_id.name or 'No Name'} - {record.lead_no or 'No Lead No'} - Buyer"
                    else:
                        # Fallback for Lead with unknown lead_type
                        record.display_name = super(ListingLead, record)._compute_display_name()
                else:
                    # Fallback for record type that is neither lead nor opportunity
                    record.display_name = super(ListingLead, record)._compute_display_name()

            # 2. If the user is NOT in the group, set it to the default computed value.
            else:
                # Call the standard Odoo computed method (or the base module's inherited method)
                # to get the non-custom display name.
                record.display_name = super(ListingLead, record)._compute_display_name()




    def _compute_linked_listing_opportunity(self):
        """
        Searches for the listing opportunity related to the property and links it.
        """
        for record in self:
            if record.property_id:
                listing_opp = self.env['crm.lead'].search([
                    ('property_id', '=', record.property_id.id),
                    ('lead_type', '=', 'listing'),
                    ('type', '=', 'opportunity'),
                ], limit=1)
                
                # Agar record milta hai to use field mein set karein, warna False
                record.linked_listing_opportunity_id = listing_opp.id if listing_opp else False
            else:
                record.linked_listing_opportunity_id = False

    # 3. Smart button ke click par chalne wala action
    def action_view_linked_listing_opportunity(self):
        """
        Opens the form view of the linked listing opportunity.
        """
        self.ensure_one()
        # Yeh action linked record ko kholega
        return {
            'name': _('Listing Opportunity'),
            'type': 'ir.actions.act_window',
            'res_model': 'crm.lead',
            'view_mode': 'form',
            'res_id': self.linked_listing_opportunity_id.id,
            'target': 'current',
        }
        
        
    def action_view_linked_opportunity(self):
        """
        Opens a list view of ALL linked enquiry opportunities
        for the same property.
        """
        self.ensure_one()
        # Return an action dictionary that opens a list view
        # with a specific domain.
        return {
            'name': 'Enquiry Opportunities',
            'type': 'ir.actions.act_window',
            'res_model': 'crm.lead',
            'view_mode': 'list,form',  # Show the list (tree) view first
            'target': 'current',
            'domain': [
                ('property_id', '=', self.property_id.id),
                ('lead_type', '=', 'enquiry'),
                ('type', '=', 'opportunity'),
            ],
        }
        
    
    def action_view_all_offers(self):
        """
        Opens a list view of ALL offers related to the linked listing opportunity.
        """
        self.ensure_one()
        
        # Return an action dictionary that opens a list view
        # with a specific domain.
        return {
            'name': 'All Offers for Listing',
            'type': 'ir.actions.act_window',
            'res_model': 'offer.create',
            'view_mode': 'list,form',  # Show the list (tree) view first
            'target': 'current',
            'domain': [
                ('seller_id', '=', self.linked_listing_opportunity_id.id),
            ],
        }

    def action_view_all_deals(self):
        "Open List View Of ALl The Deals related to thw Linked Listing opportunity"
        self.ensure_one()
        return {
            'name':'All Deals For Listing',
            'type':'ir.actions.act_window',
            'res_model': 'real.estate.deal',
            'view_mode':'list,form',
            'target':'current',
             'domain': [
                ('listing_opportunity_id', '=', self.linked_listing_opportunity_id.id),
            ],
        }


            