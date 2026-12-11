import django.db.models.deletion
from django.db import migrations, models
from django.utils.text import slugify


def fill_slugs(apps, schema_editor):
    Trail = apps.get_model("explorers", "Trail")
    used = set()
    for trail in Trail.objects.order_by("pk"):
        base = slugify(trail.title) or "trail"
        slug, n = base, 2
        while slug in used:
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        trail.slug = slug
        trail.save(update_fields=["slug"])


class Migration(migrations.Migration):
    dependencies = [("explorers", "0001_initial")]

    operations = [
        migrations.AddField("trail", "slug", models.SlugField(blank=True, db_index=False, max_length=180)),
        migrations.RunPython(fill_slugs, migrations.RunPython.noop),
        migrations.AlterField("trail", "slug", models.SlugField(
            blank=True, help_text="Leave empty to create it from the title.", max_length=180, unique=True)),
        migrations.AddField("trail", "subtitle", models.CharField(blank=True, help_text='e.g. "Hiking Trail"', max_length=80)),
        migrations.AddField("trail", "tag", models.CharField(blank=True, help_text='e.g. "Popular"', max_length=40)),
        migrations.AddField("trail", "price_label", models.CharField(blank=True, help_text='e.g. "per person"', max_length=40)),
        migrations.AlterField("trail", "category", models.CharField(
            help_text="Filter group, e.g. hiking, boat-riding, camping", max_length=40)),
        migrations.AddField("place", "trail", models.ForeignKey(
            blank=True, help_text="The adventure opened by this place's booking button.", null=True,
            on_delete=django.db.models.deletion.SET_NULL, related_name="places", to="explorers.trail")),
    ]
