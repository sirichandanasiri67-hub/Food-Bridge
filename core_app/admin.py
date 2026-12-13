from django.contrib import admin
from .models import UserProfile, FoodRequest

admin.site.register(UserProfile)
admin.site.register(FoodRequest)