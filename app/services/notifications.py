from typing import Optional
from jinja2 import Template
import smtplib
from email.mime.text import MIMEText

# Example SMS sender placeholder (replace with real API integration)
def send_sms(to: str, message: str):
    print(f"Sending SMS to {to}: {message}")
    # Integrate with provider like Twilio or Africa's Talking


def send_email(to: str, subject: str, body: str, smtp_config: dict):
    msg = MIMEText(body, "html")
    msg["Subject"] = subject
    msg["From"] = smtp_config.get("from_email")
    msg["To"] = to

    with smtplib.SMTP(smtp_config.get("host"), smtp_config.get("port")) as server:
        server.starttls()
        server.login(smtp_config.get("user"), smtp_config.get("password"))
        server.send_message(msg)


def notify_invoice_due(user_email: str, user_phone: str, invoice_data: dict, smtp_config: dict):
    # Example template
    template = Template("""
        <h3>Invoice Due Reminder</h3>
        <p>Dear {{ name }},</p>
        <p>Your invoice #{{ invoice_id }} of amount ${{ amount }} is due on {{ due_date }}.</p>
        <p>Please pay promptly to avoid penalties.</p>
    """)
    body = template.render(
        name=invoice_data["full_name"],
        invoice_id=invoice_data["invoice_id"],
        amount=invoice_data["amount"],
        due_date=invoice_data["due_date"]
    )
    send_email(user_email, "Invoice Due Reminder", body, smtp_config)
    send_sms(user_phone, f"Your invoice #{invoice_data['invoice_id']} of ${invoice_data['amount']} is due on {invoice_data['due_date']}")
