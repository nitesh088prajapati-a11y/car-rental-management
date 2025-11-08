
from django.db import models
from django.contrib.auth.models import User
from datetime import datetime
from decimal import Decimal
from django.utils import timezone

# 🔹 Profile Model
class Profile(models.Model):
    username = models.CharField(max_length=20, unique=True)
    password = models.CharField(max_length=255)
    email = models.EmailField(max_length=30, unique=True)
    phone = models.CharField(max_length=10, unique=True)
    def __str__(self):
        return self.username


#  Car Model
class Car(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='cars/')
    brand = models.CharField(max_length=100)
    rent_per_hour = models.DecimalField(max_digits=10, decimal_places=2)
    rent_per_km = models.DecimalField(max_digits=10, decimal_places=2)
    
    def save(self, *args, **kwargs):
        # Your custom logic here if needed
        super().save(*args, **kwargs) 
    def __str__(self):
        return f"{self.brand} {self.name}"


#  CarModel Table
class CarModel(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='models')
    image = models.ImageField(upload_to='cars/', blank=True, null=True)
    model_name = models.CharField(max_length=100)
    fuel_type = models.CharField(max_length=50)
    transmission = models.CharField(max_length=50)
    color = models.CharField(max_length=20)
    car_num = models.CharField(max_length=25, unique=True)
    sit = models.CharField(max_length=15)
    rent_per_hour = models.DecimalField(max_digits=10, decimal_places=2)
    rent_per_km = models.DecimalField(max_digits=10, decimal_places=2)
    def __str__(self):
        return f"{self.car.name} - {self.model_name}"


# 🔹 Booking Table
class Booking(models.Model):
    RENT_CHOICES = [
        ('hour', 'By Hour'),
        ('km', 'By Kilometer'),
    ]
    user = models.ForeignKey(Profile, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    rent_type = models.CharField(max_length=10, choices=RENT_CHOICES)
    start_date = models.DateTimeField(null=True, blank=True)
    payment_status = models.CharField(max_length=20, default="Pending")
    end_date = models.DateTimeField(blank=True, null=True)
    distance = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    total_time = models.FloatField(null=True, blank=True)  # ← Ne
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.car.name} ({self.rent_type})"
