"""Account tests: registration, follow/unfollow, self-follow guard, profiles."""
import pytest
from django.db import IntegrityError

from accounts.models import Follow, User


@pytest.fixture
def alice(db):
    return User.objects.create_user(username="alice", email="alice@test.com", password="pass12345")


@pytest.fixture
def bob(db):
    return User.objects.create_user(username="bob", email="bob@test.com", password="pass12345")


@pytest.mark.django_db
def test_register_logs_in_and_redirects(client):
    resp = client.post("/accounts/register/", {
        "username": "newbie", "email": "newbie@test.com",
        "password1": "Str0ngPass!23", "password2": "Str0ngPass!23",
    })
    assert resp.status_code == 302
    assert User.objects.filter(username="newbie").exists()
    # auto-logged in → feed shows the composer
    assert b'name="body"' in client.get("/").content


@pytest.mark.django_db
def test_follow_and_unfollow_toggle(client, alice, bob):
    client.force_login(alice)
    resp = client.post(f"/accounts/u/{bob.username}/follow/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
    assert resp.json()["following"] is True
    assert alice.is_following(bob)
    resp = client.post(f"/accounts/u/{bob.username}/follow/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
    assert resp.json()["following"] is False
    assert not alice.is_following(bob)


@pytest.mark.django_db
def test_cannot_follow_self(client, alice):
    client.force_login(alice)
    resp = client.post(f"/accounts/u/{alice.username}/follow/", HTTP_X_REQUESTED_WITH="XMLHttpRequest")
    assert resp.status_code == 400
    assert Follow.objects.count() == 0


@pytest.mark.django_db
def test_duplicate_follow_blocked_at_db_level(alice, bob):
    Follow.objects.create(follower=alice, following=bob)
    with pytest.raises(IntegrityError):
        Follow.objects.create(follower=alice, following=bob)


@pytest.mark.django_db
def test_profile_page_shows_counts(client, alice, bob):
    Follow.objects.create(follower=bob, following=alice)
    resp = client.get(f"/accounts/u/{alice.username}/")
    assert resp.status_code == 200
    assert b"followers" in resp.content


@pytest.mark.django_db
def test_follow_requires_login(client, bob):
    resp = client.post(f"/accounts/u/{bob.username}/follow/")
    assert resp.status_code == 302  # redirected to login
