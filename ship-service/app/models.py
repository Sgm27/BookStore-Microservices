import uuid
from django.db import models

class Shipment(models.Model):
    METHOD_CHOICES = [('standard', 'Standard'), ('express', 'Express')]
    STATUS_CHOICES = [('pending', 'Pending'), ('shipped', 'Shipped'), ('delivered', 'Delivered')]
    order_id = models.IntegerField()
    address = models.TextField()
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='standard')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    tracking_code = models.CharField(max_length=50, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.tracking_code:
            self.tracking_code = uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)
