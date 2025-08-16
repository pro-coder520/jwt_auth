from django.urls import path
from .views import RegisterView, LoginView, LogoutView,PasswordResetRequestView,PasswordResetConfirmView,EmailVerifyView,ProfileView,AdminUserListView,AdminUserDetailView,AdminLoginAttemptListView,StaffDashboardView

urlpatterns = [
    # User authentication and management
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    
    # Password reset and email verification
    path('password-reset/', PasswordResetRequestView.as_view(), name='password-reset'),
    path('password-reset-confirm/', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),
    path('email-verify/', EmailVerifyView.as_view(), name='email-verify'),
    
    # User profile management
    path('profile/', ProfileView.as_view(), name='profile'),

    # Admin views
    path('admin/users/', AdminUserListView.as_view(), name='admin-user-list'),
    path('admin/users/<int:pk>/', AdminUserDetailView.as_view(), name='admin-user-detail'),
    path('admin/login-attempts/', AdminLoginAttemptListView.as_view(), name='admin-login-attempts'),
    
    # Staff dashboard
    path('staff/dashboard/', StaffDashboardView.as_view(), name='staff-dashboard'),#
    ]