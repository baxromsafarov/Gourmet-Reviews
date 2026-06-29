"""Forms for user registration, restaurants and reviews."""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.forms import inlineformset_factory
from django.utils.translation import gettext_lazy as _

from .models import Restaurant, RestaurantImage, Review


class BootstrapMixin:
    """Adds Bootstrap's form-control / form-select classes to every widget."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            # Radio / multi-checkbox groups (e.g. the star rating) are styled
            # with our own CSS — adding form-control would break them.
            if isinstance(widget, (forms.RadioSelect, forms.CheckboxSelectMultiple)):
                continue
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                css = "form-select"
            elif isinstance(widget, forms.CheckboxInput):
                css = "form-check-input"
            else:
                css = "form-control"
            existing = widget.attrs.get("class", "")
            widget.attrs["class"] = f"{existing} {css}".strip()


class SignUpForm(BootstrapMixin, UserCreationForm):
    """User registration (spec #7) with an email field added."""

    email = forms.EmailField(label=_("Email"), required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "password1", "password2")


class RestaurantForm(BootstrapMixin, forms.ModelForm):
    """Create / edit a restaurant (spec #1)."""

    class Meta:
        model = Restaurant
        fields = [
            "name",
            "category",
            "description",
            "address",
            "phone",
            "price_range",
            "latitude",
            "longitude",
            "main_image",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            # Hidden: these are driven by the click-to-place Leaflet map.
            "latitude": forms.NumberInput(attrs={"step": "any"}),
            "longitude": forms.NumberInput(attrs={"step": "any"}),
        }


class RestaurantImageForm(BootstrapMixin, forms.ModelForm):
    """A single gallery photo row, used inside the restaurant form (#5)."""

    class Meta:
        model = RestaurantImage
        fields = ["image", "caption"]
        widgets = {
            "caption": forms.TextInput(
                attrs={"placeholder": _("Optional caption")}
            ),
        }


# Manage a restaurant's existing gallery photos (replace file / edit caption /
# delete) right from the create & edit form. Brand-new photos are uploaded
# separately through the multi-file "new_images" input handled in the view.
RestaurantImageFormSet = inlineformset_factory(
    Restaurant,
    RestaurantImage,
    form=RestaurantImageForm,
    extra=0,
    can_delete=True,
)


class ReviewForm(BootstrapMixin, forms.ModelForm):
    """Post / edit a review (spec #2, #3). Photos are handled separately as
    multiple ``ReviewImage`` uploads in the view."""

    class Meta:
        model = Review
        fields = ["rating", "title", "comment"]
        widgets = {
            # Rendered as an interactive star picker in the template.
            "rating": forms.RadioSelect(
                choices=[(i, i) for i in range(5, 0, -1)]
            ),
            "title": forms.TextInput(
                attrs={"placeholder": _("Sum it up in a few words (optional)")}
            ),
            "comment": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": _("Share your experience with this place…"),
                }
            ),
        }
