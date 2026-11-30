from rest_framework import serializers
from django.utils import timezone
from datetime import datetime, date
from .models import Attendance

class AttendanceSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_id_code = serializers.CharField(source='employee.employee_id', read_only=True)
    department_name = serializers.CharField(source='employee.department.name', read_only=True, default='')

    formatted_date = serializers.SerializerMethodField()
    formatted_check_in = serializers.SerializerMethodField()
    formatted_check_out = serializers.SerializerMethodField()
    display_working_hours = serializers.SerializerMethodField()

    class Meta:
        model = Attendance
        fields = [
            'id', 'employee', 'employee_name', 'employee_id_code', 'department_name',
            'date', 'formatted_date', 'check_in', 'formatted_check_in',
            'check_out', 'formatted_check_out', 'working_hours', 'display_working_hours',
            'status', 'day_type', 'notes', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_formatted_date(self, obj):
        return obj.date.strftime('%b %d, %Y') if obj.date else ''

    def get_formatted_check_in(self, obj):
        return obj.check_in.strftime('%I:%M %p') if obj.check_in else '-'

    def get_formatted_check_out(self, obj):
        return obj.check_out.strftime('%I:%M %p') if obj.check_out else '-'

    def get_display_working_hours(self, obj):
        if obj.check_in and not obj.check_out:
            now_time = timezone.localtime().time()
            today = timezone.localdate()
            if obj.date == today:
                t1 = datetime.combine(date.min, obj.check_in)
                t2 = datetime.combine(date.min, now_time)
                diff = max(0, int((t2 - t1).total_seconds()))
                hours = diff // 3600
                mins = (diff % 3600) // 60
                return f"{hours}h {mins}m (ongoing)"
        if obj.working_hours > 0:
            return f"{float(obj.working_hours)} Hrs"
        return "-"
