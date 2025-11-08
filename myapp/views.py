from django.shortcuts import render, redirect, get_list_or_404
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.template import loader
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login,logout
from .forms import BookingForm
from datetime import datetime
from .models import Booking, CarModel
from django.contrib.auth.decorators import login_required
from .models import CarModel, Booking
from django.utils import timezone
from decimal import Decimal
from django.conf import settings
from .models import Car, Booking, Profile, CarModel
from django.db import IntegrityError


# Create your views here.


def home(request):
     user = None
     if "user_id" in request.session:
        try:
            user = Profile.objects.get(id=request.session["user_id"])
        except Profile.DoesNotExist:
            user = None
     return render(request, "index.html")


def loginn(request):
    if request.method == "POST":
        username = request.POST.get("name")
        password = request.POST.get("password")
        try:
            user = Profile.objects.get(username=username, password=password)
            request.session["user_id"] = user.id
            messages.success(request, "login")
            return redirect("home")
        except User.DoesNotExist:
            messages.error(request, "user not found")
            return render(request, "login.html")
    return render(request, "login.html")

def logout_view(request):
    # Remove user_id from session if it exists
    if "user_id" in request.session:
        del request.session["user_id"]
        messages.info(request, "Logout successfully!")
    else:
        messages.warning(request, "You are not logged in.")
    
    return redirect("loginn")



def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "password not match")
            return redirect("register")

        if Profile.objects.filter(username=username).exists():
            messages.error(request, "username already exists")
            return redirect("register")

        if Profile.objects.filter(email=email).exists():
            messages.error(request, "email alredy exists")
            return redirect("register")

        if len(phone) > 10:
            messages.error(request, "Only 10 digit phone number allowed")
            return redirect("register")

        if Profile.objects.filter(phone=phone).exists():
            messages.error(request, "phone number alredy exists")
            return redirect("register")
        # user=User.objects.create_user(username=username,email=email,password=password)
        # user.save()
        Profile.objects.create(
            username=username, email=email, phone=phone, password=password )
        # user.save()
        messages.success(request, "Registration successfuly plese login::>")
        return redirect("loginn")
    return render(request, "register.html")


def contect(request):
    return render(request, "contect.html")


def about(request):
    return render(request, "about.html")


def categori(request):
    cars = Car.objects.all()  
    return render(request, "categori.html", {"cars": cars})
    


def cat1(request, id):
    car = get_object_or_404(Car, id=id)
    return render(request, "cat1.html", {"car": car})


def deteils(request, id):
    variant = get_object_or_404(CarModel, id=id)

    return render(request, "deteils.html", {"variant": variant})


def navbar(request):
    return render(request, "navbar.html")


def footer(request):
    return render(request, "footer.html")


def book(request, car_id):
    if "user_id" not in request.session:
        return redirect("loginn")
    
    profile = get_object_or_404(Profile, id=request.session["user_id"])
    car = get_object_or_404(Car, id=car_id)

    if request.method == "POST":
        name = request.POST.get("name")
        phone = request.POST.get("phone")
        rent_type = request.POST.get("rent_type")
        distance = request.POST.get("distance")

        start_date_str = request.POST.get("start_date")
        end_date_str = request.POST.get("end_date")

        if start_date_str:
            start_date = timezone.make_aware(datetime.fromisoformat(start_date_str))
        else:
            start_date = timezone.now()

        if end_date_str:
            end_date = timezone.make_aware(datetime.fromisoformat(end_date_str))
        else:
            end_date = None

        if end_date:
            duration = (end_date - start_date).total_seconds() / 3600
        else:
            duration = 0

        #  Calculate total amount
        total_amount = Decimal(0)
        if rent_type == "hour" and end_date:
            total_amount = Decimal(duration) * Decimal(
                getattr(car, "rent_per_hour", 100) )
        elif rent_type == "km" and distance:
            total_amount = Decimal(distance) * Decimal(getattr(car, "rent_per_km", 10))

        #  Create booking (Profile instance assign)
        booking = Booking.objects.create(
            user=profile,
            car=car,
            name=name,
            phone=phone,
            rent_type=rent_type,
            start_date=start_date,
            end_date=end_date,
            distance=distance if distance else None,
            total_amount=total_amount, )
        return redirect("success", booking_id=booking.id)
    return render(request, "book.html", {"car": car})


def success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.start_date and booking.end_date:
        duration = booking.end_date - booking.start_date
        total_hours = round(duration.total_seconds() / 3600, 2)
        booking.total_time = total_hours
        booking.save()
    total_km = booking.distance if booking.distance else 0
    context = {
        "booking": booking,
        "total_hours": booking.total_time or 0,
        "total_km": total_km,  }
    return render(request, "success.html", context)


# ===============================

def payment(request, booking_id):
    if "user_id" not in request.session:
        return redirect("loginn")

    profile = get_object_or_404(Profile, id=request.session["user_id"])

    booking = get_object_or_404(Booking, id=booking_id, user=profile)

    if request.method == "POST":
        booking.payment_status = "Successful"
        booking.save()
        return redirect("order_list")

    return render(request, "payment.html", {"booking": booking})


