"""Populate the database with demo data for the presentation.

Usage:  python manage.py seed
Creates categories, demo users (admin + reviewers) and sample restaurants
with real Tashkent coordinates and a spread of reviews.
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from reviews.models import Category, Restaurant, Review

CATEGORIES = [
    ("Japanese", "japanese", "🍣"),
    ("Uzbek", "uzbek", "🍲"),
    ("Cafe & Sweets", "cafe", "☕"),
    ("Fast food", "fastfood", "🍔"),
    ("Halal", "halal", "🥙"),
    ("Korean", "korean", "🍜"),
]

# (name, category-slug, address, lat, lng, price, description)
RESTAURANTS = [
    ("Sakura Sushi Tashkent", "japanese", "Amir Temur Ave 15, Tashkent",
     41.31119, 69.27969, "3",
     "Authentic Japanese sushi and ramen in the heart of the city."),
    ("Plov Center (Besh Qozon)", "uzbek", "Iftihor St 1, Tashkent",
     41.33889, 69.33417, "2",
     "The most famous plov in Tashkent — freshly cooked in giant kazans."),
    ("Caffeine Coffee House", "cafe", "Mustaqillik Ave 5, Tashkent",
     41.31151, 69.27958, "2",
     "Cozy specialty coffee, cheesecakes and a quiet place to study."),
    ("Evos Burger", "fastfood", "Chilonzor St 22, Tashkent",
     41.28556, 69.20389, "1",
     "Popular local fast food — lavash, burgers and shakes."),
    ("Afsona Restaurant", "uzbek", "Shota Rustaveli St 30, Tashkent",
     41.29806, 69.25972, "3",
     "Elegant Uzbek national cuisine with live music in the evenings."),
    ("Seoul Kitchen", "korean", "Yunusobod District, Tashkent",
     41.36750, 69.28944, "3",
     "Korean BBQ, bibimbap and kimchi made by a Korean chef."),
]

USERS = ["aziza", "bekzod", "dilnoza", "javlon", "kenji"]

REVIEWS = [
    # (restaurant-index, user-index, rating, title, comment)
    (0, 0, 5, "Best sushi in town", "Fresh fish, friendly staff and a calm atmosphere. Highly recommend the salmon set!"),
    (0, 4, 4, "Tasty but pricey", "The ramen reminded me of home. A little expensive but worth it."),
    (1, 1, 5, "A must-visit", "If you come to Tashkent, you have to try the plov here. Absolutely delicious."),
    (1, 2, 4, "Great taste, busy place", "Very crowded at lunch but the plov is amazing. Go early!"),
    (2, 2, 5, "Perfect study spot", "Great coffee and the cheesecake is to die for. Quiet and comfortable."),
    (2, 3, 4, "Nice cafe", "Good latte and friendly baristas. WiFi could be faster."),
    (3, 3, 3, "Quick and cheap", "Standard fast food. Good when you're in a hurry."),
    (4, 0, 5, "Special occasion spot", "Beautiful interior and the lamb was perfectly cooked. The live music was lovely."),
    (4, 1, 4, "Good for guests", "Took my Japanese colleagues here and they loved the national dishes."),
    (5, 4, 5, "Authentic Korean", "The BBQ is excellent and the banchan are generous. Felt like Seoul!"),
]


class Command(BaseCommand):
    help = "Seed the database with demo restaurants, users and reviews."

    def handle(self, *args, **options):
        # Admin / superuser for the demo.
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@example.com", "admin12345")
            self.stdout.write(self.style.SUCCESS("Created superuser  admin / admin12345"))

        # Categories
        cats = {}
        for name, slug, icon in CATEGORIES:
            cat, _ = Category.objects.get_or_create(
                slug=slug, defaults={"name": name, "icon": icon}
            )
            cats[slug] = cat

        # Reviewer users (password: test12345)
        users = []
        for username in USERS:
            user, created = User.objects.get_or_create(
                username=username, defaults={"email": f"{username}@example.com"}
            )
            if created:
                user.set_password("test12345")
                user.save()
            users.append(user)

        admin = User.objects.get(username="admin")

        # Restaurants
        restaurants = []
        for name, slug, address, lat, lng, price, desc in RESTAURANTS:
            r, _ = Restaurant.objects.get_or_create(
                name=name,
                defaults={
                    "category": cats.get(slug),
                    "address": address,
                    "latitude": lat,
                    "longitude": lng,
                    "price_range": price,
                    "description": desc,
                    "created_by": admin,
                },
            )
            restaurants.append(r)

        # Reviews
        created_reviews = 0
        for r_idx, u_idx, rating, title, comment in REVIEWS:
            _, created = Review.objects.get_or_create(
                restaurant=restaurants[r_idx],
                user=users[u_idx],
                defaults={"rating": rating, "title": title, "comment": comment},
            )
            created_reviews += int(created)

        self.stdout.write(self.style.SUCCESS(
            f"Seed complete: {len(cats)} categories, {len(users)} users, "
            f"{len(restaurants)} restaurants, {created_reviews} new reviews."
        ))
        self.stdout.write("Login as  admin / admin12345  (or aziza / test12345)")
