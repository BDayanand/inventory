from django.db import models

class Notification(models.Model):
    TYPE_CHOICES = [
        ('LOW_STOCK', 'Low Stock'),
        ('EXPIRY_ALERT', 'Expiry Alert'),
        ('TRANSACTION', 'Transaction'),
    ]
    
    user_uid = models.CharField(max_length=255, db_index=True)
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    item_id = models.CharField(max_length=255, null=True, blank=True)
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'notification'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user_uid', 'is_read', '-created_at']),
        ]
