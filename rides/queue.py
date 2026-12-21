from .models import RideRequest

def waiting_queue(destination_id, date, slot):
    return(
        RideRequest.objects
        .filter(status=RideRequest.Status.WAITING,
                destination_id=destination_id,date=date,slot=slot)
        .select_related("student__user")
        .order_by("student__join_year","created_at","id")
    )