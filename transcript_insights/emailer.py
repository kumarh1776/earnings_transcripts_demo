"""
Email sending functionality using Gmail SMTP.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
EMAIL_TO = os.getenv("EMAIL_TO", GMAIL_USER)


def send_email(subject: str, body: str, to_email: str = None) -> bool:
    """
    Send email via Gmail SMTP.
    
    Args:
        subject: Email subject
        body: Email body (plain text)
        to_email: Recipient email (defaults to EMAIL_TO env var)
    
    Returns:
        True if sent successfully, False otherwise
    """
    if not GMAIL_USER or not GMAIL_APP_PASSWORD:
        print("Warning: Gmail credentials not configured.")
        print("Set GMAIL_USER and GMAIL_APP_PASSWORD environment variables.")
        return False
    
    to_email = to_email or EMAIL_TO
    
    if not to_email:
        print("Warning: No recipient email configured.")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = GMAIL_USER
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add body
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"✓ Email sent to {to_email}")
        return True
        
    except Exception as e:
        print(f"Error sending email: {e}")
        return False
