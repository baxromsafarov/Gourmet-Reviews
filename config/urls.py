"""URL configuration for the restaurant review project."""
from django.conf import settings
from django.urls import include, path, re_path
from django.contrib import admin
from django.views.static import serve

urlpatterns = [
    path("admin/", admin.site.urls),
    # Language switcher endpoint (POST to /i18n/setlang/) — spec #4.
    path("i18n/", include("django.conf.urls.i18n")),
    # Built-in login/logout/password views.
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("reviews.urls")),
]

# Serve user-uploaded media (photos). Static files are handled by WhiteNoise.
# This works with DEBUG off too, which keeps the Docker demo simple (low traffic).
urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
