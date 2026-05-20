from django.db import models

class WastageRecord(models.Model):
    item_id = models.CharField(max_length=255, db_index=True)
    item_code = models.CharField(max_length=255, default='')
    quantity = models.IntegerField()
    reason = models.CharField(max_length=255, default='Unknown')
    recorded_by = models.CharField(max_length=255)
    notes = models.TextField(default='')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'wastage_record'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['item_id', '-created_at']),
        ]
