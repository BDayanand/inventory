from rest_framework import serializers
from apps.departments.models import Department, DepartmentAllocation, DepartmentConsumption
from apps.inventory.models import InventoryItem


class DepartmentSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    
    def get_id(self, obj):
        return str(obj.id)
    
    class Meta:
        model = Department
        fields = ['id', 'name', 'description', 'contact_info', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class DepartmentAllocationSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    departmentId = serializers.CharField(source='department_id')
    itemId = serializers.CharField(source='item_id')
    itemName = serializers.SerializerMethodField()
    itemCode = serializers.SerializerMethodField()
    allocatedQuantity = serializers.IntegerField(source='allocated_quantity')
    usedQuantity = serializers.IntegerField(source='used_quantity')
    remainingQuantity = serializers.IntegerField(source='remaining_quantity')
    allocatedBy = serializers.CharField(source='allocated_by')
    createdAt = serializers.SerializerMethodField()
    updatedAt = serializers.SerializerMethodField()
    
    def get_id(self, obj):
        return str(obj.id)

    def get_itemName(self, obj):
        try:
            item = InventoryItem.objects.get(id=obj.item_id)
            return item.name
        except:
            return "Unknown Item"

    def get_itemCode(self, obj):
        try:
            item = InventoryItem.objects.get(id=obj.item_id)
            return item.item_code
        except:
            return "---"

    def get_createdAt(self, obj):
        return obj.created_at.isoformat() if obj.created_at else None

    def get_updatedAt(self, obj):
        return obj.updated_at.isoformat() if obj.updated_at else None
    
    class Meta:
        model = DepartmentAllocation
        fields = [
            'id', 'departmentId', 'itemId', 'itemName', 'itemCode', 
            'allocatedQuantity', 'usedQuantity', 'remainingQuantity', 
            'allocatedBy', 'createdAt', 'updatedAt'
        ]
        read_only_fields = ['createdAt', 'updatedAt']


class DepartmentConsumptionSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    departmentId = serializers.CharField(source='department_id')
    allocationId = serializers.CharField(source='allocation_id')
    itemId = serializers.CharField(source='item_id')
    itemName = serializers.SerializerMethodField()
    itemCode = serializers.SerializerMethodField()
    usedQuantity = serializers.IntegerField(source='used_quantity')
    createdAt = serializers.SerializerMethodField()
    
    def get_id(self, obj):
        return str(obj.id)

    def get_itemName(self, obj):
        try:
            item = InventoryItem.objects.get(id=obj.item_id)
            return item.name
        except:
            return "Unknown Item"

    def get_itemCode(self, obj):
        try:
            item = InventoryItem.objects.get(id=obj.item_id)
            return item.item_code
        except:
            return "---"

    def get_createdAt(self, obj):
        return obj.created_at.isoformat() if obj.created_at else None
    
    class Meta:
        model = DepartmentConsumption
        fields = [
            'id', 'departmentId', 'allocationId', 'itemId', 
            'itemName', 'itemCode', 'usedQuantity', 'createdAt'
        ]
