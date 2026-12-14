# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

DIAN_INVOICE_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<Invoice xmlns="urn:oasis:names:specification:ubl:schema:xsd:Invoice-2"
  xmlns:cac="urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2"
  xmlns:cbc="urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2">
  <cbc:UBLVersionID>2.1</cbc:UBLVersionID>
  <cbc:ProfileID>DIAN 2.1: Factura Electronica de Venta</cbc:ProfileID>
  <cbc:ID>SETP990000001</cbc:ID>
  <cbc:UUID>abc123</cbc:UUID>
  <cbc:IssueDate>2026-01-15</cbc:IssueDate>
  <cbc:InvoiceTypeCode>01</cbc:InvoiceTypeCode>
  <cac:InvoiceLine>
    <cbc:ID>1</cbc:ID>
    <cbc:InvoicedQuantity>1</cbc:InvoicedQuantity>
    <cbc:LineExtensionAmount currencyID="USD">100.0</cbc:LineExtensionAmount>
    <cac:Item>
      <cbc:Name>Test product</cbc:Name>
    </cac:Item>
    <cac:Price>
      <cbc:PriceAmount currencyID="USD">100.0</cbc:PriceAmount>
    </cac:Price>
  </cac:InvoiceLine>
</Invoice>
"""


@tagged("post_install", "-at_install")
class TestImportDian(AccountTestInvoicingCommon):
    def test_import_dian_vendor_bill(self):
        attachment = self.env["ir.attachment"].create(
            {
                "name": "dian_invoice.xml",
                "raw": DIAN_INVOICE_XML,
                "mimetype": "application/xml",
            }
        )
        move = self.env["account.move"].create(
            {
                "move_type": "in_invoice",
                "journal_id": self.company_data["default_journal_purchase"].id,
            }
        )
        move._extend_with_attachments(move._to_files_data(attachment), new=True)
        self.assertEqual(len(move.invoice_line_ids), 1)
        self.assertEqual(move.l10n_co_edi_cufe_cude_ref, "abc123")
        self.assertEqual(move.l10n_co_dian_status, "accepted")
