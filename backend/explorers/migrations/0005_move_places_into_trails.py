"""Every home page "place" becomes a trail with "Show on home page" ticked. Nothing is dropped."""
from django.db import migrations
from django.utils.text import slugify


def move_places(apps, schema_editor):
    Category = apps.get_model("explorers", "Category")
    Place = apps.get_model("explorers", "Place")
    Trail = apps.get_model("explorers", "Trail")
    GalleryPhoto = apps.get_model("explorers", "GalleryPhoto")

    categories = {slugify(c.name): c for c in Category.objects.all()}

    def category_for(name):
        key = slugify(name) or "other"
        if key not in categories:
            categories[key] = Category.objects.create(name=name.strip().replace("-", " ").title() or "Other")
        return categories[key]

    for trail in Trail.objects.all():
        trail.category_link = category_for(trail.category)
        trail.save(update_fields=["category_link"])

    def free_slug(title):
        base = slugify(title) or "trail"
        slug, n = base, 2
        while Trail.objects.filter(slug=slug).exists():
            slug, n = f"{base}-{n}", n + 1
        return slug

    for place in Place.objects.all():
        match = place.trail_id and Trail.objects.filter(pk=place.trail_id).first()
        match = match or Trail.objects.filter(title__iexact=place.name).first()
        if match and not match.show_on_home:
            trail = match
            trail.show_on_home = place.is_published
            trail.image = trail.image or place.image
            trail.description = trail.description or place.description
        else:
            trail = Trail(
                title=place.name, slug=free_slug(place.name), location="", category=place.category.name,
                category_link=place.category, image=place.image, description=place.description,
                order=place.order, show_on_home=True, is_published=place.is_published,
            )
        trail.save()
        GalleryPhoto.objects.filter(place=place).update(trail=trail)


class Migration(migrations.Migration):
    dependencies = [("explorers", "0004_trail_home_fields")]
    operations = [migrations.RunPython(move_places, migrations.RunPython.noop)]