# ===============================
def footer(request):
    return render(request, "footer.html")


def order_list(request):
    if "user_id" not in request.session:
        return redirect("loginn")

    profile = Profile.objects.get(id=request.session["user_id"])
    orders = Booking.objects.filter(user=profile).order_by("-created_at")

    return render(request, "order.html", {"order": orders})


def order_detail(request, booking_id):
    if "user_id" not in request.session:
        return redirect("loginn")
    profile = Profile.objects.get(id=request.session["user_id"])
    booking = get_object_or_404(Booking, id=booking_id, user=profile)
    return render(request, "order_detail.html", {"booking": booking})


# adimn

@login_required
def admin_dashboard(request):
    total_users = Profile.objects.count()
    total_cars = Car.objects.count()
    total_bookings = Booking.objects.count()

    return render(
        request,
        "admin/admin_dashboard.html",
        {
            "total_users": total_users,
            "total_cars": total_cars,
            "total_bookings": total_bookings,
        },
    )


@login_required
def admin_cars(request):
    query = request.GET.get("q")
    if query:
        cars = Car.objects.filter(name__icontains=query)
    else:
        cars = Car.objects.all()
    return render(request, "admin/admin_cars.html", {"cars": cars, "query": query})


@login_required
def admin_bookings(request):
    query = request.GET.get("q")
    filter_status = request.GET.get("status")

    bookings = Booking.objects.all().order_by("-created_at")

    if query:
        bookings = bookings.filter(user__username__icontains=query)
    if filter_status and filter_status != "All":
        bookings = bookings.filter(payment_status=filter_status)

    return render(
        request,
        "admin/admin_bookings.html",
        {"bookings": bookings, "query": query, "filter_status": filter_status or "All"},
    )


@login_required
def admin_users(request):
    query = request.GET.get("q")
    if query:
        users = Profile.objects.filter(username__icontains=query)
    else:
        users = Profile.objects.all()
    return render(request, "admin/admin_user.html", {"users": users, "query": query})


@login_required
def add_car(request):
    if request.method == "POST":
        name = request.POST["name"]
        brand = request.POST["brand"]
        rent_per_hour = request.POST["rent_per_hour"]
        rent_per_km = request.POST["rent_per_km"]
        image = request.FILES.get("image")

        Car.objects.create(
            name=name,
            brand=brand,
            rent_per_hour=rent_per_hour,
            rent_per_km=rent_per_km,
            image=image,
        )
        messages.success(request, "Car Added Successfully!")
        return redirect("admin_cars")

    return render(request, "admin/add_car.html")


