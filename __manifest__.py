# -*- coding: utf-8 -*-
{
    'name': "Invoice Recognition AI",
    'version': '18.0',
    'depends': ['account'],
    'author': "Khondokar Md. Mehedi Hasan",
    'category': 'Accounting/AI',
    'summary': "Automated Invoice Recognition using AI",
    'description': "Upload scanned/PDF invoices → AI Recognition → Auto extract fields → Create Vendor Bills draft in Odoo.",
    'data': [
        'views/invoice_ocr_views.xml',
        'security/ir.model.access.csv',
    ],
    'application': True,
}
