import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("explorers", "0003_inquiry_trail")]

    operations = [
        migrations.AddField("trail", "show_on_home", models.BooleanField(
            default=False, help_text="Adds a card to the home page.", verbose_name="Show on home page")),
        migrations.AddField("trail", "category_link", models.ForeignKey(
            null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="explorers.category")),
        migrations.AlterField("galleryphoto", "place", models.ForeignKey(
            blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
            related_name="place_photos", to="explorers.place")),
        migrations.AddField("galleryphoto", "trail", models.ForeignKey(
            blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
            related_name="photos", to="explorers.trail")),
    ]
