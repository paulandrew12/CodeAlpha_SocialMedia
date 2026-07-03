"""URL routes for accounts (namespace: ``accounts``)."""
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("u/<str:username>/", views.profile, name="profile"),
    path("u/<str:username>/followers/", views.followers_list, name="followers"),
    path("u/<str:username>/following/", views.following_list, name="following"),
    path("u/<str:username>/follow/", views.follow_toggle, name="follow_toggle"),
]
