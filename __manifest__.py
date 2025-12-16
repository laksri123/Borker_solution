# -*- coding: utf-8 -*-
{
    'name': "Real Estate Broker Solution",
    'version': '18.0.1.0',
    
    'sequence': 1,
    'summary': """Comprehensive solution for real estate brokers to manage properties, leads, and clients.""",
    'description': """
        Real Estate Broker Solution
        ===========================

        This module provides tools and features to manage real estate properties,
        brokers, leads, and client interactions. Integrated with CRM to help 
        brokers follow up with prospects and close deals effectively.
    """,
    'author': 'Cloud Science Labs',
    'license': 'LGPL-3',
    'maintainer': 'Cloud Science Labs',
    'price': '1000.0',
    'currency': 'USD',
    'website': 'https://www.cloudsciencelabs.com/',
    'license': 'LGPL-3',
    'depends': ['base','crm','sale_crm'],
    'data': [
        'security/ir.model.access.csv',
        'security/broker_group.xml',
        'data/crm_stage_data.xml',
        'security/record_rule.xml',
        'data/ir_sequence.xml',
        'views/menu.xml',
        'views/property.xml',
        'views/configuration.xml',
        'views/documents.xml',
        'views/extend_crm_lead.xml',
        'views/offer_create.xml',
        "views/deal_view.xml",
        "views/brokerage_view.xml",
        "views/commision_log_views.xml",
        "views/extended_crm_stage.xml",
        "views/forms.xml",
        "views/kyc_view.xml",
        "views/risk_analysis_view.xml",
        'reports/report_actions.xml',
        'reports/report_templates.xml',
      
    ],

    'demo': [
    ],
   
    'installable': True,
    'application': True,
    'auto_install': False,
}
