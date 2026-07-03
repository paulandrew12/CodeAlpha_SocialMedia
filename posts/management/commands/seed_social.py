"""Seed demo users, posts, follows, likes and comments.

    python manage.py seed_social          # idempotent
"""
import random

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Follow
from posts.models import Comment, Like, Post

User = get_user_model()

USERS = [
    ("amina_dev", "Amina", "Otieno", "Frontend dev · coffee & CSS", "Nairobi"),
    ("brian_k", "Brian", "Kiprop", "Runner 🏃 | Tech news junkie", "Eldoret"),
    ("cynthia_m", "Cynthia", "Mwangi", "Photographer. Golden hour only.", "Mombasa"),
    ("dan_writes", "Daniel", "Njoroge", "Writing about African startups", "Nairobi"),
    ("esther_ai", "Esther", "Wanjiru", "ML engineer · she/her", "Kisumu"),
]

POSTS = [
    ("amina_dev", "Just shipped a dark-mode toggle in pure CSS — no JS needed. The :has() selector is criminally underrated."),
    ("amina_dev", "Hot take: naming things is 80% of frontend work."),
    ("brian_k", "Morning run done ✅ 10k before 7am. Nairobi weather was perfect today."),
    ("brian_k", "Reading about the new fibre rollout in Eldoret. Rural connectivity is finally getting attention."),
    ("cynthia_m", "Shot the sunrise at Nyali beach this morning. Sometimes the best filter is no filter."),
    ("dan_writes", "New blog post: 'Why Kenyan SaaS startups should bill in KES'. Link in bio."),
    ("dan_writes", "Interviewed three founders this week. The common thread? They all started with a spreadsheet."),
    ("esther_ai", "Trained a small model to classify matatu route signs. 94% accuracy 🎉"),
    ("esther_ai", "Reminder: your model is only as good as your data pipeline."),
    ("cynthia_m", "Golden hour hits different when the tide is out."),
]

COMMENTS = [
    "This is brilliant 🔥", "Love this!", "Where can I read more?",
    "Underrated take.", "Great shot!", "Following for more of this.",
    "So true 😂", "Need this tutorial ASAP.",
]


class Command(BaseCommand):
    help = "Seed demo users, posts, follows, likes and comments."

    @transaction.atomic
    def handle(self, *args, **options):
        users = {}
        for username, first, last, bio, location in USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first, "last_name": last,
                    "email": f"{username}@example.com",
                    "bio": bio, "location": location,
                },
            )
            if created:
                user.set_password("DemoPass123")
                user.save()
            users[username] = user

        created_posts = 0
        for username, body in POSTS:
            post, was_created = Post.objects.get_or_create(author=users[username], body=body)
            created_posts += was_created

        # Follows: everyone follows 2-3 others (deterministic-ish but seeded random).
        rng = random.Random(42)
        all_users = list(users.values())
        for u in all_users:
            others = [o for o in all_users if o != u]
            for target in rng.sample(others, k=3):
                Follow.objects.get_or_create(follower=u, following=target)

        # Likes + comments
        for post in Post.objects.all():
            for u in rng.sample(all_users, k=rng.randint(1, 4)):
                Like.objects.get_or_create(post=post, user=u)
            if post.comments.count() == 0:
                for u in rng.sample(all_users, k=rng.randint(0, 2)):
                    Comment.objects.create(post=post, author=u, body=rng.choice(COMMENTS))

        self.stdout.write(self.style.SUCCESS(
            f"Seeded: {User.objects.count()} users, {Post.objects.count()} posts "
            f"({created_posts} new), {Follow.objects.count()} follows, "
            f"{Like.objects.count()} likes, {Comment.objects.count()} comments."
        ))
