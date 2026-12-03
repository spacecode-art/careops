from django.db.models import Prefetch, Q
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from .forms import AppointmentForm
from .models import Appointment, Department, Facility, Service


def with_catalog(queryset):
    """Prefetch departments and their active services in 3 queries total."""
    active = Service.objects.filter(is_active=True).order_by("name")
    return queryset.prefetch_related(
        Prefetch(
            "departments",
            queryset=Department.objects.order_by("name").prefetch_related(
                Prefetch("services", queryset=active)
            ),
        )
    )


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["featured_facilities"] = with_catalog(Facility.objects.all())[:3]
        ctx["popular_services"] = (
            Service.objects.filter(is_active=True).values_list("name", flat=True).distinct()[:6]
        )
        return ctx


class FacilityListView(ListView):
    template_name = "core/facility_list.html"
    context_object_name = "facilities"
    paginate_by = 9

    def get_queryset(self):
        qs = with_catalog(Facility.objects.all())
        q = self.request.GET.get("q", "").strip()
        service = self.request.GET.get("service", "").strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(location__icontains=q))
        if service:
            # One filter() call, so both conditions apply to the same joined service row.
            qs = qs.filter(
                departments__services__name__iexact=service,
                departments__services__is_active=True,
            ).distinct()
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "").strip()
        ctx["service"] = self.request.GET.get("service", "").strip()
        ctx["service_names"] = (
            Service.objects.filter(is_active=True).values_list("name", flat=True).distinct()
        )
        return ctx


class FacilityDetailView(DetailView):
    template_name = "core/facility_detail.html"
    context_object_name = "facility"

    def get_queryset(self):
        return with_catalog(Facility.objects.all())


class ServiceListView(TemplateView):
    template_name = "core/service_list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        grouped = {}
        services = (
            Service.objects.filter(is_active=True)
            .select_related("department__facility")
            .order_by("name", "department__facility__name")
        )
        for s in services:
            entry = grouped.setdefault(s.name, {"description": s.description, "services": []})
            entry["services"].append(s)
        ctx["grouped"] = grouped
        return ctx


class AppointmentRequestView(CreateView):
    form_class = AppointmentForm
    template_name = "core/appointment_form.html"
    success_url = reverse_lazy("appointment_thanks")

    def get_initial(self):
        return {k: self.request.GET[k] for k in ("facility", "service") if k in self.request.GET}

    def form_valid(self, form):
        response = super().form_valid(form)
        # Confirmation is tied to the session, not an ID in the URL, so nobody can
        # walk through other visitors' confirmations by changing a number.
        self.request.session["last_appointment"] = self.object.pk
        return response


class AppointmentThanksView(View):
    def get(self, request):
        pk = request.session.get("last_appointment")
        appointment = (
            Appointment.objects.select_related("facility", "service").filter(pk=pk).first()
            if pk
            else None
        )
        if appointment is None:
            return redirect("appointment_request")
        return render(request, "core/appointment_thanks.html", {"appointment": appointment})