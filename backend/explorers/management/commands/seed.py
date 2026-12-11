"""Load the places, trails and route stops that are currently hardcoded in the React app.

Usage:
    python manage.py seed --images-dir ../public
"""
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from explorers.models import Category, Place, Trail, TrailHighlight, VisitedLocation

PLACES = [
    ("Kajulu Hills", "Hiking", "images/kajulu hills.JPG", "kajulu-hills"),
    ("Kit Mikayi", "Hiking", "images/place 1.png", "kit-mikayi"),
    ("Lake Victoria", "Boat Riding", "images/lake victoria.jpg", "lake-victoria"),
    ("Kanyimon", "sky-cycling", "images/sky-cycling.JPG", "kanyimon"),
    ("Riat Hills", "Camping", "images/camping.jpg", "riat-hills"),
    ("Show Ground", "Team building", "images/team-building.jpg", "show-ground"),
]

# The stops already drawn into the frontend's route illustration (public/images/trails.png).
# x/y are % across/down that picture.
VISITED = [
    ("zone01kisumu", 20.6, 81.9),
    ("Kajulu Hills", 32.4, 69.0),
    ("Lake Victoria", 41.6, 54.2),
    ("Airport", 47.4, 56.5),
    ("Kit Mikayi", 55.6, 41.9),
    ("Impala Park", 62.8, 60.3),
    ("Homabay", 85.9, 45.8),
]

TRAILS = [
    dict(slug="kajulu-hills",
         title="Kajulu Hills",
         subtitle="Hiking Trail",
         category="hiking",
         location="Kajulu Hills, Kisumu",
         elevation="1,580 m",
         difficulty="Moderate",
         duration="4–5 hrs",
         group_size="Min 10",
         price="KES 1,000",
         price_label="per person",
         rating="4.95",
         reviews=118,
         tag="Popular",
         description="Trek through the scenic Kajulu Hills overlooking Kisumu city and Lake Victoria. Enjoy breathtaking panoramic views and fresh highland air.",
         image_path="images/kajulu hills.JPG",
         highlights=["Panoramic views of Lake Victoria", "Experienced local guide", "Light refreshments included"]),
    dict(slug="kit-mikayi",
         title="Kit Mikayi",
         subtitle="Rock Adventure",
         category="hiking",
         location="Kisumu West",
         elevation="1,520 m",
         difficulty="Easy to Moderate",
         duration="3–4 hrs",
         group_size="Min 14",
         price="KES 1,800",
         price_label="per person",
         rating="4.97",
         reviews=203,
         tag="Cultural",
         description="Visit the legendary Kit Mikayi – 'Stone of the First Wife' – a giant rock formation steeped in Luo culture and folklore.",
         image_path="images/place 1.png",
         highlights=["Cultural & historical site", "Local guide storytelling", "Family friendly"]),
    dict(slug="lake-victoria",
         title="Lake Victoria",
         subtitle="Boat Riding",
         category="boat-riding",
         location="Dunga Beach, Kisumu",
         elevation="1,135 m",
         difficulty="Easy",
         duration="2–3 hrs",
         group_size="Min 15",
         price="KES 1,500",
         price_label="per person",
         rating="4.98",
         reviews=312,
         tag="Best Seller",
         description="Cruise the calm waters of Africa's largest lake at sunset. Spot hippos, fish eagles and enjoy the golden horizon.",
         image_path="images/lake victoria.jpg",
         highlights=["Sunset boat cruise", "Life jackets provided", "Wildlife & bird spotting"]),
    dict(slug="kanyimon",
         title="Kanyimon",
         subtitle="Sky Cycling",
         category="sky-cycling",
         location="Kanyimon, Kisumu",
         elevation="1,490 m",
         difficulty="Moderate",
         duration="2–3 hrs",
         group_size="Min 10",
         price="KES 4,000",
         price_label="per person",
         rating="4.93",
         reviews=87,
         tag="Thrill",
         description="Defy gravity on thrilling elevated sky cycles above the treetops. An unforgettable adrenaline-packed experience.",
         image_path="images/sky-cycling.JPG",
         highlights=["Safety harness & gear provided", "Stunning aerial views", "Unique adventure activity"]),
    dict(slug="riat-hills",
         title="Riat Hills",
         subtitle="Camping Escape",
         category="camping",
         location="Riat Hills, Kisumu",
         elevation="1,610 m",
         difficulty="Easy",
         duration="Overnight",
         group_size="Min 15",
         price="KES 3,000",
         price_label="per person",
         rating="4.91",
         reviews=76,
         tag="Overnight",
         description="Escape the city and camp under the stars at Riat Hills. Wake up to misty highland mornings and stunning views of Lake Victoria.",
         image_path="images/camping.jpg",
         highlights=["Bonfire & stargazing night", "Tents & sleeping gear included", "Breakfast served in the morning"]),
    dict(slug="show-ground",
         title="Show Ground",
         subtitle="Team Building",
         category="team-building",
         location="ASK Show Ground, Kisumu",
         elevation="1,135 m",
         difficulty="Easy",
         duration="Full Day",
         group_size="Min 20",
         price="KES 2,000",
         price_label="per person",
         rating="4.89",
         reviews=54,
         tag="Groups",
         description="Strengthen team bonds through fun, structured outdoor activities. Perfect for corporate teams, schools and community groups.",
         image_path="images/team-building.jpg",
         highlights=["Custom team activities", "Facilitator & MC included", "Lunch & refreshments provided"]),
]


class Command(BaseCommand):
    help = "Seed places and trails from the current frontend data."

    def add_arguments(self, parser):
        parser.add_argument("--images-dir", help="Path to the frontend 'public' folder (to upload place images).")

    def handle(self, *args, **opts):
        base = Path(opts["images_dir"]) if opts.get("images_dir") else None

        def attach(obj, rel, label):
            path = base / rel if base else None
            if path and path.exists():
                with path.open("rb") as fh:
                    obj.image.save(path.name, File(fh), save=True)
            else:
                self.stdout.write(self.style.WARNING(f"No image for {label} - add one in the admin."))

        trails = {}
        for order, data in enumerate(TRAILS, start=1):
            fields = dict(data, order=order)
            highlights = fields.pop("highlights")
            image = fields.pop("image_path")
            trail, created = Trail.objects.get_or_create(slug=fields.pop("slug"), defaults=fields)
            if created:
                TrailHighlight.objects.bulk_create(TrailHighlight(trail=trail, text=t) for t in highlights)
                attach(trail, image, trail.title)
            trails[trail.slug] = trail

        for order, (name, cat, rel, slug) in enumerate(PLACES, start=1):
            category, _ = Category.objects.get_or_create(name=cat)
            place, created = Place.objects.get_or_create(
                name=name, defaults={"category": category, "order": order}
            )
            if created:
                attach(place, rel, name)
            if place.trail is None:
                place.trail = trails[slug]
                place.save(update_fields=["trail"])
        for order, (name, x, y) in enumerate(VISITED, start=1):
            VisitedLocation.objects.get_or_create(
                name=name, defaults={"order": order, "x_percent": x, "y_percent": y}
            )
        self.stdout.write(self.style.SUCCESS("Seed complete."))
