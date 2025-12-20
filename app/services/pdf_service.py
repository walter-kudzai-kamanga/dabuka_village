from typing import Optional

from fpdf import FPDF

class PDFInvoice(FPDF):
    def __init__(self, tenant_name: str, logo_path: Optional[str] = None):
        super().__init__()
        self.tenant_name = tenant_name
        self.logo_path = logo_path

    def header(self):
        if self.logo_path:
            self.image(self.logo_path, 10, 8, 33)
        self.set_font("Arial", "B", 12)
        self.cell(0, 10, self.tenant_name, 0, 1, "C")

    def generate_invoice(self, invoice_data: dict, file_path: str):
        self.add_page()
        self.set_font("Arial", "", 12)
        self.cell(0, 10, f"Invoice ID: {invoice_data['invoice_id']}", ln=1)
        self.cell(0, 10, f"Amount: ${invoice_data['amount']}", ln=1)
        self.cell(0, 10, f"Due Date: {invoice_data['due_date']}", ln=1)
        self.output(file_path)
        return file_path
