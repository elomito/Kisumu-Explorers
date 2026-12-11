"""The stops on the home page route. Both the API and the admin picker use this."""
from django.db.models import Q

from .models import VisitedLocation


def route_stops():
    """Published stops, from the start of the route to the end."""
    visits = VisitedLocation.objects.published().filter(
        Q(trail=None) | Q(trail__is_published=True)
    ).select_related("trail", "photo")
    return [
        {
            "id": visit.pk,
            "name": visit.display_name,
            "position": visit.position,
            "date_visited": visit.date_visited,
            "description": visit.description or (visit.trail.description if visit.trail else ""),
            # The stop's own photo wins over the adventure's picture
            "image": visit.photo.image if visit.photo else (visit.trail.image if visit.trail else None),
        }
        for visit in visits
    ]
