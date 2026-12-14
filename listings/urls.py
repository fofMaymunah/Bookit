from django.urls import path
from . import views
from . import payment_views

urlpatterns= [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('listings/<int:pk>/', views.listing_detail, name='listing_detail'),
    path('listings/<int:listing_id>/book/', views.create_booking, name='create_booking'),
    path('bookings/<int:booking_id>/pay/', payment_views.payment_page, name='payment_page'),
    path('payment/success/', payment_views.payment_success, name='payment_success'),
    path('payment/cancel/', payment_views.payment_cancel, name='payment_cancel'),
    path('payment/webhook/', payment_views.stripe_webhook, name='stripe_webhook'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('bookings/<int:booking_id>/review/', views.add_review, name='add_review'),
    path('manager/dashboard/', views.manager_dashboard, name='manager_dashboard'),
    path('notifications/', views.get_notifications, name='get_notifications'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
]