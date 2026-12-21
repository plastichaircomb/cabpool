from django.contrib.auth.decorators import login_required,permission_required
from django.shortcuts import redirect, render
from django.db import IntegrityError,transaction
from django.contrib import messages

from .forms import ProfileForm,RideRequestForm
from .models import Student
from .decorators import profile_required
from .queue import waiting_queue,RideRequest

def join_year_from_email(email):
    return int(email[1:5])


def rank(n):
    if n%100 in (11, 12, 13):
        return f"{n}th"
    if n%10==1:
        return f"{n}st"
    if n%10==2:
        return f"{n}nd"
    if n%10==3:
        return f"{n}rd"
    return f"{n}th"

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


@login_required
@profile_required
def new_request(request):
    if request.method=="POST":
        form=RideRequestForm(request.POST)
        if form.is_valid():
            ride=form.save(commit=False)
            ride.student=request.student
            try:
                with transaction.atomic():
                    ride.save()
            except IntegrityError:
                form.add_error(None,"Previous waiting request pending")
            else:   
                messages.success(request,"Ride request confirmed")
                return redirect("my_requests")
    else:
        form=RideRequestForm()
    return render(request, "rides/new_request.html", {"form":form})


@login_required
@profile_required
def my_requests(request):
    rides=list(
        request.student.requests.select_related("destination", "cab").order_by("-date")
    )
    for ride in rides:
        if ride.status==RideRequest.Status.WAITING:
            ids=list(waiting_queue(ride.destination_id,ride.date,ride.slot)
                       .values_list("id", flat=True))
            ride.position=rank(ids.index(ride.id)+1)
            ride.queue_size=len(ids)
    return render(request, "rides/my_requests.html", {"rides":rides})