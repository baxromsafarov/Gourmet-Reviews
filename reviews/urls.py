"""URL patterns for the reviews app."""
from django.urls import path

from . import views

urlpatterns = [
    path("", views.restaurant_list, name="restaurant_list"),
    path("signup/", views.signup, name="signup"),
    # Restaurant CRUD (#1)
    path("restaurants/new/", views.restaurant_create, name="restaurant_create"),
    path("restaurants/<int:pk>/", views.restaurant_detail, name="restaurant_detail"),
    path("restaurants/<int:pk>/edit/", views.restaurant_edit, name="restaurant_edit"),
    path(
        "restaurants/<int:pk>/delete/",
        views.restaurant_delete,
        name="restaurant_delete",
    ),
    # Reviews (#2, #3) — users may post multiple reviews per restaurant
    path("restaurants/<int:pk>/review/", views.review_save, name="review_save"),
    path("reviews/<int:pk>/edit/", views.review_edit, name="review_edit"),
    path("reviews/<int:pk>/delete/", views.review_delete, name="review_delete"),
]
