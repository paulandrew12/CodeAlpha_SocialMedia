"""Account views: registration, login/logout, profiles, follow/unfollow."""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm, ProfileForm, RegistrationForm
from .models import Follow, User


def _is_ajax(request) -> bool:
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def register(request):
    if request.user.is_authenticated:
        return redirect("posts:feed")
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to ConnectHub, @{user.username}!")
            return redirect("posts:feed")
    else:
        form = RegistrationForm()
    return render(request, "account/register.html", {"form": form})


class LoginView(auth_views.LoginView):
    template_name = "account/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


def profile(request, username):
    """Public profile: user info, their posts, follower/following counts."""
    from posts.views import _posts_qs

    profile_user = get_object_or_404(User, username=username, is_active=True)
    posts = _posts_qs(request.user).filter(author=profile_user)
    page_obj = Paginator(posts, 10).get_page(request.GET.get("page"))
    context = {
        "profile_user": profile_user,
        "page_obj": page_obj,
        "posts": page_obj.object_list,
        "is_following": (
            request.user.is_authenticated
            and request.user != profile_user
            and request.user.is_following(profile_user)
        ),
    }
    return render(request, "account/profile.html", context)


def followers_list(request, username):
    profile_user = get_object_or_404(User, username=username)
    follows = profile_user.followers.select_related("follower")
    users = [f.follower for f in follows]
    return render(request, "account/follow_list.html",
                  {"profile_user": profile_user, "users": users, "title": "Followers"})


def following_list(request, username):
    profile_user = get_object_or_404(User, username=username)
    follows = profile_user.following.select_related("following")
    users = [f.following for f in follows]
    return render(request, "account/follow_list.html",
                  {"profile_user": profile_user, "users": users, "title": "Following"})


@require_POST
@login_required
def follow_toggle(request, username):
    """Follow/unfollow a user (AJAX-aware)."""
    target = get_object_or_404(User, username=username, is_active=True)
    if target == request.user:
        if _is_ajax(request):
            return JsonResponse({"ok": False, "error": "You cannot follow yourself."}, status=400)
        messages.error(request, "You cannot follow yourself.")
        return redirect(target.get_absolute_url())

    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        follow.delete()
    if _is_ajax(request):
        return JsonResponse({
            "ok": True,
            "following": created,
            "followers_count": target.followers_count,
        })
    messages.success(request, f"{'Now following' if created else 'Unfollowed'} @{target.username}.")
    return redirect(target.get_absolute_url())


@login_required
def edit_profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect(request.user.get_absolute_url())
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "account/edit_profile.html", {"form": form})
