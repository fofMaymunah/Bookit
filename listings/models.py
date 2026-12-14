from django.db import models
from django.contrib.auth.models import User
from datetime import date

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

    stripe_payment_intent_id= models.CharField(max_length=255, blank=True, null=True)
    stripe_payment_status= models.CharField(max_length=50, default='pending', choices=[('pending', 'Pending Payment'), ('paid', 'Paid'), ('failed', 'Payment Failed'), ('refunded', 'Refunded')])
    amount= models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_confirmed= models.BooleanField(default=False)

    can_review= models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.listing.name} ({self.check_in} to {self.check_out})"

class Review(models.Model):
    """User reviews for a listing.""" 
    listing= models.ForeignKey(Listing, on_delete=models.CASCADE, related_name="reviews")
    user= models.ForeignKey(User, on_delete=models.CASCADE, related_name="reviews")

    rating= models.IntegerField(choices=[(i, i) for i in range(1, 6)]) # 1 to 5 stars
    comment= models.TextField(blank= True)
    created_at= models.DateTimeField(auto_now_add= True)

    class Meta:
        unique_together= ('listing', 'user') # Ensure a user can only review a listing once

    def __str__(self):
        return f"{self.user.username} - {self.listing.name}: ({self.rating} ⭐stars)"    

class Notification(models.Model):
    """In-app notifications for managers"""

    NOTIFICATIONS_TYPES= [
        ('new_booking', 'New Booking'),
        ('payment_received', 'Payment Recieved'),
        ('booking_cancelled', 'Booking Cancelled'),
        ('review_received', 'Review Received'),
    ]
    user= models.ForeignKey(User, on_delete=models.CASCADE, null= True)
    notification_type= models.CharField(max_length=50, choices=NOTIFICATIONS_TYPES)
    message= models.TextField
    link= models.CharField(max_length=255, blank=True)
    is_read= models.BooleanField(default= False)
    created_at= models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering= ['-created_at']


    def __str__(self):
        return f"{self.get_notification_type_display()}: {self.message[:50]}"