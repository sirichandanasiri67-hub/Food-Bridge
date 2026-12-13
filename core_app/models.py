from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    USER_TYPES = (
        ('agent', 'Delivery Agent'),
        ('receiver', 'Food Receiver/NGO'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    user_type = models.CharField(max_length=10, choices=USER_TYPES)
    phone_number = models.CharField(max_length=15)
    language = models.CharField(max_length=5, default='te') # 'te' for Telugu, 'en' for English

    def __str__(self):
        return f"{self.user.username} - {self.user_type}"

class FoodRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending Collection'),
        ('fresh', 'Quality Passed (Fresh)'),
        ('spoiled', 'Rejected (Spoiled)'),
        ('delivered', 'Delivered Successfully'),
    )
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='requests')
    agent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='deliveries')
    location_lat = models.FloatField()
    location_lng = models.FloatField()
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - {self.status}"