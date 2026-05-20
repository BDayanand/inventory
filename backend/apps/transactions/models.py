from django.db import models


class Transaction(models.Model):
    TRANSACTION_TYPE_CHOICES = [
        ('REQUEST', 'Request'),
        ('ISSUE', 'Issue'),
        ('RETURN', 'Return'),
        ('RESTOCK', 'Restock'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('COMPLETED', 'Completed'),
        ('REJECTED', 'Rejected'),
    ]
    
    item_id = models.CharField(max_length=255, db_index=True)
    type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, db_index=True)
    quantity = models.IntegerField()
    requester_uid = models.CharField(max_length=255, default='', db_index=True)
    requester_name = models.CharField(max_length=255, default='')
    department = models.CharField(max_length=255, default='')
    notes = models.TextField(default='')
    processed_by = models.CharField(max_length=255, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    linked_transaction_id = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.type} - {self.quantity} (ID: {self.id})"
    
    class Meta:
        db_table = 'transaction'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['item_id', '-created_at']),
            models.Index(fields=['requester_uid', '-created_at']),
            models.Index(fields=['type', 'status']),
            models.Index(fields=['-created_at']),
        ]
