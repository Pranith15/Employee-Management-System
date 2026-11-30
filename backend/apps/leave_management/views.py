from rest_framework import viewsets, permissions, status, views
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import LeaveType, LeaveBalance, LeaveRequest
from .serializers import LeaveTypeSerializer, LeaveBalanceSerializer, LeaveRequestSerializer, LeaveApplySerializer
from apps.accounts.permissions import IsAdminOrHR
from apps.accounts.models import ActivityLog

class LeaveRequestViewSet(viewsets.ModelViewSet):
    """Handles leave listing, applications, approvals, and rejections."""
    queryset = LeaveRequest.objects.select_related('employee__user', 'leave_type').all()

    def get_serializer_class(self):
        if self.action == 'create':
            return LeaveApplySerializer
        return LeaveRequestSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role in ['ADMIN', 'HR']:
            return LeaveRequest.objects.select_related('employee__user', 'leave_type').all()
        if hasattr(user, 'profile'):
            return LeaveRequest.objects.filter(employee=user.profile).select_related('employee__user', 'leave_type')
        return LeaveRequest.objects.none()

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_leaves(self, request):
        """Returns employee leave balances and history matching video cards."""
        if not hasattr(request.user, 'profile'):
            return Response({'error': 'No employee profile associated.'}, status=status.HTTP_400_BAD_REQUEST)

        profile = request.user.profile
        current_year = timezone.now().year

        balances = LeaveBalance.objects.filter(employee=profile, year=current_year).select_related('leave_type')
        
        # Build balance stats: Sick Leave (X taken), Casual Leave (Y taken), Annual Leave (Z taken)
        balance_dict = {'SICK': 0, 'CASUAL': 0, 'ANNUAL': 0}
        for b in balances:
            code = b.leave_type.code.upper()
            balance_dict[code] = b.used_days

        requests_history = LeaveRequest.objects.filter(employee=profile).select_related('leave_type')

        return Response({
            'balances': {
                'sick_taken': balance_dict.get('SICK', 0),
                'casual_taken': balance_dict.get('CASUAL', 0),
                'annual_taken': balance_dict.get('ANNUAL', 0),
            },
            'detailed_balances': LeaveBalanceSerializer(balances, many=True).data,
            'history': LeaveRequestSerializer(requests_history, many=True).data
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=['patch'], permission_classes=[IsAdminOrHR])
    def approve(self, request, pk=None):
        """Admin approves leave request."""
        leave_req = self.get_object()
        if leave_req.status != 'PENDING':
            return Response({'error': f'Request is already {leave_req.status}.'}, status=status.HTTP_400_BAD_REQUEST)

        leave_req.status = 'APPROVED'
        leave_req.reviewed_by = request.user
        leave_req.reviewed_at = timezone.now()
        leave_req.admin_remarks = request.data.get('remarks', 'Approved by Admin')
        leave_req.save()

        # Update leave balance
        year = leave_req.start_date.year
        balance, _ = LeaveBalance.objects.get_or_create(
            employee=leave_req.employee,
            leave_type=leave_req.leave_type,
            year=year,
            defaults={'total_days': leave_req.leave_type.default_days_per_year}
        )
        balance.used_days += leave_req.total_days
        balance.save()

        ActivityLog.objects.create(
            user=request.user,
            action='LEAVE_APPROVED',
            details=f"Approved leave for {leave_req.employee.full_name} ({leave_req.total_days} days).",
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({'message': 'Leave approved successfully.', 'data': LeaveRequestSerializer(leave_req).data})

    @action(detail=True, methods=['patch'], permission_classes=[IsAdminOrHR])
    def reject(self, request, pk=None):
        """Admin rejects leave request."""
        leave_req = self.get_object()
        if leave_req.status != 'PENDING':
            return Response({'error': f'Request is already {leave_req.status}.'}, status=status.HTTP_400_BAD_REQUEST)

        leave_req.status = 'REJECTED'
        leave_req.reviewed_by = request.user
        leave_req.reviewed_at = timezone.now()
        leave_req.admin_remarks = request.data.get('remarks', 'Rejected by Admin')
        leave_req.save()

        ActivityLog.objects.create(
            user=request.user,
            action='LEAVE_REJECTED',
            details=f"Rejected leave for {leave_req.employee.full_name}.",
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({'message': 'Leave rejected.', 'data': LeaveRequestSerializer(leave_req).data})


class LeaveTypeListView(views.APIView):
    """List available leave types."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        types = LeaveType.objects.all()
        return Response(LeaveTypeSerializer(types, many=True).data, status=status.HTTP_200_OK)
