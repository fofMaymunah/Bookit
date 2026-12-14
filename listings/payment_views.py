import stripe
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import Booking, Listing, Notification


stripe.api_key = settings.STRIPE_SECRET_KEY


def send_booking_confirmation_email(booking):
    """Send a booking confirmation email to the user after successful payment."""

    try:

       nights = (booking.check_out - booking.check_in).days
       print(f" Nights: {nights}")
       context = {
        'booking': booking, 
        'nights': nights,
       }
      
    
       html_message = render_to_string('emails/booking_confirmation_email.html', context)
       plain_message = strip_tags(html_message)

       print(f"Email rendered, sending to {booking.user.email}...")

       send_mail(
           subject=f'Booking Confirmed - {booking.listing.name}',
           message= plain_message,
           from_email='fofmaimouna678@gmail.com',
           recipient_list=[booking.user.email],
           html_message=html_message,
        )


       print(f"Email sent successfully to {booking.user.email}! ")


    except Exception as e:
        print(f" Error sending email: {e} ")
        import traceback
        traceback.print_exc()

@login_required
def payment_page(request, booking_id):
    """Display the payment page for a booking"""

    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    listing = booking.listing

    # Calculate the total amount for the booking
    nights = (booking.check_out - booking.check_in).days
    amount = listing.price_per_night * nights

    # Create a Stripe PaymentIntent
    try:
        #if no payment intent id exists, create a new one
        if not booking.stripe_payment_intent_id:

            user_email = request.user.email
            if not user_email:
                user_email = f"user_{request.user.id}@example.com"
                print(f"{request.user.username} has no email, using: {user_email}")

            intent = stripe.PaymentIntent.create(
                amount=int(amount * 100),  # Stripe expects amount in cents
                currency='usd',
                metadata={'booking_id': str(booking.id),
                          'user_email': user_email,
            
                },
                receipt_email=user_email,
            )

            #save the payment intent id
            booking.stripe_payment_intent_id = intent.id
            booking.amount = amount
            booking.save()

        else:
            #retrieve the existing payment intent
            intent = stripe.PaymentIntent.retrieve(booking.stripe_payment_intent_id)

        context = {
                'booking': booking,
                'listing': listing,
                'client_secret': intent.client_secret,
                'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
                'amount': amount,
                'nights': nights,

            }

        return render(request, 'listings/payment_page.html', context)
    except Exception as e:
        return render(request, 'listings/payment_error.html', {'error': str(e)})
    

    


@csrf_exempt
@require_POST

def stripe_webhook(request):
    """Handle Stripe webhook events."""

    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return JsonResponse({'error': 'Invalid payload'}, status=400)
    except stripe.error.SignatureVerificationError:
        return JsonResponse({'error': 'Invalid signature'}, status=400)

    print(f" Webhook received! Event type: {event['type']}")  

    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']


        metadata = payment_intent.get('metadata', {}) if hasattr(payment_intent, 'get') else payment_intent.metadata
        print(f"Metadata: {metadata}") 

        booking_id = metadata.get('booking_id') if hasattr(metadata, 'get') else metadata['booking_id']
        print(f"Booking ID from metadata: {booking_id}")

        if booking_id:
            try:
                booking = Booking.objects.get(id=booking_id)

                print(f" Found booking: {booking.id} for user {booking.user.email}")
                booking.stripe_payment_status = 'paid'
                booking.is_confirmed = True
                booking.save()

                Notification.objects.create(
                    User= None,  #all managers can see this
                    notification_type= 'new_booking',
                    message= f"New booking from {booking.user.username} for {booking.listing.name}",
                    link= f'/admin/listings/booking/{booking_id}/change/',
                    is_read= False
                )

                print(f" Booking {booking_id} confirmed! Now sending email...")

                send_booking_confirmation_email(booking)

                print(f"Booking {booking_id} confirmed! ")
            except Booking.DoesNotExist:
                print(f"Booking {booking_id} not found.")

    elif event['type'] == 'payment_intent.payment_failed':
        payment_intent = event['data']['object']   
        metadata = payment_intent.get('metadata', {}) if hasattr(payment_intent, 'get') else payment_intent.metadata
        booking_id = metadata.get('booking_id') if hasattr(metadata, 'get') else metadata['booking_id']

        if booking_id:
            try:
                booking = Booking.objects.get(id=booking_id)
                booking.stripe_payment_status = 'failed'
                booking.save()

                print(f"Booking {booking_id} payment failed for booking.")
            except Booking.DoesNotExist:
                pass

    return JsonResponse({'status': 'success'})

def payment_success(request):
    """Display the payment success page."""
    return render(request, 'listings/payment_success.html')

def payment_cancel(request):
    """Display the payment cancellation page."""
    return render(request, 'listings/payment_cancel.html')   

