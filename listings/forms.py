from django import forms
from .models import Booking

class BookingForm(forms.ModelForm):
    class Meta:
        model= Booking
        fields= ['check_in', 'check_out']
        widgets= {
            'check_in': forms.DateInput(attrs= {'type': 'date', 'class': 'form-control'}),
            'check_out': forms.DateInput(attrs={ 'type': 'date', 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.listing = kwargs.pop('listing', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data= super().clean()
        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')

        if check_in and check_out:
            if check_in >= check_out:
                raise forms.ValidationError("Check-out date must be after check-in date.")
            
            overlapping = Booking.objects.filter(
                listing = self.listing,
                check_in__lt=check_out,
                check_out__gt=check_in,
            )

            if overlapping.exists():
                raise forms.ValidationError("These dates are already booked for listing. Please choose different dates.")
        return cleaned_data