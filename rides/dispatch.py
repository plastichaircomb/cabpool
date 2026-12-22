from decimal import Decimal

from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import Cab, RideRequest
from .queue import waiting_queue


class DispatchError(Exception):
    pass


def pick_passengers(cab):
    return list(waiting_queue(cab.destination_id, cab.date, cab.slot)[: cab.seats])


def dispatch_cab(cab_id):
    with transaction.atomic():
        
        cab=Cab.objects.select_for_update().select_related("destination").get(pk=cab_id)
        if cab.status!=Cab.Status.OPEN:
            raise DispatchError("This cab has already been dispatched.")

        queue=waiting_queue(cab.destination_id, cab.date, cab.slot).select_for_update(of=("self",))
        passengers=list(queue)[: cab.seats]
        if not passengers:
            raise DispatchError("Nobody is waiting for this trip.")


        RideRequest.objects.filter(pk__in=[p.pk for p in passengers]).update(
            status=RideRequest.Status.ASSIGNED, cab=cab
        )
        cab.status=Cab.Status.DISPATCHED
        cab.dispatched_at=timezone.now()
        cab.save(update_fields=["status","dispatched_at"])


        share=(cab.total_fare/len(passengers)).quantize(Decimal("0.01"))
        transaction.on_commit(lambda: send_dispatch_emails(cab, passengers, share))
    return passengers


def send_dispatch_emails(cab, passengers, share):
    for ride in passengers:
        mates=[p.student for p in passengers if p.pk != ride.pk]
        mate_lines=[f"- {m.user.get_full_name() or m.user.email}: {m.phone}" for m in mates] or ["- None"]
        send_mail(
            subject=f"CabPool: Cab to {cab.destination} on {cab.date}",
            message=(
                f"Your cab is confirmed.\n\n"
                f"Slot: {cab.get_slot_display()}\n"
                f"Driver: {cab.driver_name} ({cab.driver_phone})\n"
                f"Your share: Rs {share}\n\n"
            ),
            from_email=None,
            recipient_list=[ride.student.user.email],
            fail_silently=True,
        )