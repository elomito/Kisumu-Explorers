import json

from django import forms
from unfold.widgets import UnfoldAdminTextInputWidget, UnfoldBooleanSwitchWidget

from .models import RouteShape, Trail, VisitedLocation
from .route_geometry import HEIGHT, WIDTH

PICK_ON_PICTURE = "Click the picture below to choose the spot."


def spot_field():
    return forms.CharField(
        label="Spot on the picture", required=False, help_text=PICK_ON_PICTURE,
        widget=UnfoldAdminTextInputWidget(attrs={"readonly": True}),
    )


def point(x, y):
    """Check a pair of picture coordinates sent by the browser."""
    x, y = float(x), float(y)
    if not (0 <= x <= WIDTH and 0 <= y <= HEIGHT):
        raise ValueError("outside the picture")
    return [round(x, 1), round(y, 1)]


class RoutePickerForm(forms.ModelForm):
    """Reads the clicked spot, and any change to the line (sent by route_preview.js)."""

    def clean_spot(self):
        value = self.cleaned_data["spot"]
        if not value:
            return None
        try:
            return point(*value.split(","))
        except (TypeError, ValueError):
            raise forms.ValidationError(PICK_ON_PICTURE)

    def route_change(self):
        try:
            change = json.loads(self.data.get("route_change") or "{}")
            extend = [point(*pair) for pair in change.get("extend", [])[:40]]
            return extend, bool(change.get("shorten"))
        except (AttributeError, TypeError, ValueError):
            return [], False

    def save_route_change(self):
        extend, shorten = self.route_change()
        if not (extend or shorten):
            return
        shape = RouteShape.load()
        if shorten:
            shape.extensions = shape.extensions[:-1]
        if extend:
            shape.extensions = [*shape.extensions, extend]
        shape.save()


class VisitForm(RoutePickerForm):
    spot = spot_field()

    class Meta:
        model = VisitedLocation
        fields = ["is_published", "trail", "name", "spot", "date_visited", "description", "photo"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["spot"] = f"{self.instance.x},{self.instance.y}"

    def clean(self):
        data = super().clean()
        if data.get("spot"):
            self.instance.x, self.instance.y = data["spot"]
        elif "spot" not in self.errors:
            self.add_error("spot", PICK_ON_PICTURE)
        return data


class TrailForm(RoutePickerForm):
    """Adds the "Show on route" switch, which edits the trail's stop in Places we've been."""

    on_route = forms.BooleanField(label="Show on route", required=False, widget=UnfoldBooleanSwitchWidget)
    spot = spot_field()

    class Meta:
        model = Trail
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        stop = self.current_stop()
        if stop:
            self.initial.update(on_route=stop.is_published, spot=f"{stop.x},{stop.y}")

    def current_stop(self):
        if not self.instance.pk:
            return None
        return VisitedLocation.objects.filter(trail=self.instance).first()

    def clean(self):
        data = super().clean()
        if data.get("on_route") and not data.get("spot") and "spot" not in self.errors:
            self.add_error("spot", PICK_ON_PICTURE)
        return data

    def save_stop(self):
        """Call after the trail is saved."""
        data, stop = self.cleaned_data, self.current_stop()
        if data["on_route"]:
            stop = stop or VisitedLocation(trail=self.instance)
            (stop.x, stop.y), stop.is_published = data["spot"], True
            stop.save()
            self.save_route_change()
        elif stop:
            stop.is_published = False  # keeps its date, note and photo for later
            stop.save()
