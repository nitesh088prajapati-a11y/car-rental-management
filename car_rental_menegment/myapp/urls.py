from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("", views.home, name="home"),
    path("loginn/", views.loginn, name="loginn"),
    path('logout_view',views.logout_view,name="logout_view"),
    path("register/", views.register, name="register"),
    path("about/", views.about, name="about"),
    path("contect/", views.contect, name="contect"),
    path("navbar/", views.navbar, name="navbar"),
    path("footer/", views.footer, name="footer"),

    path("categori/", views.categori, name="categori"),
    path("cat1/<int:id>/", views.cat1, name="cat1"),
    path("deteils/<int:id>/", views.deteils, name="deteils"),
    path("book/<int:car_id>/", views.book, name="book"),
    path("success/<int:booking_id>/", views.success, name="success"),
    path("payment/<int:booking_id>", views.payment, name="payment"),
    path("orders/", views.order_list, name="order_list"),
    path("order/<int:booking_id>/", views.order_detail, name="order_detail"),

    # admin dashboard
    path("adminn/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-cars/", views.admin_cars, name="admin_cars"),
    path("admin-bookings/", views.admin_bookings, name="admin_bookings"),
    path("admin-users/", views.admin_users, name="admin_users"),

    path("add-car/", views.add_car, name="add_car"),
    path("edit-car/<int:car_id>/", views.edit_car, name="edit_car"),
    path("delete-car/<int:car_id>/", views.delete_car, name="delete_car"),

    path("car_model/<int:car_id>/", views.car_model, name="car_model"),
    path("add_car_model/", views.add_car_model, name="add_car_model"),
    path("edit_car_model/<int:model_id>/", views.edit_car_model, name="edit_car_model"),
    path("delete_car_model/<int:model_id>/", views.delete_car_model, name="delete_car_model"),
    
    
    
    
    
    
    
    
    
    
  
       path('cars', views.get_car, name='get_car'),  #  API car model
       path('add_car/',views.add_car,name="add_car"),
       path('update_car/<int:id>',views.update_car,name="update_car"),
       path('delete_car/<int:id>',views.delete_car,name="delete_car"),
       path('patch_car/<int:id>',views.patch_car,name="patch_car"),
       path('get_by_id/<int:id>',views.get_by_id,name="get_by_id"),
       
    #    api profile model
      
       path('regester_data',views.regester_data,name="regester_data"),
       path('post_regester',views.post_register,name="post_regestr"),
       path('put_regester/<int:id>',views.put_regester,name="put_regester"),
       path('delete_regester/<int:id>',views.delete_regester,name="delete_regester"),
       path('patch_regester/<int:id>',views.patch_regester,name="patch_regester"),



]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
