import csv
from datetime import date
from decimal import Decimal,InvalidOperation

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand

from rides.models import Cab,Destination



class Command(BaseCommand):
    help="Load cabs from CSV file"

    def add_arguments(self, parser):
        parser.add_argument("csv_path")

    def handle(self, *args, **options):
        created=duplicates=0

        with open(options["csv_path"],newline="",encoding="utf-8") as f:
            for line_no,row in enumerate(csv.DictReader(f),start=2):
                try:
                    cab=Cab(
                            destination=Destination.objects.get(name=row["destination"].strip()),
                            date=date.fromisoformat(row["date"].strip()),
                            slot=row["slot"].strip().upper(),
                            seats=int(row["seats"]),
                            total_fare=Decimal(row["total_fare"]),
                            driver_name=row["driver_name"].strip(),
                            driver_phone=row["driver_phone"].strip(),
                    )
                    cab.full_clean()

                except (Destination.DoesNotExist, ValueError, InvalidOperation, KeyError, ValidationError) as e:
                    self.stderr.write(f"Line {line_no}: skipped ({e})")
                    continue

                already_there=Cab.objects.filter(
                    destination=cab.destination, date=cab.date,
                    slot=cab.slot, driver_phone=cab.driver_phone,
                ).exists()

                if already_there:
                    duplicates+=1
                    continue

                cab.save()
                created+=1

            self.stdout.write(self.style.SUCCESS(f"Created {created}, duplicates {duplicates}"))



    