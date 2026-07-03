from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Follow, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "followers_count", "following_count", "is_staff")
    fieldsets = UserAdmin.fieldsets + (
        ("Social profile", {"fields": ("bio", "avatar", "location", "website")}),
    )


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ("follower", "following", "created_at")
    search_fields = ("follower__username", "following__username")
