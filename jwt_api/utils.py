import secrets
import string
from urllib import request
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

from jwt_api.models import User
from jwt_api.serializers import PasswordResetConfirmSerializer

def generate_random_token(length=7):
    """Generate a random token"""
    return ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(length))

def send_verification_email():
    """Send verification email"""
    token = generate_random_token()
    User.email_verfication_token = token
    User.save()

    #Build verification URL
    verify_url = request.build_absolute_uri(
        reverse('email-verify') + f'?token = {token}'
        )
    
    subject = 'Please verify your email address.'
    message = f'''Hello {User.first_name},
    Please click the link below to verify your email address:
    {verify_url}.

    This link will expire in 24 hours.
    
    If you didn't create an account, kindly ignore this email.
    
    Best wishes,
    Bitwise.
    '''

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [User.email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Failed to send verification email: {e}")


def send_password_reset_email():
    """Send a password reset email to the user."""
    token = generate_random_token()
    User.password_reset_token = token 
    User.password_reset_token_expires = timezone.now() + timedelta(hours=1)
    User.save()

    #Build password reset URL
    reset_url = request.build_absolute_uri(
        reverse('reset-password') +f'?token = {token}'
        )
    
    subject = 'Reset your password.'
    message = f'''Hello {User.first_name},
    You requested a password reset. Please click the link below to reset your password:
    {reset_url}
    
    This link will expire in 1 hour.
    
    If you didn't request this, please ignore this mail.
    
    Best regards,
    Bitwise.
    '''

    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [User.email],
            fail_silently=False,
        )
    except Exception as e:
        print(f"Failed to send password reset email.")