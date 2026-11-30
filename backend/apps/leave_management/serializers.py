from rest_framework import serializers
from django.utils import timezone
from .models import LeaveType, LeaveBalance, LeaveRequest

class LeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveType
        fields = ['id', 'name', 'code', 'description', 'default_days_per_year']


class LeaveBalanceSerializer(serializers.ModelSerializer):
    leave_type_name = serializers.CharField(source='leave_type.name', read_only=True)
    leave_type_code = serializers.CharField(source='leave_type.code', read_only=True)

    class Meta:
        model = LeaveBalance
        fields = ['id', 'leave_type', 'leave_type_name', 'leave_type_code', 'year', 'total_days', 'used_days', 'available_days']


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_id_code = serializers.CharField(source='employee.employee_id', read_only=True)
    type_name = serializers.CharField(source='leave_type.name', read_only=True)
    type_code = serializers.CharField(source='leave_type.code', read_only=True)
    dates_display = serializers.SerializerMethodField()

    class Meta:
        model = LeaveRequest
        fields = [
            'id', 'employee', 'employee_name', 'employee_id_code', 'leave_type',
            'type_name', 'type_code', 'start_date', 'end_date', 'dates_display',
            'total_days', 'reason', 'status', 'admin_remarks', 'created_at'
        ]
        read_only_fields = ['id', 'employee', 'total_days', 'status', 'created_at']

    def get_dates_display(self, obj):
        if obj.start_date == obj.end_date:
            return obj.start_date.strftime('%b %d, %Y')
        return f"{obj.start_date.strftime('%b %d')} - {obj.end_date.strftime('%b %d, %Y')}"


class LeaveApplySerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveRequest
        fields = ['leave_type', 'start_date', 'end_date', 'reason']

    def validate(self, attrs):
        start_date = attrs['start_date']
        end_date = attrs['end_date']

        if start_date > end_date:
            raise serializers.ValidationError({"end_date": "End date cannot be prior to start date."})

        total_days = (end_date - start_date).days + 1
        attrs['total_days'] = total_days

        request = self.context.get('request')
        profile = request.user.profile

        # Check overlapping pending or approved leaves
        overlap = LeaveRequest.objects.filter(
            employee=profile,
            status__in=['PENDING', 'APPROVED'],
            start_date__lte=end_date,
            end_date__gte=start_date
        ).exists()

        if overlap:
            raise serializers.ValidationError("You already have an active or pending leave request during these dates.")

        # Check available balance
        leave_type = attrs['leave_type']
        year = start_date.year
        balance = LeaveBalance.objects.filter(employee=profile, leave_type=leave_type, year=year).first()

        if balance and balance.available_days < total_days:
            raise serializers.ValidationError(
                f"Insufficient leave balance. You have {balance.available_days} days available, but requested {total_days} days."
            )

        return attrs

    def create(self, validated_data):
        profile = self.context['request'].user.profile
        return LeaveRequest.objects.create(
            employee=profile,
            status='PENDING',
            **validated_data
        )
