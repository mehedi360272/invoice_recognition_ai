# -*- coding: utf-8 -*-
import pytesseract
import re
import base64
import tempfile
from PIL import Image
from pdf2image import convert_from_bytes

from odoo import models, fields, api


class InvoiceOCR(models.Model):
    _name = "invoice.recognition"
    _description = "AI Invoice"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char("Invoice Name")
    invoice_file = fields.Binary("Invoice PDF/Image", required=True)
    extracted_text = fields.Text("Extracted Text")
    vendor_name = fields.Char("Vendor")
    invoice_date = fields.Date("Invoice Date")
    invoice_number = fields.Char("Invoice Number")
    amount_total = fields.Float("Total Amount")
    bill_id = fields.Many2one("account.move", "Created Vendor Bill")

    def action_process_invoice(self):
        """Run OCR + Regex extraction"""
        for record in self:
            # Save uploaded file temporarily
            file_data = base64.b64decode(record.invoice_file)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(file_data)
                tmp_path = tmp.name

            # If PDF → convert to image(s)
            images = convert_from_bytes(file_data)
            text = ""
            for img in images:
                text += pytesseract.image_to_string(img)

            record.extracted_text = text

            # Simple Regex extraction (placeholder → replace with AI/GPT/NLP)
            amount = re.search(r"Total\s*[: ]\s*(\d+\.?\d*)", text, re.I)
            date = re.search(r"Date\s*[: ]\s*(\d{2}/\d{2}/\d{4})", text, re.I)
            invoice_no = re.search(r"Invoice\s*No\.?\s*[: ]\s*(\S+)", text, re.I)

            record.amount_total = float(amount.group(1)) if amount else 0.0
            record.invoice_date = date.group(1) if date else False
            record.invoice_number = invoice_no.group(1) if invoice_no else "UNKNOWN"

            # Auto-create Draft Vendor Bill
            partner = self.env['res.partner'].search([('name', 'ilike', record.vendor_name)], limit=1)

            bill = self.env['account.move'].create({
                'move_type': 'in_invoice',
                'invoice_date': record.invoice_date,
                'partner_id': partner.id if partner else False,
                'invoice_line_ids': [(0, 0, {
                    'name': "Invoce Imported",
                    'quantity': 1,
                    'price_unit': record.amount_total,
                })],
            })
            record.bill_id = bill.id
