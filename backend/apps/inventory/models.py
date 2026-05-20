from django.db import models
from apps.auth_app.models import User


class InventoryItem(models.Model):
    # Basic info
    name = models.CharField(max_length=255, db_index=True)
    item_code = models.CharField(max_length=255, unique=True, db_index=True)
    category = models.CharField(max_length=255, db_index=True)
    location = models.CharField(max_length=255, db_index=True)
    unit = models.CharField(max_length=50, default='unit')
    description = models.TextField(default='')
    manufacturer = models.CharField(max_length=255, default='')
    
    # References
    supplier_id = models.CharField(max_length=255, null=True, blank=True)
    department = models.CharField(max_length=255, default='', blank=True)
    
    # Barcode/Batch info
    barcode = models.CharField(max_length=255, default='')
    lot_number = models.CharField(max_length=255, default='')
    batch_number = models.CharField(max_length=255, default='')
    
    # Expiry
    expiry_date = models.DateField(null=True, blank=True, db_index=True)
    
    # Quantity
    total_quantity = models.IntegerField(default=0)
    available_quantity = models.IntegerField(default=0)
    issued_quantity = models.IntegerField(default=0)
    minimum_threshold = models.IntegerField(default=10)
    is_low_stock = models.BooleanField(default=False, db_index=True)
    
    # Compliance
    compliance_standards = models.JSONField(default=list)
    usage_history = models.JSONField(default=list)
    
    # Audit
    created_by = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_by = models.CharField(max_length=255, default='')
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.item_code} - {self.name}"
    
    class Meta:
        db_table = 'inventory_item'
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['item_code']),
            models.Index(fields=['category']),
            models.Index(fields=['location']),
            models.Index(fields=['is_low_stock']),
            models.Index(fields=['expiry_date']),
            models.Index(fields=['department']),
            models.Index(fields=['-updated_at']),
        ]
