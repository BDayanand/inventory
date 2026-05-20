from rest_framework import serializers
from apps.transactions.models import Transaction
from apps.inventory.models import InventoryItem


class TransactionSerializer(serializers.ModelSerializer):
    _id = serializers.SerializerMethodField()
    itemId = serializers.CharField(source='item_id', default='')
    requesterUid = serializers.CharField(source='requester_uid', default='')
    requesterName = serializers.CharField(source='requester_name', default='')
    processedBy = serializers.CharField(source='processed_by', allow_null=True, default=None)
    approvedAt = serializers.DateTimeField(source='approved_at', allow_null=True, default=None)
    linkedTransactionId = serializers.CharField(source='linked_transaction_id', allow_null=True, default=None)
    itemName = serializers.SerializerMethodField()
    itemCode = serializers.SerializerMethodField()
    createdAt = serializers.SerializerMethodField()
    updatedAt = serializers.SerializerMethodField()

    def get__id(self, obj):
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
        return obj.created_at.isoformat()

    def get_updatedAt(self, obj):
        return obj.updated_at.isoformat()

    class Meta:
        model = Transaction
        fields = [
            '_id', 'itemId', 'itemName', 'itemCode', 'type', 'status', 'quantity',
            'requesterUid', 'requesterName', 'department', 'notes',
            'processedBy', 'approvedAt', 'linkedTransactionId',
            'createdAt', 'updatedAt'
        ]
