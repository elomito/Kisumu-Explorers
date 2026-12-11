from django import forms
from unfold.widgets import UnfoldAdminTextInputWidget, UnfoldBooleanSwitchWidget

from .models import Trail, VisitedLocation

PICK_ON_PICTURE = "Click the picture below to choose the spot."


class TrailForm(forms.ModelForm):
    """Adds the "Show on route" switch, which edits the trail's stop in Places we've been."""

    on_route = forms.BooleanField(label="Show on route", required=False, widget=UnfoldBooleanSwitchWidget)
    route_position = forms.FloatField(
        label="Position on route (%)", required=False, min_value=0, max_value=100,
        widget=UnfoldAdminTextInputWidget, help_text=PICK_ON_PICTURE,
    )

    class Meta:
        model = Trail
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        stop = self.current_stop()
        if stop:
            self.initial.update(on_route=stop.is_published, route_position=stop.position)

    def current_stop(self):
        if not self.instance.pk:
            return None
        return VisitedLocation.objects.filter(trail=self.instance).first()

    def clean(self):
        data = super().clean()
        if data.get("on_route") and data.get("route_position") is None:
            self.add_error("route_position", PICK_ON_PICTURE)
        return data

    def save_stop(self):
        """Call after the trail is saved."""
        data, stop = self.cleaned_data, self.current_stop()
        if data["on_route"]:
            stop = stop or VisitedLocation(trail=self.instance)
            stop.position, stop.is_published = data["route_position"], True
            stop.save()
        elif stop:
            stop.is_published = False  # keeps its date, note and photo for later
            stop.save()
