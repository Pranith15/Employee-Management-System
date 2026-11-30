from rest_framework import serializers
import calendar
from .models import Payslip
from apps.employees.models import EmployeeProfile
from apps.accounts.models import ActivityLog

class PayslipSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.full_name', read_only=True)
    employee_email = serializers.CharField(source='employee.email', read_only=True)
    position = serializers.CharField(source='employee.position', read_only=True)
    department_name = serializers.CharField(source='employee.department.name', read_only=True, default='')

    period_display = serializers.CharField(source='period_name', read_only=True)
    basic_salary_formatted = serializers.SerializerMethodField()
    net_salary_formatted = serializers.SerializerMethodField()
    allowances_formatted = serializers.SerializerMethodField()
    deductions_formatted = serializers.SerializerMethodField()

    class Meta:
        model = Payslip
        fields = [
            'id', 'employee', 'employee_name', 'employee_email', 'position', 'department_name',
            'month', 'year', 'period_display', 'basic_salary', 'basic_salary_formatted',
            'allowances', 'allowances_formatted', 'bonuses', 'deductions', 'deductions_formatted',
            'tax_deductions', 'net_salary', 'net_salary_formatted', 'status', 'payment_date', 'created_at'
        ]
        read_only_fields = ['id', 'net_salary', 'created_at']

    def get_basic_salary_formatted(self, obj):
        return f"${int(obj.basic_salary):,}"

    def get_net_salary_formatted(self, obj):
        return f"${int(obj.net_salary):,}"

    def get_allowances_formatted(self, obj):
        return f"+${int(obj.allowances):,}"

    def get_deductions_formatted(self, obj):
        return f"-${int(obj.deductions):,}"


class GeneratePayslipSerializer(serializers.Serializer):
    """Matches the exact 'Generate Monthly Payslip' modal from the video."""
    employee = serializers.PrimaryKeyRelatedField(queryset=EmployeeProfile.objects.all())
    month = serializers.IntegerField(min_value=1, max_value=12)
    year = serializers.IntegerField(min_value=2020, max_value=2050)
    basic_salary = serializers.DecimalField(max_digits=12, decimal_places=2)
    allowances = serializers.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    deductions = serializers.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def validate(self, attrs):
        employee = attrs['employee']
        month = attrs['month']
        year = attrs['year']

        existing = Payslip.objects.filter(employee=employee, month=month, year=year).first()
        if existing:
            month_name = calendar.month_name[month]
            raise serializers.ValidationError(
                f"Payslip for {employee.full_name} for {month_name} {year} has already been generated."
            )
        return attrs

    def create(self, validated_data):
        payslip = Payslip.objects.create(
            employee=validated_data['employee'],
            month=validated_data['month'],
            year=validated_data['year'],
            basic_salary=validated_data['basic_salary'],
            allowances=validated_data.get('allowances', 0.00),
            deductions=validated_data.get('deductions', 0.00),
            status='PAID'
        )

        request = self.context.get('request')
        actor = request.user if request and request.user.is_authenticated else None
        if actor:
            ActivityLog.objects.create(
                user=actor,
                action='PAYSLIP_GENERATED',
                details=f"Generated payslip for {payslip.employee.full_name} for period {payslip.period_name}.",
                ip_address=request.META.get('REMOTE_ADDR')
            )

        return payslip
