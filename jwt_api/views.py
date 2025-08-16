from django.shortcuts import render
from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import logout
from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import User, LoginAttempt
from .serializers import (
    UserLoginSerializer, 
    UserRegistrationSerializer, 
    UserSerializer, 
    PasswordResetConfirmSerializer, 
    PasswordResetRequestSerializer
    )
from .permissions import (IsAdminUser, 
                          IsOwnerOrAdmin, 
                          IsStaffUser, 
                          )
from .utils import send_password_reset_email, send_verification_email

class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            send_verification_email(user, request)
            return Response({
                'message': "You've been registered successfully. Please check email for verification.",
                'user_id': User.id
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(User)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class LogoutView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({
                'message': 'Logged out successfully.'
            })
        except Exception as e:
            return Response({'error': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)
        
    
class EmailVerifyView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        
        token = request.GET.get('token')
        if not token:
            return Response({'error': 'Token is required.'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user = User.objects.get(email_verification_token=token)
            user.is_email_verified = True
            user.email_verification_token == None
            user.save()
            return Response({'message': 'Emailverified successfully.'})
        except Exception as e:
            return Response({'error': 'Invalid token'}, status=status.HTTP_400_BAD_REQUEST)
        
class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            try:
                User.objects.get(email=email)
                send_password_reset_email(User, request)
                return Response({'message': 'Password rest email sent'})
            except User.DoesNotExist:
                return Response({'message': 'Password reset email sent'})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        if serializer.is_valid():
            token = serializer.validated_data['token']
            password = serializer.validated_data['password']

            try:
                user = User.objects.get(
                    password_reset_token=token,
                    password_reset_token_expires__gt = timezone.now()
                    )
                user.set_password(password)
                user.password_reset_token = None
                user.password_reset_token_expires = None
                user.save()
                return Response({'message': 'Password reset successfully.'})
            except User.DoesNotExist:
                return Response({'error': 'Invalid or expired token.'}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = UserSerializer(user)
        return Response(serializer.data)

    def put(self, request):
        user = request.user
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


#Admin-only views
class AdminUserListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = User.objects.all()
    serializer_class = UserSerializer

class AdminUserDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdminUser | IsOwnerOrAdmin]
    queryset = User.objects.all()
    serializer_class = UserSerializer

class AdminLoginAttemptListView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        attempts = LoginAttempt.objects.all()[:100]
        data = []
        for attempt in attempts:
            data.append({
                'email': attempt.email,
                'ip_address': attempt.ip_address,
                'attempted_at': attempt.attempted_at.strftime('%Y-%m-%d %H:%M:%S'),
                'successful': attempt.successful
            })
        return Response(data)

#Staff-only views
class StaffUserListView(generics.ListAPIView):
    permission_classes = [IsStaffUser]
    queryset = User.objects.filter(role='staff')
    serializer_class = UserSerializer

class StaffDashboardView(APIView):
    permission_classes = [IsStaffUser]

    def get(self, request):
        user_count = User.objects.count()
        active_users = User.objects.filter(is_active=True).count()
        recent_registrations = User.objects.filter(date_joined__gte=timezone.now() - timezone.timedelta(days=30)).count()
        return Response({
            'total_users': user_count,
            'active_users': active_users,
            'recent_registrations': recent_registrations,
        })