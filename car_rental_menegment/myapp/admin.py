from django.contrib import admin
from .models import Profile, Car, CarModel, Booking

admin.site.site_header = "Car Rental Admin Dashboard"
admin.site.site_title = "Car Rental Admin Panel"
admin.site.index_title = "Welcome to Car Rental Management System"

admin.site.register(Profile)

admin.site.register(Car)
admin.site.register(CarModel)
admin.site.register(Booking)
