from rest_framework.permissions import BasePermission

class IsAdminUser(BasePermission):
    """
    Custom permission to only allow admin users.
    """
    def has_permission(self, request, view):
        # Check if user exists and is authenticated first
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check if user has the is_admin method and call it safely
        if hasattr(request.user, 'is_admin') and callable(request.user.is_admin):
            return request.user.is_admin()
        
        # Fallback: check if user has admin role directly
        if hasattr(request.user, 'role'):
            return request.user.role == 'admin'
        
        # Final fallback: use Django's built-in is_superuser
        return getattr(request.user, 'is_superuser', False)

class IsStaffUser(BasePermission):
    """
    Custom permission to allow admin, staff.
    """
    def has_permission(self, request, view):
        # Check if user exists and is authenticated first
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check if user has the is_staff_member method and call it safely
        if hasattr(request.user, 'is_staff') and callable(request.user.is_staff):
            return request.user.is_staff()
        
        # Fallback: check role directly
        if hasattr(request.user, 'role'):
            return request.user.role in ['admin', 'staff']
        
        # Final fallback: use Django's built-in is_staff or is_superuser
        return getattr(request.user, 'is_staff', False) or getattr(request.user, 'is_superuser', False)

class IsOwnerOrAdmin(BasePermission):
    """
    Custom permission to only allow owners of an object or admin users.
    """
    def has_permission(self, request, view):
        # Basic authentication check for list views
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Check if user exists and is authenticated first
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Check if user is the owner of the object
        is_owner = False
        if hasattr(obj, 'user'):
            is_owner = obj.user == request.user
        elif hasattr(obj, 'owner'):
            is_owner = obj.owner == request.user
        else:
            # If obj is a User object itself
            is_owner = obj == request.user
        
        # Check if user is admin
        is_admin = False
        if hasattr(request.user, 'is_admin') and callable(request.user.is_admin):
            is_admin = request.user.is_admin()
        elif hasattr(request.user, 'role'):
            is_admin = request.user.role == 'admin'
        else:
            is_admin = getattr(request.user, 'is_superuser', False)
        
        return is_owner or is_admin

class IsTeacherOrAdmin(BasePermission):
    """
    Custom permission to allow lecturers and admin users.
    """
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        if hasattr(request.user, 'role'):
            return request.user.role in ['admin', 'lecturer']
        
        return getattr(request.user, 'is_superuser', False)

class IsStudentOwnerOrStaff(BasePermission):
    """
    Custom permission for student-related objects.
    Students can only access their own data, staff can access all.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Staff members (admin, staff) can access everything
        if hasattr(request.user, 'role'):
            if request.user.role in ['admin', 'staff']:
                return True
            
            # Students can only access their own objects
            if request.user.role == 'student':
                if hasattr(obj, 'student'):
                    return obj.student == request.user
                elif hasattr(obj, 'user'):
                    return obj.user == request.user
                else:
                    return obj == request.user
        
        # Fallback for superusers
        return getattr(request.user, 'is_superuser', False)