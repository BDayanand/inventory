import csv
import io
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.http import HttpResponse
from apps.inventory.models import InventoryItem
from apps.inventory.serializers import InventoryItemSerializer
from apps.core.permissions import IsAdmin, IsAdminOrStaff
from apps.audit.models import AuditLog


def _log(user, action, resource_type, resource_id, details=None):
    try:
        AuditLog.objects.create(
            user_uid=getattr(user, 'uid', 'system'),
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id),
            details=details or {},
        )
    except Exception:
        pass


class InventoryViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.all()
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAdminOrStaff]
        return [permission() for permission in permission_classes]

    def list(self, request, *args, **kwargs):
        """List inventory items with optional filtering"""
        search = request.query_params.get('search', '').strip()
        category = request.query_params.get('category', '').strip()
        location = request.query_params.get('location', '').strip()
        low_stock = request.query_params.get('lowStock', 'false').lower() == 'true'

        queryset = self.get_queryset()

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(item_code__icontains=search) |
                Q(category__icontains=search) |
                Q(location__icontains=search)
            )

        if category:
            queryset = queryset.filter(category=category)

        if location:
            queryset = queryset.filter(location=location)

        if low_stock:
            queryset = queryset.filter(is_low_stock=True)

        queryset = queryset.order_by('-updated_at')
        serializer = self.get_serializer(queryset, many=True)
        return Response({'items': serializer.data})

    @action(detail=False, methods=['get'], url_path='expiring')
    def expiring(self, request):
        """Get items expiring within specified days (future only, not already expired)"""
        days = int(request.query_params.get('days', 30))
        from django.utils import timezone
        from datetime import timedelta
        today = timezone.now().date()
        cutoff_date = today + timedelta(days=days)
        items = self.get_queryset().filter(
            expiry_date__isnull=False,
            expiry_date__gte=today,        # not already expired
            expiry_date__lte=cutoff_date   # within the requested window
        ).order_by('expiry_date')
        serializer = self.get_serializer(items, many=True)
        return Response({'items': serializer.data})


    @action(detail=False, methods=['get'], url_path='code/(?P<code>[^/.]+)', permission_classes=[IsAdminOrStaff])
    def by_code(self, request, code=None):
        """Look up an item by its item_code"""
        try:
            item = InventoryItem.objects.get(item_code=code)
            return Response({'item': self.get_serializer(item).data})
        except InventoryItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=404)

    @action(detail=False, methods=['get'], url_path='export/csv', permission_classes=[IsAdminOrStaff])
    def export_csv(self, request):
        """Export all inventory items as CSV"""
        items = InventoryItem.objects.all().order_by('item_code')
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            'Item Code', 'Name', 'Category', 'Location', 'Unit',
            'Total Qty', 'Available Qty', 'Issued Qty', 'Min Threshold',
            'Low Stock', 'Expiry Date', 'Manufacturer', 'Department'
        ])
        for item in items:
            writer.writerow([
                item.item_code, item.name, item.category, item.location, item.unit,
                item.total_quantity, item.available_quantity, item.issued_quantity,
                item.minimum_threshold, 'Yes' if item.is_low_stock else 'No',
                item.expiry_date or '', item.manufacturer, item.department
            ])
        response = HttpResponse(output.getvalue(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="inventory-report.csv"'
        return response

    @action(detail=False, methods=['get'], url_path='export/pdf', permission_classes=[IsAdminOrStaff])
    def export_pdf(self, request):
        """Export inventory as simple HTML-based PDF (text/html fallback if reportlab not installed)"""
        items = InventoryItem.objects.all().order_by('item_code')
        rows = ''.join(
            f'<tr><td>{i.item_code}</td><td>{i.name}</td><td>{i.category}</td>'
            f'<td>{i.available_quantity}</td><td>{i.total_quantity}</td>'
            f'<td>{"⚠ Low" if i.is_low_stock else "OK"}</td></tr>'
            for i in items
        )
        html = f"""<!DOCTYPE html><html><head><meta charset="utf-8">
        <title>Inventory Report</title>
        <style>body{{font-family:Arial,sans-serif;margin:20px}}
        table{{width:100%;border-collapse:collapse}}
        th,td{{border:1px solid #ccc;padding:6px 10px;text-align:left}}
        th{{background:#2563eb;color:#fff}}h1{{color:#1e3a5f}}</style></head>
        <body><h1>Medical College — Inventory Report</h1>
        <p>Generated: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        <table><thead><tr><th>Code</th><th>Name</th><th>Category</th>
        <th>Available</th><th>Total</th><th>Status</th></tr></thead>
        <tbody>{rows}</tbody></table></body></html>"""
        response = HttpResponse(html, content_type='text/html')
        response['Content-Disposition'] = 'attachment; filename="inventory-report.html"'
        return response

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        return Response({'item': self.get_serializer(instance).data})

    def create(self, request, *args, **kwargs):
        """Create new inventory item — accepts camelCase from frontend"""
        data = request.data.copy()
        # Map camelCase to snake_case for creation
        mapped = {
            'name': data.get('name', ''),
            'item_code': data.get('itemCode', data.get('item_code', '')),
            'category': data.get('category', ''),
            'location': data.get('location', ''),
            'unit': data.get('unit', 'units'),
            'description': data.get('description', ''),
            'manufacturer': data.get('manufacturer', ''),
            'supplier_id': data.get('supplierId', data.get('supplier_id', '')),
            'department': data.get('department', ''),
            'barcode': data.get('barcode', ''),
            'expiry_date': data.get('expiryDate', data.get('expiry_date')) or None,
            'total_quantity': int(data.get('quantity', data.get('totalQuantity', 0))),
            'available_quantity': int(data.get('quantity', data.get('availableQuantity', 0))),
            'minimum_threshold': int(data.get('minimumThreshold', data.get('minimum_threshold', 10))),
            'compliance_standards': data.get('complianceStandards', []),
            'created_by': request.user.uid,
        }
        mapped['issued_quantity'] = 0
        mapped['is_low_stock'] = mapped['available_quantity'] <= mapped['minimum_threshold']

        item = InventoryItem.objects.create(**mapped)
        _log(request.user, 'CREATE', 'InventoryItem', item.id, {'name': item.name})
        return Response(
            {'item': self.get_serializer(item).data, 'message': 'Item created successfully'},
            status=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """Update inventory item — accepts camelCase from frontend"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        data = request.data

        fields = {
            'name': data.get('name', instance.name),
            'item_code': data.get('itemCode', data.get('item_code', instance.item_code)),
            'category': data.get('category', instance.category),
            'location': data.get('location', instance.location),
            'unit': data.get('unit', instance.unit),
            'description': data.get('description', instance.description),
            'manufacturer': data.get('manufacturer', instance.manufacturer),
            'supplier_id': data.get('supplierId', data.get('supplier_id', instance.supplier_id)),
            'department': data.get('department', instance.department),
            'barcode': data.get('barcode', instance.barcode),
            'expiry_date': data.get('expiryDate', data.get('expiry_date', instance.expiry_date)) or None,
            'minimum_threshold': int(data.get('minimumThreshold', data.get('minimum_threshold', instance.minimum_threshold))),
            'compliance_standards': data.get('complianceStandards', instance.compliance_standards),
            'updated_by': request.user.uid,
        }
        if 'totalQuantity' in data or 'total_quantity' in data:
            fields['total_quantity'] = int(data.get('totalQuantity', data.get('total_quantity', instance.total_quantity)))
            fields['available_quantity'] = fields['total_quantity'] - instance.issued_quantity
        fields['is_low_stock'] = instance.available_quantity <= fields['minimum_threshold']

        for key, val in fields.items():
            setattr(instance, key, val)
        instance.save()

        _log(request.user, 'UPDATE', 'InventoryItem', instance.id, {'name': instance.name})
        return Response({'item': self.get_serializer(instance).data, 'message': 'Item updated successfully'})

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        _log(request.user, 'DELETE', 'InventoryItem', instance.id, {'name': instance.name})
        self.perform_destroy(instance)
        return Response({'message': 'Item deleted successfully'}, status=status.HTTP_204_NO_CONTENT)


# ──────────────────────────────────────────────
# Standalone export views (registered in urls.py
# with re_path so both /export/csv and /export/csv/
# are matched)
# ──────────────────────────────────────────────
from rest_framework.decorators import api_view, permission_classes as perm_classes


@api_view(['GET'])
@perm_classes([IsAdminOrStaff])
def export_csv_view(request):
    """Export all inventory items as CSV — works with or without trailing slash"""
    items = InventoryItem.objects.all().order_by('item_code')
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'Item Code', 'Name', 'Category', 'Location', 'Unit',
        'Total Qty', 'Available Qty', 'Issued Qty', 'Min Threshold',
        'Low Stock', 'Expiry Date', 'Manufacturer', 'Department'
    ])
    for item in items:
        writer.writerow([
            item.item_code, item.name, item.category, item.location, item.unit,
            item.total_quantity, item.available_quantity, item.issued_quantity,
            item.minimum_threshold, 'Yes' if item.is_low_stock else 'No',
            item.expiry_date or '', item.manufacturer or '', item.department or ''
        ])
    response = HttpResponse(output.getvalue(), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="inventory-report.csv"'
    return response


@api_view(['GET'])
@perm_classes([IsAdminOrStaff])
def export_pdf_view(request):
    """Export inventory as printable HTML report — works with or without trailing slash"""
    import datetime
    items = InventoryItem.objects.all().order_by('item_code')
    rows = ''.join(
        '<tr>'
        f'<td>{i.item_code}</td><td>{i.name}</td><td>{i.category}</td>'
        f'<td>{i.location or ""}</td><td>{i.available_quantity}</td>'
        f'<td>{i.total_quantity}</td>'
        f'<td style="color:{"#dc2626" if i.is_low_stock else "#16a34a"};">'
        f'{"⚠ Low Stock" if i.is_low_stock else "Healthy"}</td>'
        '</tr>'
        for i in items
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Inventory Report — Medical College</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 30px; color: #111; }}
  h1 {{ color: #1e3a5f; }} p {{ color: #555; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
  th {{ background: #1e3a5f; color: #fff; padding: 8px 12px; text-align: left; }}
  td {{ border: 1px solid #ddd; padding: 7px 12px; }}
  tr:nth-child(even) {{ background: #f9f9f9; }}
</style></head>
<body>
  <h1>Medical College — Inventory Report</h1>
  <p>Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')} &nbsp;|&nbsp; Total items: {items.count()}</p>
  <table>
    <thead><tr>
      <th>Code</th><th>Name</th><th>Category</th><th>Location</th>
      <th>Available</th><th>Total</th><th>Status</th>
    </tr></thead>
    <tbody>{rows}</tbody>
  </table>
</body></html>"""
    response = HttpResponse(html, content_type='text/html; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="inventory-report.html"'
    return response

