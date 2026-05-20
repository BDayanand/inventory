from rest_framework import serializers
from apps.audit.models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    _id = serializers.SerializerMethodField()
    userUid = serializers.CharField(source='user_uid')
    resourceType = serializers.CharField(source='resource_type')
    resourceId = serializers.CharField(source='resource_id')
    createdAt = serializers.SerializerMethodField()

    def get__id(self, obj):
        return str(obj.id)

    def get_createdAt(self, obj):
        return obj.created_at.isoformat()

    class Meta:
        model = AuditLog
        fields = ['_id', 'userUid', 'action', 'resourceType', 'resourceId', 'details', 'createdAt']
        read_only_fields = ['createdAt']
