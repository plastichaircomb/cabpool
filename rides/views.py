from django.contrib.auth.decorators import login_required,permission_required
from django.shortcuts import redirect, render

from .forms import ProfileForm
from .models import Student
from .decorators import profile_required


def join_year_from_email(email):
    return int(email[1:5])


@login_required
def complete_profile(request):
    student,created=Student.objects.get_or_create(
        user=request.user,
        defaults={"join_year": join_year_from_email(request.user.email)},
    )
    if request.method=="POST":
        form=ProfileForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect("home")
    else:
        form=ProfileForm(instance=student)
    return render(request, "rides/complete_profile.html", {"form": form})


@login_required
@profile_required
def home(request):
    return render(request, "rides/home.html", {"student":request.student})


@login_required
@permission_required("rides.coordinate", raise_exception=True)
def coordinator_home(request):
    return render(request, "rides/coordinator_home.html")