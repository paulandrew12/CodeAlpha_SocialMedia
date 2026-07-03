"""Post tests: create, like toggle, comments, personalised feed, delete rules."""
import pytest

from accounts.models import Follow, User
from posts.models import Comment, Like, Post


@pytest.fixture
def alice(db):
    return User.objects.create_user(username="alice", email="alice@test.com", password="pass12345")


@pytest.fixture
def bob(db):
    return User.objects.create_user(username="bob", email="bob@test.com", password="pass12345")


@pytest.fixture
def carol(db):
    return User.objects.create_user(username="carol", email="carol@test.com", password="pass12345")


@pytest.mark.django_db
def test_create_post(client, alice):
    client.force_login(alice)
    resp = client.post("/post/new/", {"body": "Hello world!"})
    assert resp.status_code == 302
    assert Post.objects.filter(author=alice, body="Hello world!").exists()


@pytest.mark.django_db
def test_like_toggle(client, alice, bob):
    post = Post.objects.create(author=bob, body="likeable")
    client.force_login(alice)
    r1 = client.post(f"/post/{post.pk}/like/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
    assert r1.json() == {"ok": True, "liked": True, "like_count": 1}
    r2 = client.post(f"/post/{post.pk}/like/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
    assert r2.json() == {"ok": True, "liked": False, "like_count": 0}


@pytest.mark.django_db
def test_add_comment(client, alice, bob):
    post = Post.objects.create(author=bob, body="commentable")
    client.force_login(alice)
    resp = client.post(f"/post/{post.pk}/comment/", {"body": "Nice one!"})
    assert resp.status_code == 302
    assert Comment.objects.filter(post=post, author=alice, body="Nice one!").exists()


@pytest.mark.django_db
def test_feed_is_personalised(client, alice, bob, carol):
    """Feed shows followed users' posts (and own), not strangers' posts."""
    Follow.objects.create(follower=alice, following=bob)
    Post.objects.create(author=bob, body="from-bob-followed")
    Post.objects.create(author=carol, body="from-carol-stranger")
    Post.objects.create(author=alice, body="from-alice-self")
    client.force_login(alice)
    html = client.get("/").content.decode()
    assert "from-bob-followed" in html
    assert "from-alice-self" in html
    assert "from-carol-stranger" not in html


@pytest.mark.django_db
def test_feed_ordering_newest_first(client, alice, bob):
    Follow.objects.create(follower=alice, following=bob)
    Post.objects.create(author=bob, body="older-post")
    Post.objects.create(author=bob, body="newer-post")
    client.force_login(alice)
    html = client.get("/").content.decode()
    assert html.index("newer-post") < html.index("older-post")


@pytest.mark.django_db
def test_cannot_delete_others_post(client, alice, bob):
    post = Post.objects.create(author=bob, body="not yours")
    client.force_login(alice)
    resp = client.post(f"/post/{post.pk}/delete/")
    assert resp.status_code == 404
    assert Post.objects.filter(pk=post.pk).exists()


@pytest.mark.django_db
def test_owner_can_delete_post(client, bob):
    post = Post.objects.create(author=bob, body="mine")
    client.force_login(bob)
    resp = client.post(f"/post/{post.pk}/delete/")
    assert resp.status_code == 302
    assert not Post.objects.filter(pk=post.pk).exists()


@pytest.mark.django_db
def test_explore_shows_everything(client, alice, bob):
    Post.objects.create(author=bob, body="explore-me")
    resp = client.get("/explore/")
    assert b"explore-me" in resp.content
