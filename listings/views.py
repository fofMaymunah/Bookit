from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from datetime import date
from .models import Listing, Booking
from django.shortcuts import redirect
from .forms import BookingForm
from django.contrib import messages
from .forms import ReviewForm
from django.db import models
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from datetime import timedelta
from django.http import JsonResponse
from .models import Notification



# Create your views here.

def home(request):
    print(f"SORT BY: {request.GET.get('sort', 'default')}")  # Debug line
    """Show listings with search and filter options."""

    #All listing are showing at first
    listings = Listing.objects.all()

    # Search query
    search_query = request.GET.get('search', '')
    if search_query:
        listings = listings.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(location__icontains=search_query)
        )

    # Filter by price range
    listing_type = request.GET.get('listing_type', '')
    if listing_type:
        listings = listings.filter(listing_type=listing_type)

    # Filter by price range
    min_price = request.GET.get('min_price', '')
    max_price =  request.GET.get('max_price', '')

    if min_price:
        listings = listings.filter(price_per_night__gte=min_price) 
    if max_price:
        listings = listings.filter(price_per_night__lte=max_price) 

    #sort
    sort_by = request.GET.get('sort', 'newest')
    
    if sort_by == 'newest':
        listings = listings.order_by('-created_at')
        print(f"Sorting by newest - found {listings.count()} listings")
    elif sort_by == 'price_asc':
        listings = listings.order_by('price_per_night')
        print(f"Sorting by price ascending - found {listings.count()} listings")
    elif sort_by == 'price_desc':
        listings = listings.order_by('-price_per_night')
        print(f"Sorting by price descending - found {listings.count()} listings")
    elif sort_by == 'rating':
        listings = listings.annotate(
            avg_rating=models.Avg('reviews__rating')
        ).order_by('-avg_rating')
        print(f"Sorting by rating - found {listings.count()} listings")
    else:
        listings = listings.order_by('-created_at')
        print(f"Sorting by default (newest) - found {listings.count()} listings")
    
   

#pagination
    paginator = Paginator(listings, 6) # Show 6 listings per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
       'site_name': 'BookIt',
       'listings': page_obj,
       'search_query': search_query,
       'listing_type': listing_type,
       'min_price': min_price,
       'max_price': max_price,
       'sort_by': sort_by,
       'listing_types': Listing._meta.get_field('listing_type').choices,
   }
    return render(request, "listings/home.html", context)



def about(request):
    return render(request, "listings/about.html")

def listing_detail(request, pk):
    """Show detailed information about a listing including reviews"""
    listing = get_object_or_404(Listing, id=pk)
    
    # Get all bookings for this listing (for availability)
    bookings = listing.bookings.all()
    
    # Get reviews and average rating
    reviews = listing.reviews.all()
    average_rating = reviews.aggregate(models.Avg('rating'))['rating__avg']
    
    context = {
        'listing': listing,
        'bookings': bookings,
        'reviews': reviews,
        'average_rating': average_rating,
    }
    return render(request, "listings/listing_detail.html", context)

@login_required
def create_booking(request, listing_id):
    listing= get_object_or_404(Listing, id= listing_id)

    if request.method == "POST":
        form= BookingForm(request.POST, listing=listing)
        if form.is_valid():
            booking= form.save(commit= False)
            booking.listing= listing
            booking.user= request.user
            booking.save()
            return redirect('payment_page', booking_id= booking.id)
        
    else:
        form= BookingForm()

    context= {
                "listing": listing,
                "form": form,
    }
    return render(request, "listings/create_booking.html", context)
   
@login_required
def dashboard(request):
    """ Show all bookings for the logged-in user. """
    bookings= Booking.objects.filter(user=request.user).order_by('-created_at')
    today= date.today()

    upcoming= bookings.filter(check_in__gte=today)
    past= bookings.filter(check_out__lt=today)

    context={
        'upcoming': upcoming,
        'past': past,
        'total_bookings': bookings.count(),
    }

    return render(request, 'listings/dashboard.html', context)

@login_required
def add_review(request, booking_id):
    """Add a review for a completed booking."""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

 # Check if booking is completed and can be reviewed
    if booking.check_in >= date.today():
        messages.error(request, "You can only review completed stays.")
        return redirect('dashboard')

    # Check if already reviewed
    if hasattr(booking, 'review'):
        messages.error(request, "You have already reviewed this booking.")
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.listing = booking.listing
            review.user = request.user
            review.booking = booking
            review.save()
            messages.success(request, "Thank you for your review!")
            return redirect('dashboard')
    else:
        form = ReviewForm()
    
    context = {
        'booking': booking,
        'form': form,
    }
    return render(request, 'listings/add_review.html', context)

@staff_member_required
def manager_dashboard(request):
    """Dashboard for property manager."""

    #get all bookings
    bookings= Booking.objects.all().order_by('-created_at')

    #get today's date
    today= date.today()
    week_ago= today - timedelta(days=7)

    #stats
    total_bookings= bookings.count()
    confirmed_bookings= bookings.filter(is_confirmed= True).count()
    pending_bookings= bookings.filter(is_confirmed= False).count()
    today_checkins= bookings.filter(check_in= today).count()
    today_checkouts= bookings.filter(check_out= today).count()

    #revenue stats
    total_revenue= bookings.filter(is_confirmed= True).aggregate(Sum('amount'))['amount__sum'] or 0
    week_revenue= bookings.filter(is_confirmed= True, created_at__gte= week_ago).aggregate(Sum('amount'))['amount__sum'] or 0


    #recent bookings(last 7 days)
    recent_bookings= bookings.filter(created_at__gte= week_ago)[:20]

    #Bookings by listing
    bookings_by_listing= Booking.objects.values('listing__name').annotate(total= Count('id')).order_by('-total')[:5]

    context={
        'total_bookings': total_bookings,
        'confirmed_bookings': confirmed_bookings,
        'pending_bookings': pending_bookings,
        'today_checkins': today_checkins,
        'today_checkouts': today_checkouts,
        'total_revenue': total_revenue,
        'week_revenue': week_revenue,
        'recent_bookings': recent_bookings,
        'bookings_by_listing': bookings_by_listing,
    }
    return render(request, 'listings/manager_dashboard.html', context)

@login_required
def get_notifications(request):
    """Get unread notifications for staff users"""


    #only staff users can see notifications
    if not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status= 403)

    #get unread notifications latest 20
    notifications= Notification.objects.filter(is_read= False)[:20]

    data= {
        'count': notifications.count(),
        'notifications': [
            {

                'id': n.id,
                'type': n.get_notifications_type_display(),
                'message': n.message,
                'link': n.link,
                'created_at': n.created_at.strftime('%Y-%m-%d %H:%M'),
                'is_read': n.is_read,
            }
            for n in notifications
        ]
    }
    return JsonResponse(data)
@login_required
def mark_notification_read(request, notification_id):
    """Mark a notification as read"""
    
    # Only staff users can mark notifications as read
    if not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    notification = get_object_or_404(Notification, id=notification_id)
    notification.is_read = True
    notification.save()
    return JsonResponse({'status': 'success'})


@login_required
def mark_all_notifications_read(request):
    """Mark all notifications as read"""
    
    if not request.user.is_staff:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    count = Notification.objects.filter(is_read=False).update(is_read=True)
    return JsonResponse({'status': 'success', 'count': count})  
