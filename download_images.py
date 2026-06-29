# -*- coding: utf-8 -*-
"""Download keyword-matched food photos and attach them to the seeded
restaurants (main photo + gallery). Images come from LoremFlickr
(https://loremflickr.com) — keyword-tagged Flickr photos, no API key.

Run:  python download_images.py
"""
import os
import time
import urllib.request

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.core.files.base import ContentFile  # noqa: E402
from reviews.models import Restaurant, RestaurantImage  # noqa: E402

# restaurant name -> (main keyword, [gallery keywords])
PLAN = {
    "Sakura Sushi Tashkent":      ("sushi",    ["sushi", "sashimi", "ramen"]),
    "Plov Center (Besh Qozon)":   ("pilaf",    ["pilaf", "rice", "lagman"]),
    "Caffeine Coffee House":      ("coffee",   ["coffee", "cappuccino", "cheesecake"]),
    "Evos Burger":                ("burger",   ["burger", "fries", "sandwich"]),
    "Afsona Restaurant":          ("kebab",    ["kebab", "shashlik", "soup"]),
    "Seoul Kitchen":              ("bibimbap", ["bibimbap", "noodles", "kimchi"]),
}


def fetch(keyword, lock, w=900, h=600):
    url = f"https://loremflickr.com/{w}/{h}/{keyword}?lock={lock}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            if len(data) > 3000:  # guard against tiny error responses
                return data
        except Exception as exc:  # noqa: BLE001
            print(f"  retry {keyword}#{lock}: {exc}")
            time.sleep(2)
    return None


for name, (main_kw, gallery_kw) in PLAN.items():
    try:
        rest = Restaurant.objects.get(name=name)
    except Restaurant.DoesNotExist:
        print(f"skip (missing): {name}")
        continue

    data = fetch(main_kw, lock=1)
    if data:
        rest.main_image.save(f"r{rest.pk}_main.jpg", ContentFile(data), save=True)
        print(f"[{name}] main '{main_kw}' OK ({len(data)//1024} KB)")

    rest.images.all().delete()  # idempotent on re-run
    for i, kw in enumerate(gallery_kw, start=1):
        gdata = fetch(kw, lock=10 + i, w=640, h=440)
        if gdata:
            img = RestaurantImage(restaurant=rest, caption=kw.title())
            img.image.save(f"r{rest.pk}_g{i}.jpg", ContentFile(gdata), save=True)
            print(f"    gallery '{kw}' OK ({len(gdata)//1024} KB)")

print("done.")
