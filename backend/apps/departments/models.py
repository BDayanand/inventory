from django.db import models

class Department(models.Model):
    name = models.CharField(max_length=255, unique=True, db_index=True)
    description = models.TextField(default='')
    contact_info = models.CharField(max_length=255, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'department'
        ordering = ['name']

class DepartmentAllocation(models.Model):
    department_id = models.CharField(max_length=255, db_index=True)
    item_id = models.CharField(max_length=255, db_index=True)
    allocated_quantity = models.IntegerField()
    used_quantity = models.IntegerField(default=0)
    remaining_quantity = models.IntegerField()
    allocated_by = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'department_allocation'
        ordering = ['-created_at']

class DepartmentConsumption(models.Model):
    department_id = models.CharField(max_length=255, db_index=True)
    allocation_id = models.CharField(max_length=255, db_index=True)
    item_id = models.CharField(max_length=255, db_index=True)
    used_quantity = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'department_consumption'
        ordering = ['-created_at']
