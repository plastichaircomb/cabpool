from django import forms
from .models import Student,Hostel,Destination,RideRequest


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