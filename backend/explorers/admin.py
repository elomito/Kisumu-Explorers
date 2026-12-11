import json

from django.conf import settings
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.urls import reverse
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import (
    Category, GalleryPhoto, Inquiry, Trail, TrailHighlight, VisitedLocation,
)
from .route import route_stops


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
        label = "View" if isinstance(obj, Inquiry) else "Edit"
        return format_html('<a href="{}" class="text-primary-600 font-semibold">{}</a>', url, label)


def add_route_preview(form, field, current_id):
    """Hands route_preview.js the other stops, through attributes on one form input."""
    stops = [{key: stop[key] for key in ("id", "name", "order")} for stop in route_stops()]
    form.base_fields[field].widget.attrs.update({
        "data-route-stops": json.dumps(stops),
        "data-route-current": current_id,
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
        add_route_preview(form, "title", f"trail-{obj.pk}" if obj else "new")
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


class HighlightInline(TabularInline):
    model = TrailHighlight
    extra = 3
    verbose_name = "highlight"


@admin.register(Trail)
class TrailAdmin(CardPreviewMixin, PhotoPreviewMixin, ContentAdmin):
    list_display = ["title", "photo", "category", "price", "order", "show_on_home", "show_on_route", "route_order", "is_published"]
    list_editable = ["order", "show_on_home", "show_on_route", "route_order", "is_published"]
    list_filter = ["show_on_home", "show_on_route", "category", "is_published"]
    search_fields = ["title", "location"]
    inlines = [HighlightInline]
    prepopulated_fields = {"slug": ["title"]}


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
    list_display = ["name", "order", "date_visited", "is_published"]
    list_editable = ["order", "is_published"]
    ordering = ["order"]

    class Media:
        js = ["explorers/route_preview.js"]
        css = {"all": ["explorers/card_preview.css"]}

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        add_route_preview(form, "name", f"visit-{obj.pk}" if obj else "new")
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
