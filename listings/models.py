from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Listing(models.Model):

    LISTING_TYPES = [
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('condo', 'Condo'),
        ('villa', 'Villa'),
        ('cabin', 'Cabin'),
        ('bungalow', 'Bungalow'),
        ('loft', 'Loft'),
        ('studio', 'Studio'),
        ('townhouse', 'Townhouse'),
        ('rbnb', 'Rbnb'),
        ('hotel', 'Hotel Room'),
        ('beach_house', 'Beach House'),
        ('cottage', 'Cottage'),
        ('farmhouse', 'Farmhouse'),
        ('castle', 'Castle'),
    ]

    name = models.CharField(max_length=200)

    listing_type = models.CharField(
        max_length=20,
        choices=LISTING_TYPES
    )

    name= models.CharField(max_length=200)
    description= models.TextField()
    location= models.CharField(max_length=200)
    price_per_night= models.DecimalField(max_digits=8, decimal_places=2)
    image= models.ImageField(upload_to='listings/', blank=True, null=True)
    created_at= models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
class Booking(models.Model):
    listing= models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="bookings")
    user= models.ForeignKey(User, on_delete= models.CASCADE, related_name= "bookings")
    check_in= models.DateField()
    check_out= models.DateField()
    created_at= models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.listing.name} ({self.check_in} to {self.check_out})"