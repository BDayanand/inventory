from rest_framework import serializers
from apps.notifications.models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    _id = serializers.SerializerMethodField()
    isRead = serializers.BooleanField(source='is_read', read_only=True)
    createdAt = serializers.SerializerMethodField()
    updatedAt = serializers.SerializerMethodField()
    itemId = serializers.CharField(source='item_id', read_only=True)
    userUid = serializers.CharField(source='user_uid', read_only=True)

    def get__id(self, obj):
        return str(obj.id)

    def get_createdAt(self, obj):
        return obj.created_at.isoformat()

    def get_updatedAt(self, obj):
        return obj.updated_at.isoformat()

    class Meta:
        model = Notification
        fields = ['_id', 'userUid', 'type', 'title', 'message', 'itemId', 'isRead', 'createdAt', 'updatedAt']
        read_only_fields = ['_id', 'createdAt', 'updatedAt']
