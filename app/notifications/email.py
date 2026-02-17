"""
Notification service for sending emails.
Handles creation, update, and deletion notifications.
"""

import smtplib
import asyncio
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from datetime import datetime
from app.core.config import get_settings
from app.core.logger import logger


settings = get_settings()


class EmailNotificationService:
    """
    Service for sending email notifications.
    Uses async/await for non-blocking operations.
    """
    
    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        body: str,
        html_body: str = None
    ) -> bool:
        """
        Send an email notification.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Plain text email body
            html_body: Optional HTML email body
            
        Returns:
            bool: True if email sent successfully
        """
        try:
            # Run blocking SMTP operations in thread pool
            return await asyncio.to_thread(
                EmailNotificationService._send_email_sync,
                to_email,
                subject,
                body,
                html_body
            )
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
    
    @staticmethod
    def _send_email_sync(
        to_email: str,
        subject: str,
        body: str,
        html_body: str = None
    ) -> bool:
        """
        Synchronous email sending (runs in thread pool).
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Plain text email body
            html_body: Optional HTML email body
            
        Returns:
            bool: True if email sent successfully
        """
        try:
            # Create message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = settings.smtp_from
            msg["To"] = to_email
            
            # Attach plain text part
            msg.attach(MIMEText(body, "plain"))
            
            # Attach HTML part if provided
            if html_body:
                msg.attach(MIMEText(html_body, "html"))
            
            # Send email
            with smtplib.SMTP(settings.smtp_server, settings.smtp_port) as server:
                server.starttls()
                server.login(settings.smtp_user, settings.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
        except Exception as e:
            logger.error(f"SMTP error while sending email to {to_email}: {str(e)}")
            return False
    
    @staticmethod
    def get_role_created_template(role_name: str, created_by: str) -> tuple:
        """
        Get email template for role creation notification.
        
        Args:
            role_name: Name of created role
            created_by: User who created the role
            
        Returns:
            tuple: (subject, plain_body, html_body)
        """
        subject = f"Nuevo Rol Creado: {role_name}"
        
        plain_body = f"""
Notificación: Rol Creado

Un nuevo rol ha sido creado en el sistema:

Nombre del Rol: {role_name}
Creado Por: {created_by}
Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Por favor, revise las configuración de permisos en el sistema.

---
Este es un mensaje automático. No responda a este correo.
        """
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f5f5f5; }}
        .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
        .content {{ background-color: white; padding: 20px; margin: 10px 0; }}
        .footer {{ background-color: #ddd; padding: 10px; text-align: center; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>Notificación: Rol Creado</h2>
        </div>
        <div class="content">
            <p>Un nuevo rol ha sido creado en el sistema:</p>
            <p><strong>Nombre del Rol:</strong> {role_name}</p>
            <p><strong>Creado Por:</strong> {created_by}</p>
            <p><strong>Fecha:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>Por favor, revise la configuración de permisos en el sistema.</p>
        </div>
        <div class="footer">
            <p>Este es un mensaje automático. No responda a este correo.</p>
        </div>
    </div>
</body>
</html>
        """
        
        return subject, plain_body, html_body
    
    @staticmethod
    def get_role_updated_template(role_name: str, updated_by: str, changes: str) -> tuple:
        """
        Get email template for role update notification.
        """
        subject = f"Rol Actualizado: {role_name}"
        
        plain_body = f"""
Notificación: Rol Actualizado

Un rol ha sido actualizado en el sistema:

Nombre del Rol: {role_name}
Actualizado Por: {updated_by}
Cambios: {changes}
Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---
Este es un mensaje automático. No responda a este correo.
        """
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f5f5f5; }}
        .header {{ background-color: #2196F3; color: white; padding: 20px; text-align: center; }}
        .content {{ background-color: white; padding: 20px; margin: 10px 0; }}
        .footer {{ background-color: #ddd; padding: 10px; text-align: center; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>Notificación: Rol Actualizado</h2>
        </div>
        <div class="content">
            <p>Un rol ha sido actualizado en el sistema:</p>
            <p><strong>Nombre del Rol:</strong> {role_name}</p>
            <p><strong>Actualizado Por:</strong> {updated_by}</p>
            <p><strong>Cambios:</strong> {changes}</p>
            <p><strong>Fecha:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        <div class="footer">
            <p>Este es un mensaje automático. No responda a este correo.</p>
        </div>
    </div>
</body>
</html>
        """
        
        return subject, plain_body, html_body
    
    @staticmethod
    def get_user_created_template(user_email: str, created_by: str) -> tuple:
        """
        Get email template for user creation notification.
        """
        subject = f"Nueva Cuenta de Usuario Creada"
        
        plain_body = f"""
Bienvenida

Tu cuenta ha sido creada en el sistema PythonFastAPI:

Email: {user_email}
Creada Por: {created_by}
Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Por favor, accede al sistema con tus credenciales.

---
Este es un mensaje automático. No responda a este correo.
        """
        
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f5f5f5; }}
        .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
        .content {{ background-color: white; padding: 20px; margin: 10px 0; }}
        .footer {{ background-color: #ddd; padding: 10px; text-align: center; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>¡Bienvenida!</h2>
        </div>
        <div class="content">
            <p>Tu cuenta ha sido creada en el sistema PythonFastAPI:</p>
            <p><strong>Email:</strong> {user_email}</p>
            <p><strong>Creada Por:</strong> {created_by}</p>
            <p><strong>Fecha:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>Por favor, accede al sistema con tus credenciales.</p>
        </div>
        <div class="footer">
            <p>Este es un mensaje automático. No responda a este correo.</p>
        </div>
    </div>
</body>
</html>
        """
        
        return subject, plain_body, html_body


notification_service = EmailNotificationService()
