from django.contrib.auth.decorators import login_required,permission_required
from django.shortcuts import redirect, render
from django.db import IntegrityError,transaction
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Count,Q,Prefetch   
from django.http import Http404

from .forms import ProfileForm,RideRequestForm
from .models import Student,Cab,Slot
from .decorators import profile_required
from .dispatch import pick_passengers,dispatch_cab,DispatchError
from .queue import waiting_queue,RideRequest


from decimal import Decimal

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
    today=timezone.localdate()
    open_cabs=(
        Cab.objects.filter(status=Cab.Status.OPEN, date__gte=today)
        .select_related("destination")
        .order_by("date", "destination__name")
    )
    previews=[{"cab": cab, "passengers": pick_passengers(cab)} for cab in open_cabs]
    return render(request, "rides/coordinator_home.html", {"previews": previews})
    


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



@login_required
@profile_required
def edit_request(request, pk):
    ride=get_object_or_404(
        RideRequest, pk=pk, student=request.student, status=RideRequest.Status.WAITING
    )
    if request.method=="POST":
        form=RideRequestForm(request.POST, instance=ride)
        if form.is_valid():
            ride=form.save(commit=False)
            if "destination" in form.changed_data or "date" in form.changed_data or "slot" in form.changed_data:
                ride.queued_at = timezone.now()

            try:
                with transaction.atomic():
                    ride.save()
            except IntegrityError:
                form.add_error(None, "Existing waiting request pending")
            else:
                messages.success(request, "Request updated.")
                return redirect("my_requests")
    else:
        form = RideRequestForm(instance=ride)
    return render(request, "rides/edit_request.html", {"form": form})


@login_required
@profile_required
@require_POST
def cancel_request(request, pk):
    updated=RideRequest.objects.filter(
        pk=pk, student=request.student, status=RideRequest.Status.WAITING
    ).update(status=RideRequest.Status.CANCELLED)
    if updated:
        messages.success(request, "Request cancelled.")
    else:
        messages.error(request, "Request can't be cancelled.")
    return redirect("my_requests")



SLOT_ORDER={value: i for i, value in enumerate(Slot.values)}
@login_required
@profile_required
def trip_board(request):
    today=timezone.localdate()
    trips={}

    waiting_counts=(
        RideRequest.objects
        .filter(status=RideRequest.Status.WAITING, date__gte=today)
        .values("destination__name", "date", "slot")
        .annotate(waiting=Count("id"))
    )
    for row in waiting_counts:
        key=(row["destination__name"], row["date"], row["slot"])
        trips[key]={"waiting": row["waiting"], "cabs": []}

    cabs=(
        Cab.objects.filter(date__gte=today)
        .select_related("destination")
        .annotate(filled=Count("passengers",
                               filter=Q(passengers__status=RideRequest.Status.ASSIGNED)))
    )
    for cab in cabs:
        key=(cab.destination.name, cab.date, cab.slot)
        trips.setdefault(key,{"waiting": 0, "cabs": []})["cabs"].append(cab)

    board=[]
    for (dest,date,slot),info in sorted(
        trips.items(), key=lambda item: (item[0][1], SLOT_ORDER[item[0][2]], item[0][0])
    ):
        board.append({"destination": dest, "date": date,
                      "slot": Slot(slot).label, **info})

    return render(request, "rides/trip_board.html", {"board": board})


@login_required
@profile_required
def my_cab(request):
    assigned_passengers=Prefetch(
        "cab__passengers",
        queryset=RideRequest.objects
            .filter(status=RideRequest.Status.ASSIGNED)
            .select_related("student__user"),
    )
    rides=(
        request.student.requests
        .filter(status=RideRequest.Status.ASSIGNED)
        .select_related("cab__destination")
        .prefetch_related(assigned_passengers)
        .order_by("date")
    )
    trips=[]
    for ride in rides:
        everyone = list(ride.cab.passengers.all())
        trips.append({
            "cab": ride.cab,
            "cabmates": [p.student for p in everyone if p.pk!=ride.pk],
            "fare_share": (ride.cab.total_fare / len(everyone)).quantize(Decimal("0.01")),
        })
    return render(request, "rides/my_cab.html", {"trips": trips})


@login_required
@permission_required("rides.coordinate",raise_exception=True)
@require_POST
def dispatch_view(request, cab_id):
    try:
        passengers=dispatch_cab(cab_id)
    except Cab.DoesNotExist:
        raise Http404
    except DispatchError as e:
        messages.error(request,str(e))
    else:
        messages.success(request, f"Cab dispatched")
    return redirect("coordinator_home")