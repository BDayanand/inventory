from django.db import models

class Supplier(models.Model):
    name = models.CharField(max_length=255, unique=True, db_index=True)
    contact_person = models.CharField(max_length=255, default='')
    phone = models.CharField(max_length=20, default='')
    email = models.EmailField(default='')
    address = models.TextField(default='')
    website = models.URLField(default='', blank=True)
    payment_terms = models.CharField(max_length=255, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'supplier'
        ordering = ['name']
