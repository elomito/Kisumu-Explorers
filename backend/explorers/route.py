"""The stops on the home page route: ticked trails plus the other places visited."""
from .models import Trail, VisitedLocation


def route_stops():
    """Published stops in route order. Both the API and the admin preview use this."""
    stops = [
        {
            "id": f"trail-{trail.pk}", "name": trail.title, "order": trail.route_order,
            "date_visited": None, "description": trail.description, "image": trail.image,
        }
        for trail in Trail.objects.published().filter(show_on_route=True)
    ]
    stops += [
        {
            "id": f"visit-{visit.pk}", "name": visit.name, "order": visit.order,
            "date_visited": visit.date_visited, "description": visit.description,
            "image": visit.photo.image if visit.photo else None,
        }
        for visit in VisitedLocation.objects.published().select_related("photo")
    ]
    return sorted(stops, key=lambda stop: (stop["order"], stop["name"].lower()))
