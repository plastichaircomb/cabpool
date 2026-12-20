from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("profile/complete/", views.complete_profile, name="complete_profile"),
]