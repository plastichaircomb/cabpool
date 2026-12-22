from django.urls import path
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
]