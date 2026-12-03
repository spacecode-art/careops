from django.contrib import admin
from django.utils import timezone

from .models import Appointment, Department, Facility, Service


class DepartmentInline(admin.TabularInline):
    model = Department
    extra = 0


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "phone", "email", "updated_at")
    search_fields = ("name", "location")
    inlines = [DepartmentInline]


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "facility")
    list_filter = ("facility",)
    search_fields = ("name", "facility__name")
    list_select_related = ("facility",)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "is_active")
    list_filter = ("is_active", "department__facility")
    search_fields = ("name", "department__name", "department__facility__name")
    list_select_related = ("department__facility",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("full_name", "facility", "service", "preferred_date", "status", "created_at")
    list_filter = ("status", "facility")
    search_fields = ("full_name", "email")
    date_hierarchy = "preferred_date"
    list_select_related = ("facility", "service")
    readonly_fields = ("created_at", "updated_at")
    actions = ["mark_confirmed", "mark_completed", "mark_cancelled"]

    def _set_status(self, request, queryset, status):
        # update() skips save(), so auto_now does not fire; set updated_at by hand.
        count = queryset.update(status=status, updated_at=timezone.now())
        self.message_user(request, f"{count} appointment(s) marked {status}.")

    @admin.action(description="Mark selected as confirmed")
    def mark_confirmed(self, request, queryset):
        self._set_status(request, queryset, Appointment.Status.CONFIRMED)

    @admin.action(description="Mark selected as completed")
    def mark_completed(self, request, queryset):
        self._set_status(request, queryset, Appointment.Status.COMPLETED)

    @admin.action(description="Mark selected as cancelled")
    def mark_cancelled(self, request, queryset):
        self._set_status(request, queryset, Appointment.Status.CANCELLED)