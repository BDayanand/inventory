from rest_framework import serializers
from apps.compliance.models import ComplianceRecord


class ComplianceRecordSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()
    updated_at = serializers.SerializerMethodField()
    
    def get_id(self, obj):
        return str(obj.id)
    
    def get_created_at(self, obj):
        return obj.created_at.isoformat()
    
    def get_updated_at(self, obj):
        return obj.updated_at.isoformat()
    
    class Meta:
        model = ComplianceRecord
        fields = ['id', 'item_id', 'standards', 'details', 'recorded_by', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']
