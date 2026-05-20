from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrStaff
from apps.inventory.models import InventoryItem
from apps.transactions.models import Transaction
from django.db.models import Sum, Count


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def metrics(request):
    """Get real dashboard metrics from the database"""
    items = InventoryItem.objects.all()
    total_items = items.count()
    agg = items.aggregate(
        totalUnits=Sum('total_quantity'),
        availableUnits=Sum('available_quantity'),
        issuedUnits=Sum('issued_quantity'),
    )
    low_stock_count = items.filter(is_low_stock=True).count()

    return Response({'metrics': {
        'totalItems': total_items,
        'totalUnits': agg['totalUnits'] or 0,
        'availableUnits': agg['availableUnits'] or 0,
        'issuedUnits': agg['issuedUnits'] or 0,
        'lowStockCount': low_stock_count,
    }})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def category_breakdown(request):
    """Get inventory breakdown grouped by category"""
    rows = (
        InventoryItem.objects
        .values('category')
        .annotate(
            totalUnits=Sum('total_quantity'),
            availableUnits=Sum('available_quantity'),
            count=Count('id'),
        )
        .order_by('-availableUnits')
    )
    return Response({'categories': list(rows)})



@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def monthly_usage(request):
    """Get last 6 months of ISSUE transaction quantities"""
    from django.utils import timezone
    from datetime import timedelta
    from django.db.models.functions import TruncMonth
    from collections import defaultdict

    six_months_ago = timezone.now() - timedelta(days=180)

    rows = (
        Transaction.objects
        .filter(type='ISSUE', created_at__gte=six_months_ago)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(quantityIssued=Sum('quantity'))
        .order_by('month')
    )

    # Build a full 6-month timeline with zeros for months with no data
    data_map = {row['month'].strftime('%b %Y'): row['quantityIssued'] or 0 for row in rows}

    usage = []
    for i in range(5, -1, -1):
        month_date = (timezone.now() - timedelta(days=30 * i)).replace(day=1)
        label = month_date.strftime('%b %Y')
        usage.append({'period': label, 'quantityIssued': data_map.get(label, 0)})

    return Response({'usage': usage})



@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def low_stock_items(request):
    """Get items below minimum threshold"""
    from apps.inventory.serializers import InventoryItemSerializer
    items = InventoryItem.objects.filter(is_low_stock=True).order_by('available_quantity')
    serializer = InventoryItemSerializer(items, many=True)
    return Response({'items': serializer.data})
