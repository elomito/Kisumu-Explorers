"""Turns "percent along the line" into a spot on the picture, so the line can grow."""
import math

from django.db import migrations

from explorers.route_geometry import BASE_PATH


def set_coordinates(apps, schema_editor):
    segments = [(a, b, math.dist(a, b)) for a, b in zip(BASE_PATH, BASE_PATH[1:])]
    total = sum(length for _, _, length in segments)
    for visit in apps.get_model("explorers", "VisitedLocation").objects.all():
        remaining = visit.position / 100 * total
        for a, b, length in segments:
            if remaining <= length:
                break
            remaining -= length
        part = min(remaining / length, 1)
        visit.x = round(a[0] + (b[0] - a[0]) * part, 1)
        visit.y = round(a[1] + (b[1] - a[1]) * part, 1)
        visit.save(update_fields=["x", "y"])


class Migration(migrations.Migration):
    dependencies = [("explorers", "0013_route_extensions")]
    operations = [migrations.RunPython(set_coordinates, migrations.RunPython.noop)]
