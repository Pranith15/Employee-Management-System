from rest_framework import permissions

class IsAdminRole(permissions.BasePermission):
    """Allows access only to users with the ADMIN role."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'ADMIN')


class IsAdminOrHR(permissions.BasePermission):
    """Allows access to users with ADMIN or HR roles."""
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['ADMIN', 'HR']
        )


class IsEmployeeRole(permissions.BasePermission):
    """Allows access to users with the EMPLOYEE role."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'EMPLOYEE')


class IsOwnerOrAdmin(permissions.BasePermission):
    """Object-level permission to allow owners of an object or Admins/HR to view or edit."""
    def has_object_permission(self, request, view, obj):
        if request.user.role in ['ADMIN', 'HR']:
            return True
        # If object has user attribute
        if hasattr(obj, 'user'):
            return obj.user == request.user
        # If object has employee attribute with user
        if hasattr(obj, 'employee') and hasattr(obj.employee, 'user'):
            return obj.employee.user == request.user
        return False
