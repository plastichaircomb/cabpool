from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("profile/complete/", views.complete_profile, name="complete_profile"),
    path("coordinator/", views.coordinator_home, name="coordinator_home"),
    path("requests/new/", views.new_request, name="new_request"),
    path("requests/", views.my_requests, name="my_requests"),
    path("requests/<int:pk>/edit/", views.edit_request, name="edit_request"),
    path("requests/<int:pk>/cancel/", views.cancel_request, name="cancel_request"),
    path("trips/", views.trip_board, name="trip_board"),
    path("my-cab/", views.my_cab, name="my_cab"),
    path("coordinator/cabs/<int:cab_id>/dispatch/", views.dispatch_view, name="dispatch_cab"),
    path("coordinator/manage/", views.manage, name="manage"),
    path("coordinator/cabs/new/", views.cab_form, name="cab_new"),
    path("coordinator/cabs/<int:pk>/edit/", views.cab_form, name="cab_edit"),
    path("coordinator/cabs/<int:pk>/delete/", views.cab_delete, name="cab_delete"),
    path("coordinator/destinations/new/", views.destination_form, name="destination_new"),
    path("coordinator/destinations/<int:pk>/edit/", views.destination_form, name="destination_edit"),
    path("coordinator/destinations/<int:pk>/delete/", views.destination_delete, name="destination_delete"),
    path("coordinator/dashboard/", views.dashboard, name="dashboard"),
    path("privacy/", TemplateView.as_view(template_name="rides/privacy.html"), name="privacy"),
]