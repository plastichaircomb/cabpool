from django.contrib import admin
from .models import Destination, Cab, Student, RideRequest


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display=["name", "is_served"]
    list_filter=["is_served"]
    search_fields=["name"]


@admin.register(Cab)
class CabAdmin(admin.ModelAdmin):
    list_display=["destination", "date", "slot", "seats", "total_fare", "status"]
    list_filter=["status", "destination", "date", "slot"]


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display=["user", "join_year", "year", "phone", "hostel"]
    search_fields=["user__email", "phone"]


@admin.register(RideRequest)
class RideRequestAdmin(admin.ModelAdmin):
    list_display=["student", "destination", "date", "slot", "status", "cab", "queued_at"]
    list_filter=["status", "destination", "date", "slot"]
    search_fields=["student__user__email"]
    actions=["cancel_waiting"]

    @admin.action(description="Cancel selected Waiting requests")
    def cancel_waiting(self, request, queryset):
        waiting=queryset.filter(status=RideRequest.Status.WAITING)
        count=waiting.update(status=RideRequest.Status.CANCELLED)
        self.message_user(request, f"Cancelled {count} request(s).")

        def formfield_for_foreignkey(self, db_field, request, **kwargs):
            if db_field.name=="cab":
                object_id=request.resolver_match.kwargs.get("object_id")
                if object_id:
                    ride=RideRequest.objects.get(pk=object_id)
                    kwargs["queryset"]=Cab.objects.filter(
                        destination_id=ride.destination_id, date=ride.date, slot=ride.slot
                )
                else:
                    kwargs["queryset"] = Cab.objects.none()
            return super().formfield_for_foreignkey(db_field, request, **kwargs)


admin.site.has_permission=lambda request: request.user.is_active and request.user.is_superuser