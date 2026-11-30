from rest_framework import views, permissions, status
from rest_framework.response import Response
from django.utils import timezone
from .permissions import IsAdminOrHR, IsEmployeeRole

class AdminDashboardStatsView(views.APIView):
    """Provides key summary metrics for Admin Dashboard matching video."""
    permission_classes = [permissions.IsAuthenticated, IsAdminOrHR]

    def get(self, request):
        from apps.employees.models import EmployeeProfile
        from apps.departments.models import Department
        from apps.attendance.models import Attendance
        from apps.leave_management.models import LeaveRequest
        from apps.payroll.models import Payslip
        from django.db.models import Sum

        today = timezone.localdate()

        total_employees = EmployeeProfile.objects.exclude(employment_status='DELETED').count()
        departments_count = Department.objects.count()
        today_attendance = Attendance.objects.filter(date=today, check_in__isnull=False).count()
        pending_leaves = LeaveRequest.objects.filter(status='PENDING').count()

        # Additional summary metrics
        current_year = today.year
        current_month = today.month
        monthly_payroll = Payslip.objects.filter(year=current_year, month=current_month).aggregate(
            total=Sum('net_salary')
        )['total'] or 0.00

        return Response({
            'total_employees': total_employees,
            'departments_count': departments_count,
            'today_attendance': today_attendance,
            'pending_leaves': pending_leaves,
            'monthly_payroll': float(monthly_payroll),
        }, status=status.HTTP_200_OK)


class EmployeeDashboardStatsView(views.APIView):
    """Provides personalized metrics for Employee Dashboard matching video."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from apps.attendance.models import Attendance
        from apps.leave_management.models import LeaveRequest
        from apps.payroll.models import Payslip

        user = request.user
        if not hasattr(user, 'profile'):
            return Response({'error': 'No employee profile associated with this account.'}, status=status.HTTP_404_NOT_FOUND)

        profile = user.profile
        today = timezone.localdate()

        # Days present in the current month
        days_present = Attendance.objects.filter(
            employee=profile,
            date__year=today.year,
            date__month=today.month,
            check_in__isnull=False
        ).count()

        # Pending leaves
        pending_leaves = LeaveRequest.objects.filter(
            employee=profile,
            status='PENDING'
        ).count()

        # Latest payslip
        latest_payslip = Payslip.objects.filter(employee=profile).order_by('-year', '-month').first()
        latest_payslip_amount = float(latest_payslip.net_salary) if latest_payslip else float(profile.basic_salary + profile.allowances - profile.deductions)

        return Response({
            'days_present': days_present,
            'pending_leaves': pending_leaves,
            'latest_payslip': latest_payslip_amount,
            'profile': {
                'first_name': user.first_name,
                'last_name': user.last_name,
                'full_name': user.full_name,
                'position': profile.position,
                'department': profile.department.name if profile.department else 'General',
            }
        }, status=status.HTTP_200_OK)
