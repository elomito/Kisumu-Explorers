import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("explorers", "0009_trail_route_toggle")]

    operations = [
        migrations.AddField("visitedlocation", "trail", models.OneToOneField(
            blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="route_stop",
            to="explorers.trail", verbose_name="Adventure",
            help_text="Pick one of your adventures, or leave empty and type a name.")),
        migrations.AlterField("visitedlocation", "name", models.CharField(
            blank=True, max_length=120, help_text="Only needed for somewhere that is not an adventure.")),
        migrations.AddField("visitedlocation", "position", models.FloatField(
            default=0, verbose_name="Position on route (%)",
            validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(100)],
            help_text="Click the picture below to choose the spot.")),
    ]
