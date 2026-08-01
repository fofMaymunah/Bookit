from django.urls import path
from . import views

urlpatterns= [
    path('', views.home, name='home'),
    path('', views.about, name= 'about' ),
    path('listings/<int:listing_id>/', views.listing_detail, name='listing_detail'),
    path('listings/<int:listing_id>/book/', views.create_booking, name='create_booking'),
]