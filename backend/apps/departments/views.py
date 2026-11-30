from rest_framework import viewsets, permissions
from .models import Department
from .serializers import DepartmentSerializer
from apps.accounts.permissions import IsAdminOrHR

class DepartmentViewSet(viewsets.ModelViewSet):
    """CRUD operations for Departments. Anyone authenticated can read; only Admin/HR can write."""
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsAdminOrHR()]
