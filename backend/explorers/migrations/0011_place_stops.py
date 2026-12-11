"""Turns ticked trails into stops, and keeps every stop where it currently appears."""
from django.db import migrations


def place_stops(apps, schema_editor):
    Trail = apps.get_model("explorers", "Trail")
    Visit = apps.get_model("explorers", "VisitedLocation")
    ordered = [(v.order, v.name.lower(), v) for v in Visit.objects.all()]
    # Stops named after an adventure now point at it
    linked = set()
    for _, name, visit in ordered:
        trail = Trail.objects.filter(title__iexact=visit.name).exclude(pk__in=linked).first()
        if trail:
            visit.trail, visit.name = trail, ""
            linked.add(trail.pk)
    for trail in Trail.objects.filter(show_on_route=True).exclude(pk__in=linked):
        ordered.append((trail.route_order, trail.title.lower(), Visit(trail=trail, order=trail.route_order)))
    ordered.sort(key=lambda row: row[:2])
    for index, (_, _, visit) in enumerate(ordered):
        visit.position = round(index / max(len(ordered) - 1, 1) * 100, 1)
        visit.save()


class Migration(migrations.Migration):
    dependencies = [("explorers", "0010_route_stop_fields")]
    operations = [migrations.RunPython(place_stops, migrations.RunPython.noop)]
