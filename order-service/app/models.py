from django.db import models

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'), ('paid', 'Paid'),
        ('shipping', 'Shipping'), ('delivered', 'Delivered'), ('cancelled', 'Cancelled')
    ]
    customer_id = models.IntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20)
    shipping_method = models.CharField(max_length=20, default='standard')
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book_id = models.IntegerField()
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
