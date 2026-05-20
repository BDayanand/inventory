from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.core.permissions import IsAdminOrStaff, IsAdmin
from apps.inventory.models import InventoryItem
from apps.expiry.models import WastageRecord
from django.utils import timezone
from datetime import timedelta
import django.db.models as db_models


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def expiry_alerts(request):
    """Get expiry alerts summary counts."""
    now = timezone.now().date()
    in_7 = now + timedelta(days=7)
    in_30 = now + timedelta(days=30)

    expired_count = InventoryItem.objects.filter(
        expiry_date__isnull=False,
        expiry_date__lt=now,
        available_quantity__gt=0
    ).count()

    expiring_7 = InventoryItem.objects.filter(
        expiry_date__isnull=False,
        expiry_date__gte=now,
        expiry_date__lte=in_7,
        available_quantity__gt=0
    ).count()

    expiring_30 = InventoryItem.objects.filter(
        expiry_date__isnull=False,
        expiry_date__gte=now,
        expiry_date__lte=in_30,
        available_quantity__gt=0
    ).count()

    return Response({
        'expired': expired_count,
        'expiringWithin7Days': expiring_7,
        'expiringWithin30Days': expiring_30,
    })


def _serialize_item(item):
    return {
        '_id': str(item.id),
        'itemCode': item.item_code,
        'name': item.name,
        'expiryDate': item.expiry_date.isoformat() if item.expiry_date else None,
        'availableQuantity': item.available_quantity,
        'category': item.category,
        'location': item.location,
    }


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def expiring_items(request):
    """Get items expiring within specified days."""
    try:
        days = int(request.query_params.get('days', 30))
        if days < 1:
            days = 30
    except (ValueError, TypeError):
        return Response({'error': 'days must be a positive integer'}, status=400)

    now = timezone.now().date()
    cutoff = now + timedelta(days=days)

    items = InventoryItem.objects.filter(
        expiry_date__isnull=False,
        expiry_date__gte=now,
        expiry_date__lte=cutoff,
        available_quantity__gt=0
    ).order_by('expiry_date')

    return Response({
        'items': [_serialize_item(i) for i in items],
        'count': items.count(),
    })


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def expired_items(request):
    """Get already expired items with available stock."""
    now = timezone.now().date()

    items = InventoryItem.objects.filter(
        expiry_date__isnull=False,
        expiry_date__lt=now,
        available_quantity__gt=0
    ).order_by('expiry_date')

    return Response({
        'items': [_serialize_item(i) for i in items],
        'count': items.count(),
    })


@api_view(['GET', 'POST'])
@permission_classes([IsAdminOrStaff])
def wastage_records(request):
    """List or create wastage records."""
    if request.method == 'GET':
        records = WastageRecord.objects.all()
        item_id = request.query_params.get('itemId')
        if item_id:
            records = records.filter(item_id=item_id)

        data = []
        for r in records:
            # Try to enrich with item name
            item_name = ''
            try:
                item = InventoryItem.objects.get(id=r.item_id)
                item_name = item.name
            except Exception:
                item_name = r.item_code

            data.append({
                '_id': str(r.id),
                'itemCode': r.item_code,
                'itemName': item_name,
                'quantity': r.quantity,
                'reason': r.reason,
                'recordedBy': r.recorded_by,
                'createdAt': r.created_at.isoformat(),
            })

        return Response({'records': data})

    # POST – record new wastage
    if request.method == 'POST':
        item_id = request.data.get('itemId', '')
        quantity = int(request.data.get('quantity', 0))
        reason = request.data.get('reason', 'Unknown')

        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=400)

        item_code = ''
        try:
            item = InventoryItem.objects.get(id=item_id)
            item_code = item.item_code
            if item.available_quantity < quantity:
                return Response({'error': 'Insufficient available quantity'}, status=400)
            item.available_quantity -= quantity
            item.save()
        except InventoryItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=404)

        record = WastageRecord.objects.create(
            item_id=str(item_id),
            item_code=item_code,
            quantity=quantity,
            reason=reason,
            recorded_by=getattr(request.user, 'uid', 'system'),
        )

        return Response({
            'record': {
                '_id': str(record.id),
                'itemCode': record.item_code,
                'quantity': record.quantity,
                'reason': record.reason,
                'createdAt': record.created_at.isoformat(),
            }
        }, status=201)


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def wastage_summary(request):
    """Get wastage grouped by reason."""
    from django.db.models import Sum, Count
    summary = (
        WastageRecord.objects
        .values('reason')
        .annotate(totalQuantity=Sum('quantity'), count=Count('id'))
        .order_by('-totalQuantity')
    )
    data = [
        {'_id': s['reason'], 'totalQuantity': s['totalQuantity'], 'count': s['count']}
        for s in summary
    ]
    return Response({'summary': data})
