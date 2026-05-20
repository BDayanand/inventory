from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db import models
from apps.notifications.models import Notification
from apps.notifications.serializers import NotificationSerializer
from apps.core.permissions import IsAdmin, IsAdminOrStaff
from apps.inventory.models import InventoryItem


class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAdminOrStaff]

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response({'notifications': serializer.data})

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({'notification': serializer.data})

    @action(detail=True, methods=['patch'], url_path='read')
    def mark_read(self, request, pk=None):
        """Mark a single notification as read."""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        serializer = self.get_serializer(notification)
        return Response({'notification': serializer.data})

    @action(detail=False, methods=['post'], url_path='generate-low-stock', permission_classes=[IsAdmin])
    def generate_low_stock(self, request):
        """Generate low stock notifications for items below threshold."""
        from django.conf import settings
        threshold = getattr(settings, 'LOW_STOCK_DEFAULT_THRESHOLD', 10)

        try:
            low_stock_items = InventoryItem.objects.filter(
                available_quantity__lte=models.F('minimum_threshold')
            )
        except Exception:
            low_stock_items = InventoryItem.objects.filter(available_quantity__lte=threshold)

        created = []
        for item in low_stock_items:
            notification = Notification.objects.create(
                user_uid='system',
                type='LOW_STOCK',
                title=f'Low Stock: {item.name}',
                message=f'{item.name} has only {item.available_quantity} units remaining (threshold: {threshold}).',
                item_id=str(item.id),
                is_read=False,
            )
            created.append(notification)

        serializer = self.get_serializer(created, many=True)
        return Response({'notifications': serializer.data, 'message': f'{len(created)} alerts generated'})
