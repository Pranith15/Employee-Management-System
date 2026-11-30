from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Payslip
from .serializers import PayslipSerializer, GeneratePayslipSerializer
from apps.accounts.permissions import IsAdminOrHR

class PayslipViewSet(viewsets.ModelViewSet):
    """ViewSet for managing and generating employee payslips."""
    queryset = Payslip.objects.select_related('employee__user', 'employee__department').all()

    def get_serializer_class(self):
        if self.action == 'create':
            return GeneratePayslipSerializer
        return PayslipSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payslip = serializer.save()
        output_serializer = PayslipSerializer(payslip, context={'request': request})
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

    def get_queryset(self):
        user = self.request.user
        if user.role in ['ADMIN', 'HR']:
            return Payslip.objects.select_related('employee__user', 'employee__department').all()
        if hasattr(user, 'profile'):
            return Payslip.objects.filter(employee=user.profile).select_related('employee__user', 'employee__department')
        return Payslip.objects.none()

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsAdminOrHR()]
        return [permissions.IsAuthenticated()]

    def retrieve(self, request, *args, **kwargs):
        """Allows both admin and the owner employee to retrieve the payslip for printing/viewing."""
        instance = self.get_object()
        if request.user.role not in ['ADMIN', 'HR']:
            if not hasattr(request.user, 'profile') or instance.employee != request.user.profile:
                return Response({'error': 'You do not have permission to view this payslip.'}, status=status.HTTP_403_FORBIDDEN)
        serializer = PayslipSerializer(instance)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_payslips(self, request):
        if not hasattr(request.user, 'profile'):
            return Response([], status=status.HTTP_200_OK)
        payslips = Payslip.objects.filter(employee=request.user.profile)
        serializer = PayslipSerializer(payslips, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
