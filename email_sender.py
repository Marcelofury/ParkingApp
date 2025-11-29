# email_sender.py
import smtplib
import os
import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from config import app_config
from logger import app_logger

class EmailSender:
    """Email utility for sending receipts and notifications"""
    
    def __init__(self):
        self.smtp_server = app_config.get('email.smtp_server', 'smtp.gmail.com')
        self.smtp_port = app_config.get('email.smtp_port', 587)
        self.sender_email = app_config.get('email.sender_email', '')
        self.sender_password = app_config.get('email.sender_password', '')
        self.use_tls = app_config.get('email.use_tls', True)
    
    def send_receipt(self, recipient_email, vehicle_number, amount, duration, receipt_path=None):
        """Send parking receipt via email"""
        try:
            if not self.sender_email or not self.sender_password:
                app_logger.warning("Email credentials not configured")
                return False, "Email not configured"
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = f"Parking Receipt - Vehicle {vehicle_number}"
            
            # Email body
            body = f"""
Dear Customer,

Thank you for using our Smart Parking Management System.

Parking Receipt Details:
Vehicle Number: {vehicle_number}
Duration: {duration:.2f} hours
Amount Paid: ${amount:.2f}
Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Thank you for choosing our parking services!

Best regards,
Smart Parking Management System
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach receipt file if provided
            if receipt_path and os.path.exists(receipt_path):
                with open(receipt_path, "rb") as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {os.path.basename(receipt_path)}'
                    )
                    msg.attach(part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            app_logger.info(f"Receipt sent to {recipient_email} for vehicle {vehicle_number}")
            return True, "Email sent successfully"
            
        except Exception as e:
            app_logger.error(f"Error sending email to {recipient_email}: {e}")
            return False, str(e)
    
    def test_connection(self):
        """Test email server connection"""
        try:
            if not self.sender_email or not self.sender_password:
                return False, "Email credentials not configured"
                
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.sender_email, self.sender_password)
            
            app_logger.info("Email connection test successful")
            return True, "Connection successful"
            
        except Exception as e:
            app_logger.error(f"Email connection test failed: {e}")
            return False, str(e)