# ConnectHub — Mini Social Media Platform

**CodeAlpha Full Stack Development Internship — Task 2: Social Media Platform**

A mini social media app built with Django 5: user profiles, posts with images,
comments, likes and a follow system driving a personalised feed.

## Features

- **Accounts & profiles** — username registration with auto-login, editable
  profile (avatar, bio, location, website), public profile pages with post /
  follower / following counts.
- **Posts** — text posts (1,000 chars) with optional images, delete-own-post,
  detail pages.
- **Comments** — inline comment threads on every post.
- **Likes** — one-click AJAX like/unlike with live count updates (no reload);
  hearts reflect your like state everywhere via an `Exists()` annotation.
- **Follow system** — follow/unfollow from profiles or the "Who to follow"
  sidebar (AJAX); self-follow blocked at both view and database level
  (CheckConstraint); duplicate follows blocked by a unique constraint.
- **Personalised feed** — posts from people you follow plus your own, newest
  first; falls back to all posts until you follow someone. Separate Explore
  page shows everything.
- **UI** — responsive Bootstrap 5, avatars, empty states, pagination,
  Django messages as dismissible alerts.

## Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 5.2, Python 3.13 |
| Frontend | HTML5, CSS3, Bootstrap 5.3, vanilla JS (AJAX via fetch) |
| Database | SQLite (dev) — swap `DATABASES` for PostgreSQL in production |
| Media | Pillow-backed image uploads (avatars, post images) |
| Tests | pytest + pytest-django (14 tests) |

## Quickstart

```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_social       # 5 demo users + posts/follows/likes/comments
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

Open http://localhost:8000/ — log in as any demo user
(`amina_dev`, `brian_k`, `cynthia_m`, `dan_writes`, `esther_ai`; password
`DemoPass123`).

## Tests

```bash
python -m pytest
```

Covers registration, follow/unfollow + guards, like toggling, comments,
personalised-feed filtering (strangers' posts excluded), newest-first ordering,
and delete permissions.

## Data model

- **User** (extends `AbstractUser`): bio, avatar, location, website
- **Follow**: `follower → following`, unique pair, no self-follow (DB constraints)
- **Post**: author, body, optional image, timestamps
- **Comment**: post, author, body
- **Like**: post + user, unique pair

## Project structure

```
accounts/   # custom User, Follow, auth/profile/follow views
posts/      # Post/Comment/Like, feed/explore/detail views, seed command
templates/  # Bootstrap 5 server-rendered pages
static/     # css + AJAX js
config/     # settings, urls
```

---
Built for the CodeAlpha internship. Companion repo: `CodeAlpha_EcommerceStore` (Task 1).
