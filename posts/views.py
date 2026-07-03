"""Post views: feed, explore, create, detail, like toggle, comments, delete."""
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Exists, OuterRef, Value
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm
from .models import Like, Post

User = get_user_model()


def _is_ajax(request) -> bool:
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _posts_qs(user=None):
    """Base post queryset, annotated with counts and whether `user` liked each post."""
    if user is not None and user.is_authenticated:
        liked = Exists(Like.objects.filter(post=OuterRef("pk"), user=user))
    else:
        liked = Value(False)
    return (
        Post.objects.select_related("author")
        .prefetch_related("comments__author")
        .annotate(
            n_likes=Count("likes", distinct=True),
            n_comments=Count("comments", distinct=True),
            user_liked=liked,
        )
        # Aggregated querysets drop Meta.ordering (Django strips it with
        # GROUP BY), so order explicitly for stable pagination.
        .order_by("-created_at")
    )


def feed(request):
    """Personalised feed: posts from people you follow + your own.

    Anonymous visitors (and users following nobody yet) see the explore feed.
    """
    form = PostForm()
    if request.user.is_authenticated:
        following_ids = list(request.user.following.values_list("following_id", flat=True))
        qs = _posts_qs(request.user).filter(author_id__in=following_ids + [request.user.id])
        personalised = bool(following_ids) or qs.exists()
        if not personalised:
            qs = _posts_qs(request.user)
    else:
        qs = _posts_qs()
        personalised = False

    page_obj = Paginator(qs, 10).get_page(request.GET.get("page"))
    suggestions = []
    if request.user.is_authenticated:
        exclude = list(request.user.following.values_list("following_id", flat=True)) + [request.user.id]
        suggestions = (
            User.objects.filter(is_active=True).exclude(id__in=exclude)
            .annotate(n_followers=Count("followers")).order_by("-n_followers")[:5]
        )
    context = {
        "page_obj": page_obj, "posts": page_obj.object_list,
        "form": form, "personalised": personalised, "suggestions": suggestions,
    }
    return render(request, "posts/feed.html", context)


def explore(request):
    """All posts, most recent first."""
    page_obj = Paginator(_posts_qs(request.user), 12).get_page(request.GET.get("page"))
    return render(request, "posts/explore.html", {"page_obj": page_obj, "posts": page_obj.object_list})


@require_POST
@login_required
def create_post(request):
    form = PostForm(request.POST, request.FILES)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Posted!")
        return redirect("posts:feed")
    messages.error(request, "Your post couldn't be published. Write something first.")
    return redirect("posts:feed")


def post_detail(request, pk):
    post = get_object_or_404(_posts_qs(request.user), pk=pk)
    comments = post.comments.select_related("author")
    return render(request, "posts/detail.html", {
        "post": post, "comments": comments, "comment_form": CommentForm(),
        "liked": post.liked_by(request.user),
    })


@require_POST
@login_required
def like_toggle(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
    if _is_ajax(request):
        return JsonResponse({"ok": True, "liked": created, "like_count": post.like_count})
    return redirect(request.META.get("HTTP_REFERER") or post.get_absolute_url())


@require_POST
@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        if _is_ajax(request):
            return JsonResponse({
                "ok": True,
                "author": request.user.username,
                "body": comment.body,
                "comment_count": post.comment_count,
            })
        messages.success(request, "Comment added.")
    return redirect(post.get_absolute_url())


@require_POST
@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.info(request, "Post deleted.")
    return redirect("posts:feed")
