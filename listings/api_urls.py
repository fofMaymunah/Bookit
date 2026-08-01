from django.urls import path
from . import api_views

urlpatterns = [
    path('', api_views.api_overview, name='api-overview'),
    path('listings/', api_views.ListingListView.as_view(), name='api-listings'),
    path('listings/<int:pk>/', api_views.ListingDetailView.as_view(), name='api-listing-detail'),
    path('my-bookings/', api_views.MyBookingsView.as_view(), name='api-my-bookings'),
    path('bookings/create/', api_views.BookingCreateView.as_view(), name='api-booking-create'),
]