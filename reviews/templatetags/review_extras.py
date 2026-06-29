"""Custom template tags for rendering star ratings."""
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.simple_tag
def stars(value):
    """Render a 0–5 rating as Bootstrap-icon stars (supports half stars)."""
    try:
        value = float(value or 0)
    except (TypeError, ValueError):
        value = 0.0

    full = int(value)
    half = 1 if (value - full) >= 0.5 else 0
    empty = 5 - full - half

    html = (
        '<i class="bi bi-star-fill"></i>' * full
        + '<i class="bi bi-star-half"></i>' * half
        + '<i class="bi bi-star"></i>' * empty
    )
    return mark_safe(f'<span class="stars">{html}</span>')
