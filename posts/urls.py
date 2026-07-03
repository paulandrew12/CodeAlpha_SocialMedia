"""URL routes for posts (namespace: ``posts``)."""
from django.urls import path

from . import views

app_name = "posts"

urlpatterns = [
    path("", views.feed, name="feed"),
    path("explore/", views.explore, name="explore"),
    path("post/new/", views.create_post, name="create"),
    path("post/<int:pk>/", views.post_detail, name="detail"),
    path("post/<int:pk>/like/", views.like_toggle, name="like"),
    path("post/<int:pk>/comment/", views.add_comment, name="comment"),
    path("post/<int:pk>/delete/", views.delete_post, name="delete"),
]
