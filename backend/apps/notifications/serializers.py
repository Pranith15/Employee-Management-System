from rest_framework import serializers
from .models import Notification

class NotificationSerializer(serializers.ModelSerializer):
    created_at_formatted = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ['id', 'title', 'message', 'category', 'is_read', 'created_at', 'created_at_formatted']
        read_only_fields = ['id', 'created_at']

    def get_created_at_formatted(self, obj):
        return obj.created_at.strftime('%b %d, %Y %I:%M %p')
