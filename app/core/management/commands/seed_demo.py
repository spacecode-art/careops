from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import Department, Facility, Service

DATA = {
    "Riverside Community Clinic": {
        "location": "Westlands, Nairobi",
        "description": "A neighbourhood clinic for everyday care, tests and dental visits.",
        "phone": "+254 700 000 001",
        "email": "riverside@example.org",
        "departments": {
            "Outpatient": ["General consultation"],
            "Laboratory": ["Laboratory services"],
            "Dental": ["Dental care"],
        },
    },
    "Acacia Maternity Centre": {
        "location": "Nyali, Mombasa",
        "description": "Antenatal, delivery and postnatal support for families.",
        "phone": "+254 700 000 002",
        "email": "acacia@example.org",
        "departments": {
            "Maternal Health": ["Maternal care", "General consultation"],
            "Imaging": ["Radiology"],
        },
    },
    "Lakeview Diagnostic Centre": {
        "location": "Milimani, Kisumu",
        "description": "Imaging and laboratory diagnostics with quick turnaround.",
        "phone": "+254 700 000 003",
        "email": "lakeview@example.org",
        "departments": {
            "Radiology": ["Radiology"],
            "Laboratory": ["Laboratory services"],
        },
    },
    "Savanna Family Health": {
        "location": "Nakuru Town, Nakuru",
        "description": "Family medicine, dental and maternal services under one roof.",
        "phone": "+254 700 000 004",
        "email": "savanna@example.org",
        "departments": {
            "Family Medicine": ["General consultation"],
            "Dental": ["Dental care"],
            "Maternal Health": ["Maternal care"],
        },
    },
}

SERVICE_DESCRIPTIONS = {
    "General consultation": "See a clinician for everyday health concerns.",
    "Laboratory services": "Routine blood and sample tests.",
    "Dental care": "Check-ups, cleaning and basic dental treatment.",
    "Radiology": "X-ray and ultrasound imaging.",
    "Maternal care": "Antenatal and postnatal care.",
}


class Command(BaseCommand):
    help = "Load synthetic demo facilities, departments and services (safe to re-run)."

    @transaction.atomic
    def handle(self, *args, **options):
        created = 0
        for name, spec in DATA.items():
            facility, was_created = Facility.objects.get_or_create(
                name=name,
                defaults={k: spec[k] for k in ("location", "description", "phone", "email")},
            )
            created += was_created
            for dept_name, services in spec["departments"].items():
                dept, _ = Department.objects.get_or_create(facility=facility, name=dept_name)
                for service_name in services:
                    Service.objects.get_or_create(
                        department=dept,
                        name=service_name,
                        defaults={"description": SERVICE_DESCRIPTIONS[service_name]},
                    )
        self.stdout.write(self.style.SUCCESS(f"Seed complete. New facilities: {created}"))