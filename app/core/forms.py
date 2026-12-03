from django import forms
from django.utils import timezone

from .models import Appointment, Service


class ServiceSelect(forms.Select):
    """Adds data-facility to each option so JS can narrow the list."""

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        instance = getattr(value, "instance", None)
        if instance is not None:
            option["attrs"]["data-facility"] = str(instance.department.facility_id)
        return option


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["full_name", "email", "facility", "service", "preferred_date", "message"]
        widgets = {
            "preferred_date": forms.DateInput(attrs={"type": "date"}),
            "message": forms.Textarea(attrs={"rows": 3}),
            "service": ServiceSelect,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        service = self.fields["service"]
        service.queryset = Service.objects.filter(is_active=True).select_related(
            "department__facility"
        )
        service.label_from_instance = lambda s: f"{s.name} · {s.department.facility.name}"
        self.fields["preferred_date"].widget.attrs["min"] = timezone.localdate().isoformat()
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs["class"] = css