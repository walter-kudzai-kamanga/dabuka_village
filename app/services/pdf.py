from reportlab.pdfgen import canvas

def generate_invoice_pdf(invoice_id: str, tenant_name: str, path: str):
    c = canvas.Canvas(path)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, 800, tenant_name)
    c.setFont("Helvetica", 12)
    c.drawString(50, 770, f"Invoice #{invoice_id}")
    c.drawString(50, 730, "Thank you for doing business with Dabuka Village")
    c.save()
