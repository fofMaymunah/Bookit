from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Listing
from .forms import BookingForm

# Create your views here.

def home(request):
    context={
        "site_name": "BookIt",
        "listings": Listing.objects.all(),
    
    }
    return render(request, "listings/home.html", context)

def about(request):
    return render(request, "listings/about.html")

def listing_detail(request, listing_id):
    listing= get_object_or_404(Listing, id=listing_id)
    context= {
        "listing": listing,
        "bookings": listing.bookings.all(),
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
            return redirect('listing_detail', listing_id= listing_id)
    else:
        form= BookingForm()

    context= {
                "listing": listing,
                "form": form,
    }
    return render(request, "listings/create_booking.html", context)
