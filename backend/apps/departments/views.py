from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.departments.models import Department, DepartmentAllocation, DepartmentConsumption
from apps.departments.serializers import DepartmentSerializer, DepartmentAllocationSerializer, DepartmentConsumptionSerializer
from apps.inventory.models import InventoryItem
from apps.core.permissions import IsAdmin, IsAdminOrStaff


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAdminOrStaff]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['post'])
    def allocate(self, request, pk=None):
        department = self.get_object()
        item_id = request.data.get('itemId')
        quantity = int(request.data.get('quantity', 0))
        
        if not item_id or quantity <= 0:
            return Response({'error': 'itemId and quantity are required'}, status=status.HTTP_400_BAD_REQUEST)
            
        try:
            item = InventoryItem.objects.get(id=item_id)
        except InventoryItem.DoesNotExist:
            return Response({'error': 'Item not found'}, status=status.HTTP_404_NOT_FOUND)
            
        if item.available_quantity < quantity:
            return Response({'error': 'Insufficient stock in main inventory'}, status=status.HTTP_400_BAD_REQUEST)
            
        # Update inventory
        item.available_quantity -= quantity
        item.issued_quantity += quantity
        item.save()
        
        # Create or update allocation
        allocation, created = DepartmentAllocation.objects.get_or_create(
            department_id=str(department.id),
            item_id=str(item.id),
            defaults={
                'allocated_quantity': quantity,
                'remaining_quantity': quantity,
                'allocated_by': request.user.uid
            }
        )
        
        if not created:
            allocation.allocated_quantity += quantity
            allocation.remaining_quantity += quantity
            allocation.save()
            
        return Response({'message': 'Items allocated successfully'}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def allocations(self, request, pk=None):
        department = self.get_object()
        allocations = DepartmentAllocation.objects.filter(department_id=str(department.id))
        serializer = DepartmentAllocationSerializer(allocations, many=True)
        return Response({'allocations': serializer.data})

    @action(detail=True, methods=['get'])
    def consumption(self, request, pk=None):
        department = self.get_object()
        consumption = DepartmentConsumption.objects.filter(department_id=str(department.id))
        serializer = DepartmentConsumptionSerializer(consumption, many=True)
        return Response({'consumption': serializer.data})


class DepartmentAllocationViewSet(viewsets.ModelViewSet):
    queryset = DepartmentAllocation.objects.all()
    serializer_class = DepartmentAllocationSerializer
    permission_classes = [IsAuthenticated]
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAdmin]
        else:
            permission_classes = [IsAdminOrStaff]
        return [permission() for permission in permission_classes]

    @action(detail=True, methods=['post'])
    def usage(self, request, pk=None):
        allocation = self.get_object()
        used_quantity = int(request.data.get('usedQuantity', 0))
        
        if used_quantity <= 0:
            return Response({'error': 'usedQuantity must be positive'}, status=status.HTTP_400_BAD_REQUEST)
            
        if allocation.remaining_quantity < used_quantity:
            return Response({'error': 'Insufficient allocated stock in department'}, status=status.HTTP_400_BAD_REQUEST)
            
        # Update allocation
        allocation.used_quantity += used_quantity
        allocation.remaining_quantity -= used_quantity
        allocation.save()
        
        # Record consumption
        DepartmentConsumption.objects.create(
            department_id=allocation.department_id,
            allocation_id=str(allocation.id),
            item_id=allocation.item_id,
            used_quantity=used_quantity
        )
        
        return Response({'message': 'Usage recorded successfully'})
