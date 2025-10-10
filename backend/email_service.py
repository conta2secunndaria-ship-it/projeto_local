"""
Robust email service with retry mechanism and queue
"""
import smtplib
import time
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.mime.text import MIMEText
from typing import List, Optional
from datetime import datetime, timedelta
from .config import settings
from .database import get_db_cursor

# SendGrid imports
try:
    import sendgrid
    from sendgrid.helpers.mail import Mail, Email, To, Content, Attachment, FileContent, FileName, FileType, Disposition
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False


class EmailService:
    """Email service with retry and queue management"""
    
    @staticmethod
    def queue_email(
        to_email: str,
        subject: str,
        body: str,
        attachment_path: Optional[str] = None,
        cnpj: Optional[str] = None,
        max_attempts: int = 3,
        schedule_delay_seconds: int = 0
    ) -> int:
        """
        Queue an email for sending
        
        Returns:
            email_queue id
        """
        scheduled_at = None
        if schedule_delay_seconds > 0:
            scheduled_at = datetime.utcnow() + timedelta(seconds=schedule_delay_seconds)
        
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                INSERT INTO email_queue 
                (to_email, subject, body, attachment_path, cnpj, max_attempts, scheduled_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (to_email, subject, body, attachment_path, cnpj, max_attempts, scheduled_at)
            )
            return cur.lastrowid
    
    @staticmethod
    def send_email_now(
        to_email: str,
        subject: str,
        body: str,
        attachment_path: Optional[str] = None,
        attachment_data: Optional[bytes] = None,
        attachment_name: Optional[str] = None
    ) -> tuple[bool, Optional[str]]:
        """
        Send email immediately (not queued)
        
        Returns:
            (success: bool, error: Optional[str])
        """
        # Try SendGrid first if available and configured
        if SENDGRID_AVAILABLE and settings.SENDGRID_API_KEY:
            return EmailService._send_via_sendgrid(
                to_email, subject, body, attachment_path, attachment_data, attachment_name
            )
        
        # Fallback to SMTP
        if not settings.SMTP_HOST:
            return False, "Nem SendGrid nem SMTP configurados"
        
        return EmailService._send_via_smtp(
            to_email, subject, body, attachment_path, attachment_data, attachment_name
        )
    
    @staticmethod
    def _send_via_sendgrid(
        to_email: str,
        subject: str,
        body: str,
        attachment_path: Optional[str] = None,
        attachment_data: Optional[bytes] = None,
        attachment_name: Optional[str] = None
    ) -> tuple[bool, Optional[str]]:
        """Send email via SendGrid API"""
        try:
            sg = sendgrid.SendGridAPIClient(api_key=settings.SENDGRID_API_KEY)
            
            # Create email
            from_email = Email(settings.EMAIL_FROM, settings.EMAIL_FROM_NAME)
            to_email_obj = To(to_email)
            content = Content("text/plain", body)
            
            mail = Mail(from_email, to_email_obj, subject, content)
            
            # Add attachment if provided
            if attachment_data and attachment_name:
                encoded_file = base64.b64encode(attachment_data).decode()
                attachment = Attachment(
                    FileContent(encoded_file),
                    FileName(attachment_name),
                    FileType('application/pdf'),
                    Disposition('attachment')
                )
                mail.attachment = attachment
            elif attachment_path:
                try:
                    with open(attachment_path, 'rb') as f:
                        file_data = f.read()
                        encoded_file = base64.b64encode(file_data).decode()
                        import os
                        filename = os.path.basename(attachment_path)
                        attachment = Attachment(
                            FileContent(encoded_file),
                            FileName(filename),
                            FileType('application/pdf'),
                            Disposition('attachment')
                        )
                        mail.attachment = attachment
                except Exception as e:
                    return False, f"Erro ao anexar arquivo: {str(e)}"
            
            # Send email
            response = sg.send(mail)
            
            if response.status_code in [200, 201, 202]:
                return True, None
            else:
                return False, f"SendGrid error: {response.status_code} - {response.body}"
                
        except Exception as e:
            return False, f"Erro SendGrid: {str(e)}"
    
    @staticmethod
    def _send_via_smtp(
        to_email: str,
        subject: str,
        body: str,
        attachment_path: Optional[str] = None,
        attachment_data: Optional[bytes] = None,
        attachment_name: Optional[str] = None
    ) -> tuple[bool, Optional[str]]:
        """Send email via SMTP (fallback)"""
        try:
            msg = MIMEMultipart()
            msg['From'] = settings.EMAIL_FROM
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach file
            if attachment_data and attachment_name:
                pdf_part = MIMEApplication(attachment_data, _subtype='pdf')
                pdf_part.add_header('Content-Disposition', 'attachment', filename=attachment_name)
                msg.attach(pdf_part)
            elif attachment_path:
                try:
                    with open(attachment_path, 'rb') as f:
                        pdf_part = MIMEApplication(f.read(), _subtype='pdf')
                        import os
                        filename = os.path.basename(attachment_path)
                        pdf_part.add_header('Content-Disposition', 'attachment', filename=filename)
                        msg.attach(pdf_part)
                except Exception as e:
                    return False, f"Erro ao anexar arquivo: {str(e)}"
            
            # Send via SMTP
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15)
            if settings.SMTP_TLS:
                server.starttls()
            if settings.SMTP_USER and settings.SMTP_PASS:
                server.login(settings.SMTP_USER, settings.SMTP_PASS)
            server.sendmail(settings.EMAIL_FROM, [to_email], msg.as_string())
            server.quit()
            
            return True, None
            
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def process_queue(limit: int = 10) -> int:
        """
        Process pending emails in queue
        
        Returns:
            Number of emails processed
        """
        processed = 0
        
        with get_db_cursor() as (conn, cur):
            # Get pending emails
            cur.execute(
                """
                SELECT id, to_email, subject, body, attachment_path, cnpj, 
                       attempts, max_attempts
                FROM email_queue
                WHERE status IN ('pending', 'retry')
                  AND attempts < max_attempts
                  AND (scheduled_at IS NULL OR scheduled_at <= NOW())
                ORDER BY created_at ASC
                LIMIT %s
                FOR UPDATE
                """,
                (limit,)
            )
            emails = cur.fetchall()
            
            for email in emails:
                email_id = email['id']
                
                # Attempt to send
                success, error = EmailService.send_email_now(
                    to_email=email['to_email'],
                    subject=email['subject'],
                    body=email['body'],
                    attachment_path=email['attachment_path']
                )
                
                # Update status
                if success:
                    cur.execute(
                        """
                        UPDATE email_queue
                        SET status = 'sent', sent_at = NOW(), updated_at = NOW()
                        WHERE id = %s
                        """,
                        (email_id,)
                    )
                    processed += 1
                else:
                    new_attempts = email['attempts'] + 1
                    new_status = 'failed' if new_attempts >= email['max_attempts'] else 'retry'
                    
                    # Exponential backoff for retry
                    schedule_delay = 60 * (2 ** new_attempts)  # 2min, 4min, 8min...
                    scheduled_at = datetime.utcnow() + timedelta(seconds=schedule_delay)
                    
                    cur.execute(
                        """
                        UPDATE email_queue
                        SET status = %s, attempts = %s, last_error = %s,
                            scheduled_at = %s, updated_at = NOW()
                        WHERE id = %s
                        """,
                        (new_status, new_attempts, error, scheduled_at, email_id)
                    )
            
            conn.commit()
        
        return processed
    
    @staticmethod
    def get_queue_stats() -> dict:
        """Get email queue statistics"""
        with get_db_cursor() as (conn, cur):
            cur.execute("""
                SELECT 
                    status,
                    COUNT(*) as count
                FROM email_queue
                GROUP BY status
            """)
            rows = cur.fetchall()
            
            stats = {row['status']: row['count'] for row in rows}
            
            # Add pending count that's ready to send
            cur.execute("""
                SELECT COUNT(*) as count
                FROM email_queue
                WHERE status IN ('pending', 'retry')
                  AND attempts < max_attempts
                  AND (scheduled_at IS NULL OR scheduled_at <= NOW())
            """)
            ready_count = cur.fetchone()
            stats['ready_to_send'] = ready_count['count'] if ready_count else 0
            
            return stats
    
    @staticmethod
    def retry_failed_email(email_id: int) -> bool:
        """Manually retry a failed email"""
        with get_db_cursor() as (conn, cur):
            cur.execute(
                """
                UPDATE email_queue
                SET status = 'pending', attempts = 0, scheduled_at = NULL, updated_at = NOW()
                WHERE id = %s AND status = 'failed'
                """,
                (email_id,)
            )
            return cur.rowcount > 0

