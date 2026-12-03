from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Facility(TimeStampedModel):
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=255)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "facilities"

    def __str__(self):
        return self.name


class Department(TimeStampedModel):
    facility = models.ForeignKey(
        Facility, on_delete=models.CASCADE, related_name="departments"
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["facility__name", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["facility", "name"], name="uniq_department_name_per_facility"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.facility})"


class Service(TimeStampedModel):
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name="services"
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["department", "name"], name="uniq_service_name_per_department"
            )
        ]

    def __str__(self):
        return self.name


class Appointment(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    facility = models.ForeignKey(
        Facility, on_delete=models.PROTECT, related_name="appointments"
    )
    service = models.ForeignKey(
        Service, on_delete=models.PROTECT, related_name="appointments"
    )
    preferred_date = models.DateField()
    message = models.CharField(max_length=1000, blank=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "preferred_date"], name="appt_status_date_idx")]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=["pending", "confirmed", "completed", "cancelled"]),
                name="appt_status_valid",
            )
        ]

    def __str__(self):
        return f"{self.full_name} - {self.service} on {self.preferred_date}"

    def clean(self):
        super().clean()
        errors = {}
        if self.facility_id and self.service_id:
            if self.service.department.facility_id != self.facility_id:
                errors["service"] = "This service is not offered at the selected facility."
            elif self._state.adding and not self.service.is_active:
                errors["service"] = "This service is not currently available."
        if self._state.adding and self.preferred_date:
            if self.preferred_date < timezone.localdate():
                errors["preferred_date"] = "The preferred date cannot be in the past."
        if errors:
            raise ValidationError(errors)