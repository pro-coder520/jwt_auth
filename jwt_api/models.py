from multiprocessing.managers import BaseManager
from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid
from django.db import models
from django.utils import timezone
from django.contrib.auth.base_user import BaseUserManager

# Create your models here.

class UserManager(BaseUserManager):
    def create_user(self, email, password=None):
        if not email:
            raise ValueError('The email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password, name):
        name.setdefault('is_superuser', True)
        name.setdefault('role', 'admin')  # Set appropriate role
        
        if name.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, name)

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('student', 'Student'),
        ('lecturer', 'Lecturer'),
        ('staff', 'Staff'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=True)
    identification_no = models.IntegerField(blank=False, null=False, unique=True)
    first_name = models.CharField(blank=False, max_length=30)
    last_name = models.CharField(blank=False, max_length=50)
    email = models.EmailField(unique=True)
    role = models.CharField(default='user', blank=False, max_length=20, choices=ROLE_CHOICES)
    is_email_verified = models.BooleanField(default=False)
    email_verfication_token = models.CharField(max_length=7, unique=True, blank=False, null=False)
    password_reset_token = models.CharField(max_length=7, unique=True, blank=False, null=False)
    password_reset_token_expires = models.DateTimeField(blank=False, null=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    
    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name','identification_no']


    def __str__(self):
        return self.email
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_staff(self):
        return self.role == ['admin', 'staff', 'lecturer']

    def is_student(self):
        return self.role == ['student']
    

class LoginAttempt(models.Model):
    email = models.EmailField()
    ip_address = models.GenericIPAddressField()
    attempted_at = models.DateTimeField(auto_now_add=True)
    successful = models.BooleanField(default=True)

    class Meta:
        ordering = ['-attempted_at']
        indexes = [models.Index(fields=['email', 'ip_address', '-attempted_at'])]

    @classmethod
    def get_recent_attempts(cls, email, ip_address, minutes=5):
        cutoff = timezone.now() - timezone.timedelta(minutes=minutes)
        return cls.objects.filter(
            email=email, 
            ip_address=ip_address,
            attempted_at__gte=cutoff,
            successful=False,
            ).count()
    
    @classmethod
    def is_blocked(cls, email, ip_address, limit=5):
        from django.conf import settings
        limit = getattr(settings, 'LOGIN_ATTEMPT_LIMIT', limit)
        timeout_minutes = getattr(settings, 'LOGIN_ATTEMPT_TIMEOUT', 300) // 60
        return cls.get_recent_attempts(email, ip_address, timeout_minutes) >= limit