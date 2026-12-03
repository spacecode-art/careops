from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("facilities/", views.FacilityListView.as_view(), name="facility_list"),
    path("facilities/<int:pk>/", views.FacilityDetailView.as_view(), name="facility_detail"),
    path("services/", views.ServiceListView.as_view(), name="service_list"),
    path("appointments/new/", views.AppointmentRequestView.as_view(), name="appointment_request"),
    path("appointments/thanks/", views.AppointmentThanksView.as_view(), name="appointment_thanks"),
    path("about/", TemplateView.as_view(template_name="core/about.html"), name="about"),
    path("contact/", TemplateView.as_view(template_name="core/contact.html"), name="contact"),
]