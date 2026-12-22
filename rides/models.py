from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.exceptions import ValidationError

class Destination(models.Model):
    name=models.CharField(max_length=100,unique=True)
    is_served=models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Slot(models.TextChoices):
    MORNING="MORNING","Morning"
    AFTERNOON="AFTERNOON","Afternoon"
    EVENING="EVENING","Evening"
    NIGHT="NIGHT","Night"



class Cab(models.Model):
    class Status(models.TextChoices):
        OPEN="OPEN","Open"
        DISPATCHED="DISPATCHED","Dispatched"

    destination=models.ForeignKey(Destination, on_delete=models.PROTECT)
    date=models.DateField()
    slot=models.CharField(max_length=10, choices=Slot.choices)
    seats=models.PositiveSmallIntegerField()
    total_fare=models.DecimalField(max_digits=8, decimal_places=2)
    driver_name=models.CharField(max_length=100)
    driver_phone=models.CharField(max_length=15)
    status=models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    dispatched_at=models.DateTimeField(null=True, blank=True)


    class Meta:
        permissions = [
            ("coordinate", "Can use the coordinator panel"),
        ]

    def __str__(self):
        return f"{self.destination} {self.date} {self.slot}"

    def clean(self):
        today=timezone.localdate()
        if self.date and self.date<today:
            raise ValidationError({"date": "Cab can't be in the past"})

class Hostel(models.TextChoices):
    ASHOK = "ASHOK", "Ashok Bhawan"
    BHAGIRATH = "BHAGIRATH", "Bhagirath Bhawan"
    BUDH = "BUDH", "Budh Bhawan"
    CVR = "CVR", "CVR Bhawan"
    GANDHI = "GANDHI", "Gandhi Bhawan"
    KRISHNA = "KRISHNA", "Krishna Bhawan"
    MALVIYA = "MALVIYA", "Malviya Bhawan"
    MEERA = "MEERA", "Meera Bhawan"
    RAM = "RAM", "Ram Bhawan"
    RANA_PRATAP = "RANA_PRATAP", "Rana Pratap Bhawan"
    SHANKAR = "SHANKAR", "Shankar Bhawan"
    SR = "SR", "SR Bhawan"
    VISHWAKARMA = "VISHWAKARMA", "Vishwakarma Bhawan"
    VYAS = "VYAS", "Vyas Bhawan"


class Student(models.Model):
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    join_year=models.PositiveSmallIntegerField()
    phone=models.CharField(max_length=15,blank=True)
    hostel=models.CharField(max_length=50, choices=Hostel.choices, blank=True)
    
    @property
    def year(self):
        today=timezone.localdate()
        if today.month>=8:
            return today.year-self.join_year+1
        else:
            return today.year-self.join_year

    def __str__(self):
        return self.user.email


class RideRequest(models.Model):
    class Status(models.TextChoices):
        WAITING="WAITING","Waiting"
        ASSIGNED="ASSIGNED","Assigned"
        CANCELLED="CANCELLED","Cancelled"

    class Meta:
        constraints=[
            models.UniqueConstraint(
                fields=["student","destination","date","slot"],
                condition=models.Q(status="WAITING"),
                name="one_waiting_request_per_trip"
            )
        ]

    student=models.ForeignKey(Student,on_delete=models.CASCADE,related_name="requests")
    destination=models.ForeignKey(Destination,on_delete=models.PROTECT)
    date=models.DateField()
    slot=models.CharField(max_length=10,choices=Slot.choices)
    status=models.CharField(max_length=10,choices=Status.choices, default=Status.WAITING)
    cab=models.ForeignKey(Cab, on_delete=models.PROTECT,null=True,blank=True,related_name="passengers")
    queued_at=models.DateTimeField(default=timezone.now)

    def clean(self):
        today=timezone.localdate()
        if self.date and self.date<today:
            raise ValidationError({"date": "Ride can't be in the past"})
        if self.cab_id and (
            self.cab.destination_id!=self.destination_id
            or self.cab.date!=self.date
            or self.cab.slot!=self.slot
        ):
            raise ValidationError({"cab": "This cab is for a different trip."})
