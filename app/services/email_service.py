import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import current_app
from app.utils.logger import get_compliance_logger


class EmailService:
    """
    Enterprise Email Integration Service (Section 23).
    Handles dispatching compliance alerts, expiry warnings, and missing document reminders.
    Supports secure SMTP with TLS and graceful logging simulation when EMAIL_ENABLED=False.
    """

    @staticmethod
    def send_email(to_email, subject, body_text, body_html=None):
        """
        Send an email notification via configured SMTP gateway.
        Returns (success: bool, message: str).
        """
        logger = get_compliance_logger()

        if not to_email:
            return False, "Recipient email is required."

        email_enabled = current_app.config.get("EMAIL_ENABLED", False)
        smtp_host = current_app.config.get("SMTP_HOST", "localhost")
        smtp_port = current_app.config.get("SMTP_PORT", 587)
        smtp_user = current_app.config.get("SMTP_USER", "")
        smtp_password = current_app.config.get("SMTP_PASSWORD", "")
        smtp_use_tls = current_app.config.get("SMTP_USE_TLS", True)
        smtp_sender = current_app.config.get("SMTP_SENDER", "compliance@enterprise-org.com")

        # If emails are disabled (development/mock mode), log simulated delivery
        if not email_enabled:
            logger.info(
                f"[SIMULATED EMAIL] To: {to_email} | Subject: '{subject}' | Status: Queued (EMAIL_ENABLED=False)"
            )
            return True, f"Simulated email logged for {to_email} (EMAIL_ENABLED=False)."

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = smtp_sender
            msg["To"] = to_email

            part_text = MIMEText(body_text, "plain", "utf-8")
            msg.attach(part_text)

            if body_html:
                part_html = MIMEText(body_html, "html", "utf-8")
                msg.attach(part_html)

            server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
            if smtp_use_tls:
                server.starttls()
            if smtp_user and smtp_password:
                server.login(smtp_user, smtp_password)

            server.sendmail(smtp_sender, [to_email], msg.as_string())
            server.quit()

            logger.info(f"Email successfully delivered to {to_email} via {smtp_host}:{smtp_port}.")
            return True, f"Email delivered to {to_email}."
        except Exception as e:
            logger.error(f"Failed to deliver email to {to_email} via SMTP: {str(e)}")
            return False, f"SMTP delivery failed: {str(e)}"

    @staticmethod
    def send_compliance_reminder(employee, notification):
        """
        Format and send an automated compliance reminder email for an employee.
        """
        subject = f"[Action Required] Compliance Notice: {notification.title}"
        body_text = f"""Dear {employee.employee_name},

This is an automated notice regarding your document compliance status at Enterprise Organization.

----------------------------------------------------------------------
Employee ID    : {employee.employee_id}
Department     : {employee.department}
Notice Title   : {notification.title}
Details        : {notification.message}
Action Required: {notification.action_required}
Due Date       : {notification.due_date if notification.due_date else 'Immediate'}
----------------------------------------------------------------------

Please log in to the Employee Document Portal to complete the required action.

Best regards,
Human Resources & Compliance Department
Enterprise Organization
"""
        return EmailService.send_email(
            to_email=employee.email,
            subject=subject,
            body_text=body_text
        )
