from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from .models import User, LoginAttempt

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'password_confirm', 'first_name', 'last_name')

        def validate(self, attrs):
            if attrs['password'] != attrs['password_confirm']:
                raise serializers.ValidationError("Passwords do not match.")
            return attrs

        def create(self, validated_data):
            validated_data.pop('password_confirm')
            user = User.objects.create_user(**validated_data)
            return user
        
class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        request = self.context.get('request')

        if email and password:
            #Check for login attempts
            ip_address = self.get_client_ip(request)
            if LoginAttempt.is_blocked(email, ip_address):
                raise serializers.ValidationError("Too many failed login attempts. Please try again later.")
            user = authenticate(username=email, password=password)
            
            #Record login attempts
            LoginAttempt.objects.create(email=email, ip_address=ip_address, successful=bool(user))

            if not user:
                raise serializers.ValidationError("Invalid credentials. Try again.")

            if not user.is_email_verified():
                raise serializers.ValidationError("Please verify your email before logging in.")

            attrs['user'] = user
        else:
            raise serializers.ValidationError("Your email and password are required.")
        return attrs

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 
                  'identification_no', 
                  'username', 
                  'first_name', 
                  'last_name', 
                  'role', 
                  'is_email_verified', 
                  'created_at',
                  )
        read_only_fields = ('id', 'created_at', 'is_email_verified')

class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

class PasswordResetConfirmSerializer(serializers.Serializer):
    email = serializers.EmailField()
    token = serializers.CharField(max_length=7)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("Passwords do not match.")
        return attrs

    def validate_token(self, value):
        user = User.objects.filter(email=self.initial_data['email']).first()
        if not user or user.password_reset_token != value:
            raise serializers.ValidationError("Invalid password reset token.")
        if user.password_reset_token_expires < timezone.now():
            raise serializers.ValidationError("Password reset token has expired.")
        return value