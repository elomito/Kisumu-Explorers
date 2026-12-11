"""Adds "Show on route" to trails and moves route stops that repeat a trail onto it."""
from django.db import migrations, models


def tick_trails(apps, schema_editor):
    Trail = apps.get_model("explorers", "Trail")
    Visit = apps.get_model("explorers", "VisitedLocation")
    for visit in Visit.objects.all():
        trail = Trail.objects.filter(title__iexact=visit.name, show_on_route=False).first()
        # Stops with their own date, note or photo are kept as they are
        if trail and visit.is_published and not (visit.date_visited or visit.description or visit.photo_id):
            trail.show_on_route, trail.route_order = True, visit.order
            trail.save(update_fields=["show_on_route", "route_order"])
            visit.delete()


class Migration(migrations.Migration):
    dependencies = [("explorers", "0008_remove_route_positions")]

    operations = [
        migrations.AddField("trail", "show_on_route", models.BooleanField(
            default=False, help_text="Adds a stop to the home page route.", verbose_name="Show on route")),
        migrations.AddField("trail", "route_order", models.PositiveIntegerField(
            default=0, help_text="Smaller numbers come first on the route.", verbose_name="Route order")),
        migrations.RunPython(tick_trails, migrations.RunPython.noop),
    ]
