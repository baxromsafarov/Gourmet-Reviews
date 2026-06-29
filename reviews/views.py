"""Views for the restaurant review site."""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _

from .forms import (
    RestaurantForm,
    RestaurantImageFormSet,
    ReviewForm,
    SignUpForm,
)
from .models import (
    Category,
    Restaurant,
    RestaurantImage,
    Review,
    ReviewImage,
)

MAX_REVIEW_PHOTOS = 5


def restaurant_list(request):
    """Home page: searchable, filterable list of restaurants (#1, #8)."""
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "").strip()
    sort = request.GET.get("sort", "recent")

    restaurants = Restaurant.objects.select_related("category").annotate(
        avg_rating=Avg("reviews__rating"),
        num_reviews=Count("reviews", distinct=True),
    )

    if query:
        # Search across name, address and description (#8).
        restaurants = restaurants.filter(
            Q(name__icontains=query)
            | Q(address__icontains=query)
            | Q(description__icontains=query)
        )

    if category_slug:
        restaurants = restaurants.filter(category__slug=category_slug)

    if sort == "rating":
        restaurants = restaurants.order_by("-avg_rating", "-num_reviews")
    elif sort == "reviews":
        restaurants = restaurants.order_by("-num_reviews")
    else:
        restaurants = restaurants.order_by("-created_at")

    context = {
        "restaurants": restaurants,
        "categories": Category.objects.annotate(
            num=Count("restaurants")
        ).order_by("name"),
        "query": query,
        "active_category": category_slug,
        "sort": sort,
    }
    return render(request, "reviews/restaurant_list.html", context)


def _detail_context(
    request,
    restaurant,
    new_form=None,
    open_new=False,
    new_photo_error=None,
    edit_form=None,
    edit_pk=None,
    edit_photo_error=None,
):
    """Build the shared context for the restaurant detail page.

    Reused by ``review_save``/``review_edit`` so an invalid inline review can be
    re-rendered in place (the right form expanded, with its errors shown).

    Each review owned by the current user gets an ``edit_form`` attached so it
    can be edited in place; a separate ``new_form`` powers the "write a review"
    box (a user may post any number of reviews).
    """
    reviews = list(
        restaurant.reviews.select_related("user").prefetch_related("images")
    )
    uid = request.user.id if request.user.is_authenticated else None

    for review in reviews:
        if uid is not None and review.user_id == uid:
            if edit_pk == review.pk and edit_form is not None:
                review.edit_form = edit_form
                review.edit_photo_error = edit_photo_error
                review.open_edit = True
            else:
                # Unique field ids per form: several edit forms (and the
                # "write a review" box) coexist on one page.
                review.edit_form = ReviewForm(
                    instance=review, auto_id=f"id_r{review.pk}_%s"
                )
                review.edit_photo_error = None
                review.open_edit = False
        else:
            review.edit_form = None

    if new_form is None and request.user.is_authenticated:
        new_form = ReviewForm(auto_id="id_new_%s")

    return {
        "restaurant": restaurant,
        "reviews": reviews,
        "new_form": new_form,
        "new_photo_error": new_photo_error,
        "open_new": open_new,
        "max_review_photos": MAX_REVIEW_PHOTOS,
    }


def _photo_count_error(kept, new_files):
    """Return an error string if the photo total exceeds the limit, else None."""
    if kept + len(new_files) > MAX_REVIEW_PHOTOS:
        return _("You can attach up to %(n)d photos.") % {"n": MAX_REVIEW_PHOTOS}
    return None


def restaurant_detail(request, pk):
    """Show one restaurant: info, map, gallery and all reviews (#2, #3, #5)."""
    restaurant = get_object_or_404(
        Restaurant.objects.select_related("category"), pk=pk
    )
    return render(
        request,
        "reviews/restaurant_detail.html",
        _detail_context(request, restaurant),
    )


def _save_new_gallery_images(request, restaurant):
    """Store any photos uploaded through the multi-file gallery input (#5)."""
    for uploaded in request.FILES.getlist("new_images"):
        RestaurantImage.objects.create(restaurant=restaurant, image=uploaded)


@login_required
def restaurant_create(request):
    """Register a new restaurant with its gallery photos (#1, #5)."""
    if request.method == "POST":
        form = RestaurantForm(request.POST, request.FILES)
        formset = RestaurantImageFormSet(request.POST, request.FILES)
        if form.is_valid() and formset.is_valid():
            restaurant = form.save(commit=False)
            restaurant.created_by = request.user
            restaurant.save()
            formset.instance = restaurant
            formset.save()
            _save_new_gallery_images(request, restaurant)
            messages.success(request, _("Restaurant registered successfully."))
            return redirect(restaurant)
    else:
        form = RestaurantForm()
        formset = RestaurantImageFormSet()
    return render(
        request,
        "reviews/restaurant_form.html",
        {"form": form, "formset": formset, "is_create": True},
    )