@login_required
def edit_car(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    if request.method == "POST":
        car.name = request.POST["name"]
        car.brand = request.POST["brand"]
        car.rent_per_hour = request.POST["rent_per_hour"]
        car.rent_per_km = request.POST["rent_per_km"]
        if "image" in request.FILES:
            car.image = request.FILES["image"]
        car.save()
        messages.success(request, "Car Updated Successfully!")
        return redirect("admin_cars")

    return render(request, "admin/edit_car.html", {"car": car})


@login_required
def delete_car(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    car.delete()
    messages.success(request, "Car Deleted Successfully!")
    return redirect("admin_cars")


@login_required
def car_model(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    car_models = CarModel.objects.filter(car=car)

    return render(
        request, "admin/admin_carmodel.html", {"car": car, "car_models": car_models}
    )



@login_required
def add_car_model(request):
    cars = Car.objects.all()
    if request.method == "POST":
        car_id = request.POST["car"]
        model_name = request.POST["model_name"]
        fuel_type = request.POST["fuel_type"]
        transmission = request.POST["transmission"]
        color = request.POST["color"]
        car_num = request.POST["car_num"]
        sit = request.POST["sit"]
        rent_per_hour = request.POST["rent_per_hour"]
        rent_per_km = request.POST["rent_per_km"]
        image = request.FILES.get("image")

        try:
            CarModel.objects.create(
                car_id=car_id,
                model_name=model_name,
                fuel_type=fuel_type,
                transmission=transmission,
                color=color,
                car_num=car_num,
                sit=sit,
                rent_per_hour=rent_per_hour,
                rent_per_km=rent_per_km,
                image=image,
            )
            messages.success(request, "Car Model added successfully ✅")
        except IntegrityError:
            messages.error(request, f"Car number '{car_num}'")

        car = get_object_or_404(Car, id=car_id)
        return redirect("car_model", car_id=car_id)

    return render(request, "admin/admin_add_carmodel.html", {"cars": cars})


#  Edit Car Model
@login_required
def edit_car_model(request, model_id):
    car_model = get_object_or_404(CarModel, id=model_id)
    cars = Car.objects.all()

    if request.method == "POST":
        car_model.car_id = request.POST["car"]
        car_model.model_name = request.POST["model_name"]
        car_model.fuel_type = request.POST["fuel_type"]
        car_model.transmission = request.POST["transmission"]
        car_model.color = request.POST["color"]
        car_model.car_num = request.POST["car_num"]
        car_model.sit = request.POST["sit"]
        car_model.rent_per_hour = request.POST["rent_per_hour"]
        car_model.rent_per_km = request.POST["rent_per_km"]
        if "image" in request.FILES:
            car_model.image = request.FILES["image"]

        car_model.save()
        messages.success(request, "Car Model updated successfully ")
        return redirect("car_model", car_id=car_model.car.id)

    return render(
        request,
        "admin/admin_edit_carmodel.html",
        {"car_model": car_model, "cars": cars},
    )


#  Delete Car Model
@login_required
def delete_car_model(request, model_id):
    car_model = get_object_or_404(CarModel, id=model_id)
    car_id = car_model.car.id
    car_model.delete()
    messages.success(request, "Car Model deleted successfully ")
    return redirect("car_model", car_id=car_id)


#======================api car model ============================

# def get_car(request):
#     cars = CarModel.objects.all().values("id", "model_name", "price")
#     return JsonResponse(list(cars), safe=False)


# @api_view(["GET"])
# def Get_car(request):
#     car=Car.objects.all()
#     serializer=carserializer(Car,many=True)
    
   
   
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Car,Profile
from django.views.decorators.csrf import csrf_exempt

from .serializers import CarSerializer,ProfileSerializer
from rest_framework import status

@api_view(["GET"])
def get_car(request):
    cars = Car.objects.all()
    serializer = CarSerializer(cars, many=True)
    return Response(serializer.data)


@api_view(["POST"])
def add_car(request):
    serializer = CarSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(
            {"message": "Car added successfully", "data": serializer.data},
            status=status.HTTP_201_CREATED
        )
    return Response(
        {"errors": serializer.errors},
        status=status.HTTP_400_BAD_REQUEST
    )
    
    
    
@csrf_exempt      
@api_view(["PUT"])  
def update_car(request, id):
    try:
        car=Car.objects.get(id=id) 
    except Car.DoesNotExist:
        return Response({"erorr":"not found"},status=status.HTTP_404_NOT_FOUND)
    serializer=CarSerializer(car,data=request.data,partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({"message":"car update succesfully","data":serializer.data},status=200)
    return Response({"error":serializer.errors},status=status.HTTP_400_BAD_REQUEST) 



@api_view(["DELETE"])
def delete_car(request,id):
    try:
        car=Car.objects.get(id=id)
        car.delete()    
        return Response({"message":"delete model successfully"},status=status.HTTP_200_OK)
    except Car.DoesNotExist:
        return Response({"error":"not found"},status=status.HTTP_400_BAD_REQUEST)
    
    
@api_view(["PATCH"])
def patch_car(request,id):
    try:
        car=Car.objects.get(id=id)
    except Car.DoesNotExist:
        return Response({"error":"not found"},status=status.HTTP_404_NOT_FOUND)
    serializer=CarSerializer(car,data=request.data,partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({"message":"data update successfully"}, status=status.HTTP_200_OK)
    
    
    
@api_view(["GET"])
def get_by_id(request,id):
    car=Car.objects.get(id=id)
    serializer=CarSerializer(car,Partial=True)
    return Response(serializer.data)   
   

# ==========profile apis ======================

@api_view(["GET"])
def regester_data(request):
    userr=Profile.objects.all()
    serializer=ProfileSerializer(userr,many=True)
    return Response(serializer.data)   


@csrf_exempt    
@api_view(["POST"])
def post_register(request):
    serializer=ProfileSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response({"message":"user add succesfully"},status=status.HTTP_200_OK)
    return Response({"error":"not valid data"},status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(["PUT"])
def  put_regester(request,id):
    try:
        profir=Profile.objects.get(id=id)
    except Profile.DoesNotExist:
        return Response({"error":"user not found "},status= status.HTTP_400_BAD_REQUEST)
    serializer= ProfileSerializer(profir,data=request.data,partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({"message":"update user daata successfully"},status=status.HTTP_200_OK)
    return Response({"error":"not found "},status=status.HTTP_400_BAD_REQUEST) 

@api_view(["DELETE"])
def delete_regester(request,id):
    try:
        user=Profile.objects.get(id=id)
        user.delete()
        return Response({"message":"user delete successfully"},status=status.HTTP_200_OK)
    except Profile.DoesNotExist:
        return Response({"error":"user not exixts"},status=status.HTTP_400_BAD_REQUEST)
    


@api_view(["PATCH"])
def patch_regester(request,id):
    try:
        user=Profile.objects.get(id=id)
    except Profile.DoesNotExist:
        return Response({"error":"not found user"},status=status.HTTP_404_NOT_FOUND) 
    serializer=ProfileSerializer(user,data=request.data,partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response({"message":"update data sucessfully"},status=status.HTTP_200_OK) 
    return Response({"error":"not found"},status=status.HTTP_304_NOT_MODIFIED)
      