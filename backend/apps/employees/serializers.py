from rest_framework import serializers
from django.db import transaction
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import EmployeeProfile
from apps.departments.models import Department
from apps.accounts.models import ActivityLog

User = get_user_model()

class EmployeeListSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    full_name = serializers.CharField(read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    initials = serializers.CharField(read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True, default='')

    class Meta:
        model = EmployeeProfile
        fields = [
            'id', 'user_id', 'employee_id', 'first_name', 'last_name', 'full_name',
            'email', 'initials', 'position', 'department', 'department_name',
            'phone_number', 'join_date', 'employment_type', 'employment_status',
            'basic_salary', 'allowances', 'deductions', 'net_salary', 'bio', 'profile_photo'
        ]


class EmployeeCreateSerializer(serializers.Serializer):
    first_name = serializers.CharField(max_length=100)
    last_name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    temporary_password = serializers.CharField(write_only=True, min_length=6)
    system_role = serializers.ChoiceField(choices=['ADMIN', 'HR', 'EMPLOYEE'], default='EMPLOYEE')

    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(), required=False, allow_null=True
    )
    position = serializers.CharField(max_length=150)
    phone_number = serializers.CharField(max_length=30, required=False, allow_blank=True)
    join_date = serializers.DateField()
    bio = serializers.CharField(required=False, allow_blank=True)

    basic_salary = serializers.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    allowances = serializers.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    deductions = serializers.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user account with this email already exists.")
        return value.lower()

    def create(self, validated_data):
        with transaction.atomic():
            # 1. Create User account
            user = User.objects.create_user(
                email=validated_data['email'],
                password=validated_data['temporary_password'],
                first_name=validated_data['first_name'],
                last_name=validated_data['last_name'],
                role=validated_data.get('system_role', 'EMPLOYEE'),
                is_staff=validated_data.get('system_role') in ['ADMIN', 'HR']
            )

            # 2. Generate unique employee ID code
            last_emp = EmployeeProfile.objects.order_by('-id').first()
            emp_number = (last_emp.id + 1001) if last_emp else 1001
            generated_emp_id = f"EMP-{emp_number}"

            # 3. Create EmployeeProfile
            profile = EmployeeProfile.objects.create(
                user=user,
                employee_id=generated_emp_id,
                department=validated_data.get('department'),
                position=validated_data['position'],
                phone_number=validated_data.get('phone_number', ''),
                join_date=validated_data['join_date'],
                bio=validated_data.get('bio', ''),
                basic_salary=validated_data.get('basic_salary', 0.00),
                allowances=validated_data.get('allowances', 0.00),
                deductions=validated_data.get('deductions', 0.00),
                employment_status='ACTIVE'
            )

            # 4. Automatically initialize LeaveBalances for active leave types
            from apps.leave_management.models import LeaveType, LeaveBalance
            current_year = timezone.now().year
            for lt in LeaveType.objects.all():
                LeaveBalance.objects.get_or_create(
                    employee=profile,
                    leave_type=lt,
                    year=current_year,
                    defaults={
                        'total_days': lt.default_days_per_year,
                        'used_days': 0,
                        'available_days': lt.default_days_per_year,
                    }
                )

            # 5. Audit log
            request = self.context.get('request')
            actor = request.user if request and request.user.is_authenticated else user
            ActivityLog.objects.create(
                user=actor,
                action='EMPLOYEE_CREATED',
                details=f"Created employee profile {profile.employee_id} for {user.email}.",
                ip_address=request.META.get('REMOTE_ADDR') if request else None
            )

            return profile
