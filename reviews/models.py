"""Database models for the multilingual restaurant review site.

Covers spec requirement #1 (restaurant CRUD), #2/#3 (reviews from the owner
and from other users), #5 (basic info + reviews + image upload + map info).
"""
from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    """Cuisine / restaurant category, e.g. Japanese, Halal, Cafe."""

    name = models.CharField(_("category name"), max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(
        _("icon"),
        max_length=10,
        blank=True,
        help_text=_("An emoji shown next to the category, e.g. 🍣"),
    )

    class Meta:
        verbose_name = _("category")
        verbose_name_plural = _("categories")
        ordering = ["name"]

    def __str__(self):
        return f"{self.icon} {self.name}".strip()


class Restaurant(models.Model):
    """A restaurant entry. Basic info + map coordinates + a main photo."""

    class PriceRange(models.TextChoices):
        CHEAP = "1", _("¥ (budget)")
        MODERATE = "2", _("¥¥ (moderate)")
        EXPENSIVE = "3", _("¥¥¥ (expensive)")
        LUXURY = "4", _("¥¥¥¥ (luxury)")

    name = models.CharField(_("restaurant name"), max_length=200)
    category = models.ForeignKey(
        Category,
        verbose_name=_("category"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="restaurants",
    )
    description = models.TextField(_("description"), blank=True)
    address = models.CharField(_("address"), max_length=300)
    phone = models.CharField(_("phone"), max_length=40, blank=True)
    price_range = models.CharField(
        _("price range"),
        max_length=1,
        choices=PriceRange.choices,
        default=PriceRange.MODERATE,
    )

    # Map info (#5) — rendered with Leaflet + OpenStreetMap (no API key needed).
    # Defaults point at Tashkent, Uzbekistan.
    latitude = models.FloatField(_("latitude"), default=41.311081)
    longitude = models.FloatField(_("longitude"), default=69.240562)

    main_image = models.ImageField(
        _("main photo"), upload_to="restaurants/", blank=True, null=True
    )

    created_by = models.ForeignKey(
        User,
        verbose_name=_("registered by"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="restaurants",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("restaurant")
        verbose_name_plural = _("restaurants")
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("restaurant_detail", args=[self.pk])

    @property
    def average_rating(self):
        result = self.reviews.aggregate(avg=Avg("rating"))["avg"]
        return round(result, 1) if result is not None else None

    @property
    def review_count(self):
        return self.reviews.count()

    @property
    def all_photos(self):
        """All photo URLs for the header carousel: cover first, then gallery."""
        urls = []
        if self.main_image:
            urls.append(self.main_image.url)
        urls.extend(img.image.url for img in self.images.all())
        return urls


class RestaurantImage(models.Model):
    """Extra gallery photos for a restaurant (#5 image upload)."""

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name=_("restaurant"),
    )
    image = models.ImageField(_("photo"), upload_to="restaurants/gallery/")
    caption = models.CharField(_("caption"), max_length=200, blank=True)

    class Meta:
        verbose_name = _("restaurant photo")
        verbose_name_plural = _("restaurant photos")

    def __str__(self):
        return f"{self.restaurant.name} — {self.caption or self.pk}"


class Review(models.Model):
    """A user's review of a restaurant (#2, #3).

    A user may post multiple reviews for the same restaurant; everyone sees all
    reviews on the detail page, and authors edit/delete their own.
    """

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name=_("restaurant"),
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name=_("author"),
    )
    rating = models.PositiveSmallIntegerField(
        _("rating"),
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text=_("1 (poor) to 5 (excellent)"),
    )
    title = models.CharField(_("title"), max_length=200, blank=True)
    comment = models.TextField(_("comment"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("review")
        verbose_name_plural = _("reviews")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} → {self.restaurant} ({self.rating}★)"

    def get_absolute_url(self):
        return reverse("restaurant_detail", args=[self.restaurant_id])

    @property
    def star_range(self):
        """Helper for templates: list of filled/empty star booleans."""
        return [i <= self.rating for i in range(1, 6)]


class ReviewImage(models.Model):
    """A photo attached to a review (#5). A review may have several (up to 5)."""

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name=_("review"),
    )
    image = models.ImageField(_("photo"), upload_to="reviews/")

    class Meta:
        verbose_name = _("review photo")
        verbose_name_plural = _("review photos")
        ordering = ["pk"]

    def __str__(self):
        return f"{self.review} — photo {self.pk}"
