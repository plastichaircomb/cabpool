from django import forms
from .models import Student,Hostel,Destination,RideRequest,Cab,Destination


class ProfileForm(forms.ModelForm):
    phone=forms.CharField(max_length=15)
    hostel=forms.ChoiceField(choices=Hostel.choices)

    class Meta:
        model = Student
        fields = ["phone", "hostel"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not (phone.isdigit() and len(phone) == 10):
            raise forms.ValidationError("Enter a valid mobile number")
        return phone


class RideRequestForm(forms.ModelForm):
    class Meta:
        model=RideRequest
        fields=["destination","date","slot"]
        widgets={"date": forms.DateInput(attrs={"type":"date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["destination"].queryset=Destination.objects.filter(is_served=True)


class CabForm(forms.ModelForm):
    class Meta:
        model=Cab
        fields=["destination", "date", "slot", "seats", "total_fare", "driver_name", "driver_phone"]
        widgets={"date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["destination"].queryset=Destination.objects.filter(is_served=True)

    def clean_seats(self):
        seats=self.cleaned_data["seats"]
        if seats<1:
            raise forms.ValidationError("Minimum one seat needed")
        return seats


class DestinationForm(forms.ModelForm):
    class Meta:
        model=Destination
        fields=["name", "is_served"]