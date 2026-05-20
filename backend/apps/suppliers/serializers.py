from rest_framework import serializers
from apps.suppliers.models import Supplier


class SupplierSerializer(serializers.ModelSerializer):
    # Use '_id' to match what the frontend expects
    _id = serializers.SerializerMethodField()
    contactName = serializers.CharField(source='contact_person', default='')
    contactEmail = serializers.EmailField(source='email', default='')
    contactPhone = serializers.CharField(source='phone', default='')
    suppliedItems = serializers.SerializerMethodField()

    def get__id(self, obj):
        return str(obj.id)

    def get_suppliedItems(self, obj):
        return []

    def to_internal_value(self, data):
        # Map camelCase from frontend back to snake_case for saving
        mapped = {}
        if 'name' in data:
            mapped['name'] = data['name']
        if 'contactName' in data:
            mapped['contact_person'] = data['contactName']
        if 'contactEmail' in data:
            mapped['email'] = data['contactEmail']
        if 'contactPhone' in data:
            mapped['phone'] = data['contactPhone']
        if 'address' in data:
            mapped['address'] = data['address']
        if 'notes' in data:
            mapped['payment_terms'] = data['notes']
        return super().to_internal_value(mapped)

    class Meta:
        model = Supplier
        fields = ['_id', 'name', 'contactName', 'contactEmail', 'contactPhone', 'address', 'suppliedItems']
        read_only_fields = ['_id', 'suppliedItems']
