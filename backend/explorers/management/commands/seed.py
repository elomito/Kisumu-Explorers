"""Load the starting places, adventures and route stops from explorers/seed_data.json.

Safe to run again: rows that already exist are left as they are.

Usage:
    python manage.py seed --images-dir ../public
"""
import json
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from explorers.models import Category, Place, Trail, TrailHighlight, VisitedLocation

DATA_FILE = Path(__file__).resolve().parents[2] / "seed_data.json"


class Command(BaseCommand):
    help = "Load the starting places, adventures and route stops."

    def add_arguments(self, parser):
        parser.add_argument("--images-dir", help="Path to the frontend 'public' folder (to upload images).")

    def handle(self, *args, **opts):
        self.images_dir = Path(opts["images_dir"]) if opts.get("images_dir") else None
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        trails = self.seed_trails(data["trails"])
        self.seed_places(data["places"], trails)
        self.seed_visited(data["visited"])
        self.stdout.write(self.style.SUCCESS("Seed complete."))

    def seed_trails(self, rows):
        trails = {}
        for order, row in enumerate(rows, start=1):
            image, highlights = row.pop("image"), row.pop("highlights")
            fields = {**row, "category": self.category(row["category"]), "order": order}
            trail, created = Trail.objects.get_or_create(slug=row["slug"], defaults=fields)
            if created:
                TrailHighlight.objects.bulk_create(TrailHighlight(trail=trail, text=t) for t in highlights)
                self.attach_image(trail, image)
            trails[trail.slug] = trail
        return trails

    def seed_places(self, rows, trails):
        for order, row in enumerate(rows, start=1):
            place, created = Place.objects.get_or_create(
                name=row["name"], defaults={"category": self.category(row["category"]), "order": order}
            )
            if created:
                self.attach_image(place, row["image"])
            if place.trail is None:
                place.trail = trails[row["trail"]]
                place.save(update_fields=["trail"])

    def seed_visited(self, rows):
        for order, row in enumerate(rows, start=1):
            VisitedLocation.objects.get_or_create(name=row["name"], defaults={**row, "order": order})

    def category(self, name):
        """Reuse a category however it is capitalised or hyphenated."""
        for category in Category.objects.all():
            if slugify(category.name) == slugify(name):
                return category
        return Category.objects.create(name=name)

    def attach_image(self, obj, relative_path):
        path = self.images_dir / relative_path if self.images_dir else None
        if path and path.exists():
            with path.open("rb") as fh:
                obj.image.save(path.name, File(fh), save=True)
        else:
            self.stdout.write(self.style.WARNING(f"No image for {obj} - add one in the admin."))