@login_required
def restaurant_edit(request, pk):
    """Edit a restaurant and manage its gallery photos (#1, #5).

    Only the creator or staff may edit.
    """
    restaurant = get_object_or_404(Restaurant, pk=pk)
    if restaurant.created_by != request.user and not request.user.is_staff:
        messages.error(request, _("You can only edit restaurants you added."))
        return redirect(restaurant)

    if request.method == "POST":
        form = RestaurantForm(request.POST, request.FILES, instance=restaurant)
        formset = RestaurantImageFormSet(
            request.POST, request.FILES, instance=restaurant
        )
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            _save_new_gallery_images(request, restaurant)
            messages.success(request, _("Restaurant updated."))
            return redirect(restaurant)
    else:
        form = RestaurantForm(instance=restaurant)
        formset = RestaurantImageFormSet(instance=restaurant)
    return render(
        request,
        "reviews/restaurant_form.html",
        {
            "form": form,
            "formset": formset,
            "is_create": False,
            "restaurant": restaurant,
        },
    )


@login_required
def restaurant_delete(request, pk):
    """Delete a restaurant (#1). Creator or staff only."""
    restaurant = get_object_or_404(Restaurant, pk=pk)
    if restaurant.created_by != request.user and not request.user.is_staff:
        messages.error(request, _("You can only delete restaurants you added."))
        return redirect(restaurant)

    if request.method == "POST":
        restaurant.delete()
        messages.success(request, _("Restaurant deleted."))
        return redirect("restaurant_list")
    return render(
        request,
        "reviews/restaurant_confirm_delete.html",
        {"restaurant": restaurant},
    )


@login_required
def review_save(request, pk):
    """Post a NEW review for a restaurant (a user may post several) (#2, #5).

    Submitted inline from the detail page: success redirects back, errors
    re-render the page with the "write a review" box open and errors shown.
    """
    restaurant = get_object_or_404(Restaurant, pk=pk)
    if request.method != "POST":
        return redirect(restaurant)

    form = ReviewForm(request.POST, auto_id="id_new_%s")
    new_files = request.FILES.getlist("review_images")
    photo_error = _photo_count_error(0, new_files)

    if form.is_valid() and not photo_error:
        review = form.save(commit=False)
        review.restaurant = restaurant
        review.user = request.user
        review.save()
        for uploaded in new_files:
            ReviewImage.objects.create(review=review, image=uploaded)
        messages.success(request, _("Your review has been posted."))
        return redirect(restaurant)

    context = _detail_context(
        request, restaurant, new_form=form, open_new=True, new_photo_error=photo_error
    )
    return render(request, "reviews/restaurant_detail.html", context)


@login_required
def review_edit(request, pk):
    """Edit one of the user's own reviews in place (#2, #5)."""
    review = get_object_or_404(Review.objects.select_related("restaurant"), pk=pk)
    restaurant = review.restaurant
    if review.user != request.user and not request.user.is_staff:
        messages.error(request, _("You can only edit your own review."))
        return redirect(restaurant)
    if request.method != "POST":
        return redirect(restaurant)

    form = ReviewForm(request.POST, instance=review, auto_id=f"id_r{review.pk}_%s")
    remove_ids = [i for i in request.POST.getlist("remove_image") if i.isdigit()]
    new_files = request.FILES.getlist("review_images")
    kept = review.images.exclude(pk__in=remove_ids).count()
    photo_error = _photo_count_error(kept, new_files)

    if form.is_valid() and not photo_error:
        form.save()
        if remove_ids:
            review.images.filter(pk__in=remove_ids).delete()
        for uploaded in new_files:
            ReviewImage.objects.create(review=review, image=uploaded)
        messages.success(request, _("Your review has been updated."))
        return redirect(restaurant)

    context = _detail_context(
        request,
        restaurant,
        edit_form=form,
        edit_pk=review.pk,
        edit_photo_error=photo_error,
    )
    return render(request, "reviews/restaurant_detail.html", context)


@login_required
def review_delete(request, pk):
    """Delete a review (#2). Author or staff only."""
    review = get_object_or_404(Review, pk=pk)
    if review.user != request.user and not request.user.is_staff:
        messages.error(request, _("You can only delete your own review."))
        return redirect(review.restaurant)

    if request.method == "POST":
        restaurant = review.restaurant
        review.delete()
        messages.success(request, _("Review deleted."))
        return redirect(restaurant)
    return render(
        request, "reviews/review_confirm_delete.html", {"review": review}
    )


def signup(request):
    """User registration (#7)."""
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _("Welcome! Your account has been created."))
            return redirect("restaurant_list")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})
