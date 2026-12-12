"""The home page route: its line and its stops. Both the API and the admin picker use this."""
from django.db.models import Q

from .models import RouteShape, VisitedLocation
from .route_geometry import project


def route_data():
    """The line, plus the published stops from its start to its end."""
    shape = RouteShape.load()
    path = shape.path()
    visits = VisitedLocation.objects.published().filter(
        Q(trail=None) | Q(trail__is_published=True)
    ).select_related("trail", "photo")
    stops = []
    for visit in visits:
        # Snapped to the line, so a stop stays on it even after the line is shortened
        x, y, along = project(visit.x, visit.y, path)
        stops.append((along, {
            "id": visit.pk,
            "name": visit.display_name,
            "x": round(x, 1),
            "y": round(y, 1),
            "date_visited": visit.date_visited,
            "description": visit.description or (visit.trail.description if visit.trail else ""),
            # The stop's own photo wins over the adventure's picture
            "image": visit.photo.image if visit.photo else (visit.trail.image if visit.trail else None),
        }))
    return {
        "path": path,
        "extensions": [len(points) for points in shape.extensions],
        "stops": [stop for _, stop in sorted(stops, key=lambda row: row[0])],
    }
