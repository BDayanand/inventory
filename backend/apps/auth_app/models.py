from django.db import models
from django.utils import timezone


class User(models.Model):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('STAFF', 'Staff'),
    ]
    
    uid = models.CharField(max_length=255, unique=True, db_index=True)
    email = models.EmailField(default='')
    display_name = models.CharField(max_length=255, default='')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STAFF')
    department = models.CharField(max_length=255, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    @property
    def is_authenticated(self):
        return True
    
    @property
    def is_active(self):
        return True
    
    def __str__(self):
        return f"{self.display_name} ({self.email})"
    
    class Meta:
        db_table = 'inventory_user'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['uid']),
            models.Index(fields=['role']),
            models.Index(fields=['-created_at']),
        ]
