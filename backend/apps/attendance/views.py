from rest_framework import views, permissions, status
from rest_framework.response import Response
from django.utils import timezone
from datetime import time, datetime, date
from django.db.models import Avg
from .models import Attendance
from .serializers import AttendanceSerializer
from apps.accounts.permissions import IsAdminOrHR
from apps.accounts.models import ActivityLog

class ClockInView(views.APIView):
    """Employee Clock-In Endpoint."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if not hasattr(request.user, 'profile'):
            return Response({'error': 'No employee profile associated.'}, status=status.HTTP_400_BAD_REQUEST)

        profile = request.user.profile
        today = timezone.localdate()
        current_time = timezone.localtime().time()

        # Check if already clocked in today
        existing = Attendance.objects.filter(employee=profile, date=today).first()
        if existing and existing.check_in:
            return Response({'error': 'You have already clocked in today.'}, status=status.HTTP_400_BAD_REQUEST)

        # Standard work start time is 09:30 AM
        standard_start = time(9, 30, 0)
        attendance_status = 'LATE' if current_time > standard_start else 'ON_TIME'

        record, _ = Attendance.objects.get_or_create(
            employee=profile,
            date=today,
            defaults={
                'check_in': current_time,
                'status': attendance_status,
                'day_type': 'IN_PROGRESS'
            }
        )
        if not record.check_in:
            record.check_in = current_time
            record.status = attendance_status
            record.day_type = 'IN_PROGRESS'
            record.save()

        ActivityLog.objects.create(
            user=request.user,
            action='CLOCK_IN',
            details=f"Clocked in at {current_time.strftime('%I:%M %p')} ({attendance_status}).",
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({
            'message': 'Successfully clocked in!',
            'data': AttendanceSerializer(record).data
        }, status=status.HTTP_200_OK)


class ClockOutView(views.APIView):
    """Employee Clock-Out Endpoint."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if not hasattr(request.user, 'profile'):
            return Response({'error': 'No employee profile associated.'}, status=status.HTTP_400_BAD_REQUEST)

        profile = request.user.profile
        today = timezone.localdate()
        current_time = timezone.localtime().time()

        record = Attendance.objects.filter(employee=profile, date=today).first()
        if not record or not record.check_in:
            return Response({'error': 'You have not clocked in today yet.'}, status=status.HTTP_400_BAD_REQUEST)

        if record.check_out:
            return Response({'error': 'You have already clocked out today.'}, status=status.HTTP_400_BAD_REQUEST)

        record.check_out = current_time
        record.working_hours = record.calculate_hours()
        record.day_type = 'FULL_DAY' if record.working_hours >= 4.0 else 'HALF_DAY'
        record.save()

        ActivityLog.objects.create(
            user=request.user,
            action='CLOCK_OUT',
            details=f"Clocked out at {current_time.strftime('%I:%M %p')}. Working hours: {record.working_hours}h.",
            ip_address=request.META.get('REMOTE_ADDR')
        )

        return Response({
            'message': 'Successfully clocked out!',
            'data': AttendanceSerializer(record).data
        }, status=status.HTTP_200_OK)


class MyAttendanceView(views.APIView):
    """Retrieves personal attendance metrics and recent activity for the employee."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not hasattr(request.user, 'profile'):
            return Response({'error': 'No employee profile associated.'}, status=status.HTTP_400_BAD_REQUEST)

        profile = request.user.profile
        today = timezone.localdate()

        # Metrics
        current_month_attendances = Attendance.objects.filter(
            employee=profile,
            date__year=today.year,
            date__month=today.month,
            check_in__isnull=False
        )
        days_present = current_month_attendances.count()
        late_arrivals = current_month_attendances.filter(status='LATE').count()

        completed_records = current_month_attendances.filter(working_hours__gt=0)
        avg_hours = completed_records.aggregate(avg=Avg('working_hours'))['avg'] or 8.5

        # Check today status
        today_record = Attendance.objects.filter(employee=profile, date=today).first()
        is_clocked_in = bool(today_record and today_record.check_in)
        is_clocked_out = bool(today_record and today_record.check_out)

        # Recent activities (last 30 records)
        history = Attendance.objects.filter(employee=profile).order_by('-date', '-check_in')[:30]

        return Response({
            'metrics': {
                'days_present': days_present,
                'late_arrivals': late_arrivals,
                'avg_work_hours': f"{round(avg_hours, 1)} Hrs",
                'is_clocked_in': is_clocked_in,
                'is_clocked_out': is_clocked_out,
            },
            'recent_activity': AttendanceSerializer(history, many=True).data
        }, status=status.HTTP_200_OK)


class AdminAttendanceListView(views.APIView):
    """Admin view of all attendance records across the organization."""
    permission_classes = [permissions.IsAuthenticated, IsAdminOrHR]

    def get(self, request):
        queryset = Attendance.objects.select_related('employee__user', 'employee__department').all().order_by('-date')

        # Filter by date
        date_param = request.query_params.get('date')
        if date_param:
            queryset = queryset.filter(date=date_param)

        # Filter by department
        department_param = request.query_params.get('department')
        if department_param and department_param != 'ALL':
            queryset = queryset.filter(employee__department_id=department_param)

        serializer = AttendanceSerializer(queryset[:100], many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
