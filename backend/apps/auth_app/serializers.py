from rest_framework import serializers
from apps.auth_app.models import User


class UserSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    
    def get_id(self, obj):
        return str(obj.uid)
    
    class Meta:
        model = User
        fields = ['id', 'uid', 'email', 'display_name', 'role', 'department', 'created_at', 'updated_at']
        read_only_fields = ['uid', 'created_at', 'updated_at']
