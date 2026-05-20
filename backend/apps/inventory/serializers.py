from rest_framework import serializers
from apps.inventory.models import InventoryItem
from apps.suppliers.models import Supplier


class SupplierSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    
    def get_id(self, obj):
        return str(obj.id)
    
    class Meta:
        model = Supplier
        fields = ['id', 'name', 'contact_person', 'phone', 'email', 'address', 'website', 'payment_terms', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']

class InventoryItemSerializer(serializers.ModelSerializer):
    # Map all snake_case fields → camelCase for the frontend
    _id = serializers.SerializerMethodField()
    itemCode = serializers.CharField(source='item_code', default='')
    availableQuantity = serializers.IntegerField(source='available_quantity', default=0)
    totalQuantity = serializers.IntegerField(source='total_quantity', default=0)
    issuedQuantity = serializers.IntegerField(source='issued_quantity', default=0)
    minimumThreshold = serializers.IntegerField(source='minimum_threshold', default=0)
    isLowStock = serializers.BooleanField(source='is_low_stock', default=False)
    supplierId = serializers.CharField(source='supplier_id', allow_null=True, default=None)
    expiryDate = serializers.DateField(source='expiry_date', allow_null=True, default=None)
    lotNumber = serializers.CharField(source='lot_number', allow_null=True, default='')
    batchNumber = serializers.CharField(source='batch_number', allow_null=True, default='')
    complianceStandards = serializers.JSONField(source='compliance_standards', default=list)
    createdAt = serializers.SerializerMethodField()
    updatedAt = serializers.SerializerMethodField()
    createdBy = serializers.CharField(source='created_by', default='')
    updatedBy = serializers.CharField(source='updated_by', default='')

    def get__id(self, obj):
        return str(obj.id)

    def get_createdAt(self, obj):
        return obj.created_at.isoformat() if obj.created_at else None

    def get_updatedAt(self, obj):
        return obj.updated_at.isoformat() if obj.updated_at else None

    class Meta:
        model = InventoryItem
        fields = [
            '_id', 'name', 'itemCode', 'category', 'location', 'unit', 'description',
            'manufacturer', 'supplierId', 'department', 'barcode', 'lotNumber',
            'batchNumber', 'expiryDate', 'totalQuantity', 'availableQuantity',
            'issuedQuantity', 'minimumThreshold', 'isLowStock', 'complianceStandards',
            'createdAt', 'updatedAt', 'createdBy', 'updatedBy'
        ]
