import json

from django.conf import settings
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.db.models import Q
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import (
    Booking, Category, Departure, GalleryPhoto, Inquiry, Trail, TrailHighlight, VisitedLocation,
)
from .emails import send_confirmation_email
from .forms import TrailForm, VisitForm
from .route import route_data


def pending_bookings(request):
    """Badge shown next to 'Bookings' in the sidebar."""
    return Booking.objects.filter(status=Booking.PENDING).count() or ""


def unhandled_inquiries(request):
    """Badge shown next to 'Inquiries' in the sidebar."""
    count = Inquiry.objects.filter(handled=False).count()
    return count or ""


class ContentAdmin(ModelAdmin):
    """List page with a visible Edit link at the end of every row."""

    def get_list_display(self, request):
        return [*super().get_list_display(request), "edit"]

    @admin.display(description="")
    def edit(self, obj):
        meta = obj._meta
        url = reverse(f"admin:{meta.app_label}_{meta.model_name}_change", args=[obj.pk])
        label = "View" if isinstance(obj, (Booking, Inquiry)) else "Edit"
        return format_html('<a href="{}" class="text-primary-600 font-semibold">{}</a>', url, label)


def add_route_picker(form, current_id):
    """Hands route_preview.js the line and stops, through attributes on the "spot" input."""
    data = route_data()
    data["stops"] = [{key: stop[key] for key in ("id", "name", "x", "y")} for stop in data["stops"]]
    form.base_fields["spot"].widget.attrs.update({
        "data-route": json.dumps(data),
        "data-route-current": current_id or "",
        "data-route-image": settings.UNFOLD["SITE_URL"].rstrip("/") + "/images/trails-background.png",
    })


class CardPreviewMixin:
    """Shows the website card next to the form, updating while the team types."""

    class Media:
        js = ["explorers/card_preview.js", "explorers/route_preview.js"]
        css = {"all": ["explorers/card_preview.css"]}

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        # The script finds the image input by these attributes
        attrs = form.base_fields["image"].widget.attrs
        attrs["data-preview-card"] = "trail"
        attrs["data-current-url"] = obj.image.url if obj and obj.image else ""
        stop = getattr(obj, "route_stop", None)
        add_route_picker(form, stop and stop.pk)
        return form


class PhotoPreviewMixin:
    """Adds a read-only thumbnail of the uploaded image."""

    readonly_fields = ["photo"]

    @admin.display(description="Photo")
    def photo(self, obj):
        if not obj.image:
            return "-"
        return format_html(
            '<img src="{}" style="height:60px;border-radius:6px;object-fit:cover;">', obj.image.url
        )


@admin.register(Category)
class CategoryAdmin(ContentAdmin):
    search_fields = ["name"]


class DepartureInline(TabularInline):
    model = Departure
    extra = 0
    fields = ["date", "start_time", "seats", "booked", "is_open"]
    readonly_fields = ["booked"]

    @admin.display(description="Booked")
    def booked(self, obj):
        return obj.seats_booked()


class HighlightInline(TabularInline):
    model = TrailHighlight
    extra = 3
    verbose_name = "highlight"


@admin.register(Trail)
class TrailAdmin(CardPreviewMixin, PhotoPreviewMixin, ContentAdmin):
    list_display = ["title", "photo", "category", "price", "order", "show_on_home", "on_route", "is_published"]
    list_editable = ["order", "show_on_home", "is_published"]
    list_filter = ["show_on_home", "category", "is_published"]
    search_fields = ["title", "location"]
    inlines = [DepartureInline, HighlightInline]
    prepopulated_fields = {"slug": ["title"]}
    form = TrailForm

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("route_stop")

    @admin.display(description="On route", boolean=True)
    def on_route(self, obj):
        stop = getattr(obj, "route_stop", None)
        return bool(stop and stop.is_published)

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if "on_route" in form.cleaned_data:  # absent when editing from the list page
            form.save_stop()


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(PhotoPreviewMixin, ContentAdmin):
    list_display = ["photo", "caption", "category", "trail", "is_featured", "is_published", "order"]
    list_editable = ["is_featured", "is_published", "order"]
    list_filter = ["is_featured", "is_published", "category", "trail"]
    search_fields = ["caption"]
    actions = ["publish", "hide", "feature"]

    @admin.action(description="Show selected photos on the website")
    def publish(self, request, queryset):
        queryset.update(is_published=True)

    @admin.action(description="Hide selected photos from the website")
    def hide(self, request, queryset):
        queryset.update(is_published=False)

    @admin.action(description="Mark selected photos as featured")
    def feature(self, request, queryset):
        queryset.update(is_featured=True)


@admin.register(VisitedLocation)
class VisitedLocationAdmin(ContentAdmin):
    list_display = ["stop_name", "date_visited", "is_published"]
    list_editable = ["is_published"]
    list_select_related = ["trail"]
    form = VisitForm

    class Media:
        js = ["explorers/route_preview.js"]
        css = {"all": ["explorers/card_preview.css"]}

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if isinstance(form, VisitForm):  # not when editing from the list page
            form.save_route_change()

    @admin.display(description="Place")
    def stop_name(self, obj):
        return obj.display_name

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        add_route_picker(form, obj and obj.pk)
        # Hidden adventures would never appear on the route, so do not offer them
        choices = Q(is_published=True) | Q(pk=obj and obj.trail_id)
        form.base_fields["trail"].queryset = Trail.objects.filter(choices)
        return form


@admin.register(Inquiry)
class InquiryAdmin(ContentAdmin):
    list_display = ["created_at", "name", "email", "trail", "group_size", "handled"]
    list_editable = ["handled"]
    list_filter = ["handled", "trail", "created_at"]
    search_fields = ["name", "email", "message"]
    readonly_fields = ["name", "email", "trail", "group_size", "message", "created_at"]
    actions = ["mark_handled"]

    def has_add_permission(self, request):
        return False

    @admin.action(description="Mark selected inquiries as handled")
    def mark_handled(self, request, queryset):
        queryset.update(handled=True)


@admin.register(Booking)
class BookingAdmin(ContentAdmin):
    list_display = ["created_at", "name", "phone", "departure", "seats", "status"]
    list_filter = ["status", "departure__trail", "departure__date"]
    list_select_related = ["departure__trail"]
    search_fields = ["name", "email", "phone"]
    # Status changes only through the actions, so seats and emails stay correct
    readonly_fields = ["departure", "name", "email", "phone", "seats", "message", "status", "created_at"]
    actions = ["confirm", "cancel"]

    def has_add_permission(self, request):
        return False

    @admin.action(description="Confirm selected bookings and email the visitors")
    def confirm(self, request, queryset):
        # Only pending ones: a cancelled booking's seats may already be taken
        for booking in queryset.filter(status=Booking.PENDING):
            booking.status = Booking.CONFIRMED
            booking.save(update_fields=["status"])
            send_confirmation_email(booking)

    @admin.action(description="Cancel selected bookings and free the seats")
    def cancel(self, request, queryset):
        queryset.update(status=Booking.CANCELLED)


# Re-register the built-in user/group screens so they get the same look.
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass
