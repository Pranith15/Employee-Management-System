from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Q
from .models import EmployeeProfile
from .serializers import EmployeeListSerializer, EmployeeCreateSerializer
from apps.accounts.permissions import IsAdminOrHR
from apps.accounts.models import ActivityLog

class EmployeeViewSet(viewsets.ModelViewSet):
    """Viewset for Employee management."""
    queryset = EmployeeProfile.objects.select_related('user', 'department').all()
    serializer_class = EmployeeListSerializer

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated(), IsAdminOrHR()]

    def get_serializer_class(self):
        if self.action == 'create':
            return EmployeeCreateSerializer
        return EmployeeListSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile = serializer.save()
        output_serializer = EmployeeListSerializer(profile, context={'request': request})
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Search filter
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(user__email__icontains=search) |
                Q(position__icontains=search) |
                Q(employee_id__icontains=search)
            )

        # Department filter
        department = self.request.query_params.get('department')
        if department and department != 'ALL':
            queryset = queryset.filter(department_id=department)

        # Status filter
        status_param = self.request.query_params.get('status')
        if status_param:
            queryset = queryset.filter(employment_status=status_param)

        return queryset

    def perform_destroy(self, instance):
        # Soft-delete: set status to DELETED (as observed in video)
        instance.employment_status = 'DELETED'
        instance.save()
        ActivityLog.objects.create(
            user=self.request.user,
            action='EMPLOYEE_DELETED',
            details=f"Deactivated/Deleted employee {instance.employee_id} ({instance.user.email}).",
            ip_address=self.request.META.get('REMOTE_ADDR')
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAdminOrHR])
    def restore(self, request, pk=None):
        profile = self.get_object()
        profile.employment_status = 'ACTIVE'
        profile.save()
        return Response({'message': f'Employee {profile.employee_id} restored to ACTIVE.'}, status=status.HTTP_200_OK)
