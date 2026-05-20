from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.core.permissions import IsAdminOrStaff, IsAdmin
from apps.compliance.models import ComplianceRecord
from apps.inventory.models import InventoryItem
import json

# All compliance standards available in the system
COMPLIANCE_STANDARDS = [
    'ISO 13485', 'FDA 21 CFR', 'CE Marking', 'WHO GMP',
    'ISO 9001', 'NABH', 'JCI', 'CDSCO',
]


def _has_compliance(item):
    """Return True if item has at least one compliance standard assigned."""
    cs = item.compliance_standards
    if cs is None:
        return False
    if isinstance(cs, list):
        return len(cs) > 0
    return bool(cs)


def _item_has_standard(item, standard):
    """Check if an item has a specific standard (works on SQLite JSONField stored as list)."""
    cs = item.compliance_standards
    if not cs:
        return False
    if isinstance(cs, list):
        return standard in cs
    # Fallback: text search in JSON string
    try:
        return standard in json.loads(cs)
    except Exception:
        return False


def _serialize_item(item):
    return {
        '_id': str(item.id),
        'itemCode': item.item_code,
        'name': item.name,
        'category': item.category,
        'manufacturer': item.manufacturer,
        'complianceStandards': item.compliance_standards or [],
    }


def _serialize_log(record, item_code=''):
    return {
        '_id': str(record.id),
        'itemCode': item_code,
        'standards': record.standards or [],
        'details': record.details,
        'recordedBy': record.recorded_by,
        'createdAt': record.created_at.isoformat(),
    }


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_standards(request):
    """Return the list of all known compliance standards."""
    return Response({'standards': COMPLIANCE_STANDARDS})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_summary(request):
    """Overall compliance summary."""
    all_items = list(InventoryItem.objects.all())
    total = len(all_items)
    compliant = [i for i in all_items if _has_compliance(i)]
    compliant_count = len(compliant)

    percentage = round((compliant_count / total * 100), 1) if total > 0 else 0

    # Standards breakdown – count per standard (Python-level, avoids SQLite JSONField limitation)
    breakdown = []
    for standard in COMPLIANCE_STANDARDS:
        count = sum(1 for i in all_items if _item_has_standard(i, standard))
        if count > 0:
            breakdown.append({'_id': standard, 'count': count})

    return Response({
        'totalItems': total,
        'compliantItems': compliant_count,
        'compliancePercentage': percentage,
        'standardsBreakdown': breakdown,
    })


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_non_compliant(request):
    """Items with no compliance standards assigned."""
    all_items = InventoryItem.objects.all()
    non_compliant = [i for i in all_items if not _has_compliance(i)]
    return Response({'items': [_serialize_item(i) for i in non_compliant]})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_report(request):
    """Items filtered by a specific compliance standard."""
    standard = request.query_params.get('standard', '')
    all_items = InventoryItem.objects.all()

    if standard:
        filtered = [i for i in all_items if _item_has_standard(i, standard)]
    else:
        filtered = [i for i in all_items if _has_compliance(i)]

    return Response({'items': [_serialize_item(i) for i in filtered]})


@api_view(['GET'])
@permission_classes([IsAdminOrStaff])
def get_audit_log(request):
    """Return all compliance audit records."""
    records = ComplianceRecord.objects.all().order_by('-created_at')

    # Build a quick lookup map for item codes
    item_map = {str(i.id): i.item_code for i in InventoryItem.objects.all()}

    data = [
        _serialize_log(record, item_map.get(record.item_id, record.item_id))
        for record in records
    ]
    return Response({'logs': data})


@api_view(['GET', 'POST'])
@permission_classes([IsAdminOrStaff])
def item_compliance(request, item_id):
    """Get or set compliance standards for a specific item."""
    try:
        item = InventoryItem.objects.get(id=item_id)
    except InventoryItem.DoesNotExist:
        return Response({'error': 'Item not found'}, status=404)

    if request.method == 'GET':
        return Response({
            'item': _serialize_item(item),
            'standards': item.compliance_standards or [],
        })

    # POST – add compliance record and update item standards
    standards = request.data.get('standards', [])
    details = request.data.get('details', '')

    if not standards:
        return Response({'error': 'standards list is required'}, status=400)

    # Update item's compliance_standards field (merge with existing)
    existing = item.compliance_standards or []
    if not isinstance(existing, list):
        existing = []
    updated = list(set(existing + standards))
    item.compliance_standards = updated
    item.save()

    # Log the compliance record
    record = ComplianceRecord.objects.create(
        item_id=str(item.id),
        standards=standards,
        details=details,
        recorded_by=getattr(request.user, 'uid', 'system'),
    )

    return Response({
        'item': _serialize_item(item),
        'record': _serialize_log(record, item.item_code),
    }, status=201)
