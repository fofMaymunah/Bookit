from rest_framework import generics, permissions, filters, serializers
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Listing, Booking
from .serializers import ListingSerializer, BookingSerializer


@api_view(['GET'])
def api_overview(request):
    """List all available API endpoints."""
    return Response({
        'listings': '/api/listings/',
        'listing details': '/api/listings/<id>/',
        'my_bookings': '/api/my-bookings/',
        'create_booking': 'api/bookings/create/',
    })

class ListingListView(generics.ListAPIView):
    """Return all listings - public, no auth required."""
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer
    permission_classes = [permissions.AllowAny]

    filter_backends= [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields= ['listing_type', 'location']
    search_fields= ['name', 'description', 'location']
    ordering_fields= ['price_per_night', 'created_at']
    ordering= ['created_at']  # Default ordering: newest listings first


class ListingDetailView(generics.RetrieveAPIView):
    """Return one specific listing by ID."""
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer
    permission_classes = [permissions.AllowAny]


class MyBookingsView(generics.ListAPIView):
    """Return all bookings for the currently logged-in user."""
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)    


class BookingCreateView(generics.CreateAPIView):
    """Create a new booking via API"""
    serializer_class= BookingSerializer
    permission_classes= [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        """Handle booking creation with overlap validation"""

        listing = serializer.validated_data['listing']

        check_in= serializer.validated_data['check_in']
        check_out= serializer.validated_data['check_out']

        overlapping= Booking.objects.filter(
            listing=listing,
            check_in__lt=check_out,
            check_out__gt=check_in
        ).exists()

        if overlapping:
            raise serializers.ValidationError({
                'error': 'These dates overlap with an existing booking'
            })
        serializer.save(user=self.request.user)
