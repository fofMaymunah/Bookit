from rest_framework import serializers
from .models import Listing, Booking

class ListingSerializer(serializers.ModelSerializer):
    listing_type_display= serializers.CharField(
        source= 'get_listing_type_display',
        read_only= True
    )
    class Meta:
        model= Listing
        fields= [
            'id',
            'name',
            'listing_type',
            'listing_type_display',
            'description',
            'location',
            'price_per_night',
            'created_at',
        ]

class BookingSerializer(serializers.ModelSerializer):
    user= serializers.StringRelatedField(read_only= True)
    #listing= serializers.StringRelatedField(read_only= True)

   # listing_id= serializers.PrimaryKeyRelatedField(
   #     queryset= Listing.objects.all(),
   #     source= 'listing',
   #     write_only= True
    #)

    class Meta:
        model= Booking
        fields= [
            'id',
            'listing',
            'user',
            'check_in',
            'check_out',
            'created_at',
        ]
        read_only_fields= ['user', 'created_at']
