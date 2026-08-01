import pytest
from django.contrib.auth.models import User
from django.test import Client
from datetime import date, timedelta
from listings.models import Listing, Booking

@pytest.fixture
def user(db):
    return User.objects.create_user(
        username='testuser',
        password='testpass123',
    )

@pytest.fixture
def listing(db):
    return Listing.objects.create(
        name='Test Cabin',
        listing_type='cabin',
        description='A test cabin',
        location='test location',
        price_per_night=100.00,

    )

@pytest.fixture
def client_logged_in(user):
    client= Client()
    client.login(username='testuser', password='testpass123')
    return client


@pytest.mark.django_db
def test_listing_str(listing):
    assert str(listing) == 'Test Cabin'


@pytest.mark.django_db
def test_booking_str(listing, user):
    booking= Booking.objects.create(
        listing=listing,
        user=user,
        check_in=date(2026, 8, 1),
        check_out=date(2026, 8, 5),
    )
    assert 'testuser' in str(booking)
    assert 'Test Cabin' in str(booking)


@pytest.mark.django_db
def test_no_overlap_allowed(listing, user, client_logged_in):
    """A booking that overlaps an existing booking should be rejected."""
    Booking.objects.create(
        listing=listing,
        user=user,
        check_in=date(2026, 8, 1),
        check_out=date(2026, 8, 7),
    )
    response= client_logged_in.post(
        f'/listings/{listing.id}/book/',
        {
            'check_in': '2026-08-04',
            'check_out': '2026-08-10',
        }
    )
    assert response.status_code == 200
    assert Booking.objects.filter(listing=listing).count() == 1


@pytest.mark.django_db
def test_non_overlapping_booking_succeeds(listing, user, client_logged_in):
    """A booking that does not overlap an existing booking should be saved successfully."""
    Booking.objects.create(
        listing=listing,
        user=user,
        check_in=date(2026, 8, 1),
        check_out=date(2026, 8, 7),
    )
    response= client_logged_in.post(
        f'/listings/{listing.id}/book/',
        {
            'check_in': '2026-08-10',
            'check_out': '2026-08-15',
        }
    )
    assert response.status_code == 302
    assert Booking.objects.filter(listing=listing).count() == 2

@pytest.mark.django_db
def test_checkout_before_checkin_rejected(listing, user, client_logged_in):
    """A booking with check-out date before check-in date should be rejected."""

    response= client_logged_in.post(
        f'/listings/{listing.id}/book/',
        {
            'check_in': '2026-08-10',
            'check_out': '2026-08-05',
        }
    )
    assert response.status_code == 200
    assert Booking.objects.filter(listing=listing).count() == 0


@pytest.mark.django_db
def test_homepage_loads(client):
    response= client.get('/')
    assert response.status_code == 200

@pytest.mark.django_db
def test_listing_details_loads(client, listing):
    response= client.get(f'/listings/{listing.id}/')
    assert response.status_code == 200

@pytest.mark.django_db
def test_booking_requires_login(client, listing):
    """Unauthenticated users should be redirected to login"""
    response=client.get(f'/listings/{listing.id}/book/')
    assert response.status_code == 302
    assert '/accounts/login/' in response.url

@pytest.mark.django_db
def test_signup_page_loads(client):
    response= client.get('/accounts/signup/')
    assert response.status_code == 200

@pytest.mark.django_db
def test_login_page_loads(client):
    response= client.get('/accounts/login/')
    assert response.status_code == 200    