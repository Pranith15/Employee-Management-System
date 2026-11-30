from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom SimpleJWT serializer including user profile and role details."""
    
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims into the JWT token
        token['email'] = user.email
        token['role'] = user.role
        token['full_name'] = user.full_name
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        
        # Build user profile metadata
        profile_data = {
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'full_name': user.full_name,
            'role': user.role,
            'is_staff': user.is_staff,
        }

        # Check if user has an associated EmployeeProfile
        if hasattr(user, 'profile'):
            profile = user.profile
            profile_data.update({
                'employee_id': profile.employee_id,
                'position': profile.position,
                'phone_number': profile.phone_number,
                'bio': profile.bio,
                'department': profile.department.name if profile.department else None,
                'department_id': profile.department.id if profile.department else None,
                'employment_status': profile.employment_status,
            })
        else:
            profile_data.update({
                'employee_id': None,
                'position': 'Administrator' if user.role == 'ADMIN' else 'Staff',
                'phone_number': None,
                'bio': '',
                'department': None,
                'department_id': None,
                'employment_status': 'ACTIVE',
            })

        data['user'] = profile_data
        return data


class UserSerializer(serializers.ModelSerializer):
    profile = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'role', 'is_active', 'date_joined', 'profile']
        read_only_fields = ['id', 'date_joined']

    def get_profile(self, obj):
        if hasattr(obj, 'profile'):
            profile = obj.profile
            return {
                'id': profile.id,
                'employee_id': profile.employee_id,
                'position': profile.position,
                'phone_number': profile.phone_number,
                'bio': profile.bio,
                'department': profile.department.name if profile.department else None,
                'department_id': profile.department.id if profile.department else None,
                'basic_salary': str(profile.basic_salary),
                'allowances': str(profile.allowances),
                'deductions': str(profile.deductions),
                'employment_status': profile.employment_status,
            }
        return None


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    position = serializers.CharField(required=False, allow_blank=True)
    bio = serializers.CharField(required=False, allow_blank=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'position', 'bio', 'phone_number']

    def update(self, instance, validated_data):
        position = validated_data.pop('position', None)
        bio = validated_data.pop('bio', None)
        phone_number = validated_data.pop('phone_number', None)

        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.save()

        if hasattr(instance, 'profile'):
            profile = instance.profile
            if bio is not None:
                profile.bio = bio
            if phone_number is not None:
                profile.phone_number = phone_number
            # Only admin can change position
            if position is not None and instance.role in ['ADMIN', 'HR']:
                profile.position = position
            profile.save()

        return instance


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)

    def validate_new_password(self, value):
        validate_password(value)
        return value
