from django import forms
from .models import Student,Hostel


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