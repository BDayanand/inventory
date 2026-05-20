from django.db import models

class ComplianceRecord(models.Model):
    item_id = models.CharField(max_length=255, db_index=True)
    standards = models.JSONField(default=list)
    details = models.TextField(default='')
    recorded_by = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_record'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['item_id', '-created_at']),
        ]
