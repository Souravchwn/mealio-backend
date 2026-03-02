"""Email service for sending notifications."""

import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from loguru import logger

from app.config import settings


async def send_email(
    to_email: str,
    subject: str,
    body: str,
    html: bool = False
) -> bool:
    """
    Send email using SMTP.
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Email body content
        html: Whether body is HTML
        
    Returns:
        bool: True if email sent successfully
    """
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        logger.warning("SMTP credentials not configured, skipping email send")
        return False
    
    try:
        message = MIMEMultipart("alternative")
        message["From"] = settings.SMTP_FROM
        message["To"] = to_email
        message["Subject"] = subject
        
        if html:
            part = MIMEText(body, "html")
        else:
            part = MIMEText(body, "plain")
        
        message.attach(part)
        
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            start_tls=True,
        )
        
        logger.info(f"Email sent successfully to {to_email}")
        return True
    
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        return False


async def send_verification_email(to_email: str, verification_token: str) -> bool:
    """
    Send email verification email.
    
    Args:
        to_email: User email address
        verification_token: Verification token
        
    Returns:
        bool: True if email sent successfully
    """
    subject = f"Verify your {settings.APP_NAME} account"
    
    # In production, this should be your frontend URL
    verification_url = f"http://localhost:3000/verify-email?token={verification_token}"
    
    body = f"""
    <html>
      <body>
        <h2>Welcome to {settings.APP_NAME}!</h2>
        <p>Please verify your email address by clicking the link below:</p>
        <p><a href="{verification_url}">Verify Email</a></p>
        <p>Or copy and paste this link in your browser:</p>
        <p>{verification_url}</p>
        <p>This link will expire in {settings.EMAIL_VERIFICATION_EXPIRE_HOURS} hours.</p>
        <p>If you didn't create an account, please ignore this email.</p>
      </body>
    </html>
    """
    
    return await send_email(to_email, subject, body, html=True)


async def send_password_reset_email(to_email: str, reset_token: str) -> bool:
    """
    Send password reset email.
    
    Args:
        to_email: User email address
        reset_token: Password reset token
        
    Returns:
        bool: True if email sent successfully
    """
    subject = f"Reset your {settings.APP_NAME} password"
    
    # In production, this should be your frontend URL
    reset_url = f"http://localhost:3000/reset-password?token={reset_token}"
    
    body = f"""
    <html>
      <body>
        <h2>Password Reset Request</h2>
        <p>You requested to reset your password. Click the link below to proceed:</p>
        <p><a href="{reset_url}">Reset Password</a></p>
        <p>Or copy and paste this link in your browser:</p>
        <p>{reset_url}</p>
        <p>This link will expire in 1 hour.</p>
        <p>If you didn't request this, please ignore this email.</p>
      </body>
    </html>
    """
    
    return await send_email(to_email, subject, body, html=True)


async def send_welcome_email(to_email: str, full_name: str) -> bool:
    """
    Send welcome email after verification.
    
    Args:
        to_email: User email address
        full_name: User's full name
        
    Returns:
        bool: True if email sent successfully
    """
    subject = f"Welcome to {settings.APP_NAME}!"
    
    body = f"""
    <html>
      <body>
        <h2>Welcome, {full_name}!</h2>
        <p>Your email has been verified successfully.</p>
        <p>You can now start using {settings.APP_NAME} to manage your mess.</p>
        <p>Features available:</p>
        <ul>
          <li>Create or join a mess</li>
          <li>Track meal attendance</li>
          <li>Manage expenses</li>
          <li>View duty rotations</li>
          <li>Monitor inventory</li>
        </ul>
        <p>Get started: <a href="http://localhost:3000/dashboard">Go to Dashboard</a></p>
      </body>
    </html>
    """
    
    return await send_email(to_email, subject, body, html=True)
