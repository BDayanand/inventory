from rest_framework import serializers
from apps.expiry.models import WastageRecord


class WastageRecordSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()
    
    def get_id(self, obj):
        return str(obj.id)
    
    def get_created_at(self, obj):
        return obj.created_at.isoformat()
    
    class Meta:
        model = WastageRecord
        fields = ['id', 'item_id', 'item_code', 'quantity', 'reason', 'recorded_by', 'notes', 'created_at']
        read_only_fields = ['created_at']
