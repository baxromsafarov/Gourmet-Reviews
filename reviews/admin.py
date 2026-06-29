"""Admin site configuration (spec #6 — administrator functionality)."""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Category, Restaurant, RestaurantImage, Review, ReviewImage


class RestaurantImageInline(admin.TabularInline):
    model = RestaurantImage
    extra = 1


class ReviewImageInline(admin.TabularInline):
    model = ReviewImage
    extra = 1


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ("user", "rating", "title", "comment", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "slug", "restaurant_count")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

    @admin.display(description=_("restaurants"))
    def restaurant_count(self, obj):
        return obj.restaurants.count()


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price_range",
        "average_rating",
        "review_count",
        "created_by",
        "created_at",
    )
    list_filter = ("category", "price_range", "created_at")
    search_fields = ("name", "address", "description")
    autocomplete_fields = ("category",)
    inlines = [RestaurantImageInline, ReviewInline]
    readonly_fields = ("created_at", "updated_at")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("restaurant", "user", "rating", "title", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("restaurant__name", "user__username", "comment")
    autocomplete_fields = ("restaurant", "user")
    inlines = [ReviewImageInline]


# Friendlier admin site headers.
admin.site.site_header = _("Gourmet Reviews — Administration")
admin.site.site_title = _("Gourmet Reviews Admin")
admin.site.index_title = _("Site management")
