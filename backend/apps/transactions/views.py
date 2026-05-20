from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.utils import timezone
from apps.transactions.models import Transaction
from apps.transactions.serializers import TransactionSerializer
from apps.inventory.models import InventoryItem
from apps.core.permissions import IsAdmin, IsAdminOrStaff
from apps.audit.models import AuditLog


def _log(user, action, resource_type, resource_id, details=None):
    """Helper to write an audit log entry."""
    try:
        AuditLog.objects.create(
            user_uid=getattr(user, 'uid', 'system'),
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id),
            details=details or {},
        )
    except Exception:
        pass  # Never let audit logging break the main operation


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        """List transactions with optional filtering"""
        transaction_type = request.query_params.get('type')
        status_filter = request.query_params.get('status')

        queryset = self.get_queryset()

        if transaction_type:
            queryset = queryset.filter(type=transaction_type.upper())

        if status_filter:
            queryset = queryset.filter(status=status_filter.upper())

        # Staff can only see their own transactions
        if request.user.role == 'STAFF':
            queryset = queryset.filter(
                Q(requester_uid=request.user.uid) |
                Q(processed_by=request.user.uid)
            )

        queryset = queryset.order_by('-created_at')[:300]
        serializer = self.get_serializer(queryset, many=True)
        return Response({'transactions': serializer.data})

    @action(detail=False, methods=['post'], url_path='issue', permission_classes=[IsAdminOrStaff])
    def issue(self, request):
        """Issue inventory items to a requester"""
        item_id = request.data.get('itemId') or request.data.get('item_id')
        quantity = int(request.data.get('quantity', 0))
        notes = request.data.get('notes', '')
        department = request.data.get('department', '')

        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=400)

        try:
            item = InventoryItem.objects.get(id=item_id)
        except InventoryItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=404)

        if item.available_quantity < quantity:
            return Response({
                'error': f'Insufficient stock. Available: {item.available_quantity}'
            }, status=400)

        # Update quantities
        item.available_quantity -= quantity
        item.issued_quantity += quantity
        item.is_low_stock = item.available_quantity <= item.minimum_threshold
        item.save()

        # Record transaction
        txn = Transaction.objects.create(
            item_id=str(item.id),
            type='ISSUE',
            status='COMPLETED',
            quantity=quantity,
            requester_uid=request.user.uid,
            requester_name=request.user.display_name or request.user.email,
            department=department,
            notes=notes,
            processed_by=request.user.uid,
        )

        _log(request.user, 'ISSUE', 'InventoryItem', item.id,
             {'quantity': quantity, 'item_name': item.name})

        serializer = self.get_serializer(txn)
        return Response({'transaction': serializer.data}, status=201)

    @action(detail=False, methods=['post'], url_path='return', permission_classes=[IsAdminOrStaff])
    def return_items(self, request):
        """Return issued inventory items"""
        item_id = request.data.get('itemId') or request.data.get('item_id')
        quantity = int(request.data.get('quantity', 0))
        notes = request.data.get('notes', '')

        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=400)

        try:
            item = InventoryItem.objects.get(id=item_id)
        except InventoryItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=404)

        if item.issued_quantity < quantity:
            return Response({
                'error': f'Cannot return more than issued. Issued: {item.issued_quantity}'
            }, status=400)

        # Update quantities
        item.available_quantity += quantity
        item.issued_quantity -= quantity
        item.is_low_stock = item.available_quantity <= item.minimum_threshold
        item.save()

        txn = Transaction.objects.create(
            item_id=str(item.id),
            type='RETURN',
            status='COMPLETED',
            quantity=quantity,
            requester_uid=request.user.uid,
            requester_name=request.user.display_name or request.user.email,
            notes=notes,
            processed_by=request.user.uid,
        )

        _log(request.user, 'RETURN', 'InventoryItem', item.id,
             {'quantity': quantity, 'item_name': item.name})

        serializer = self.get_serializer(txn)
        return Response({'transaction': serializer.data}, status=201)


    @action(detail=False, methods=['post'], url_path='restock', permission_classes=[IsAdmin])
    def restock(self, request):
        """Add stock to an inventory item"""
        item_id = request.data.get('itemId') or request.data.get('item_id')
        quantity = int(request.data.get('quantity', 0))
        notes = request.data.get('notes', '')

        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=400)

        try:
            item = InventoryItem.objects.get(id=item_id)
        except InventoryItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=404)

        # Update quantities
        item.total_quantity += quantity
        item.available_quantity += quantity
        item.is_low_stock = item.available_quantity <= item.minimum_threshold
        item.save()

        # Auto-generate low stock notification if still low after restock
        if item.is_low_stock:
            try:
                from apps.notifications.models import Notification
                Notification.objects.get_or_create(
                    type='LOW_STOCK',
                    message=f'Low stock: {item.name} still has only {item.available_quantity} units (min: {item.minimum_threshold})',
                    defaults={'is_read': False}
                )
            except Exception:
                pass

        txn = Transaction.objects.create(
            item_id=str(item.id),
            type='RESTOCK',
            status='COMPLETED',
            quantity=quantity,
            requester_uid=request.user.uid,
            requester_name=request.user.display_name or request.user.email,
            notes=notes,
            processed_by=request.user.uid,
        )

        _log(request.user, 'CREATE', 'InventoryItem', item.id,
             {'action': 'restock', 'quantity': quantity, 'item_name': item.name})

        serializer = self.get_serializer(txn)
        return Response({
            'transaction': serializer.data,
            'item': {
                '_id': str(item.id),
                'name': item.name,
                'availableQuantity': item.available_quantity,
                'totalQuantity': item.total_quantity,
                'isLowStock': item.is_low_stock,
            }
        }, status=201)
