import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("explorers", "0011_place_stops")]

    operations = [
        migrations.AlterModelOptions("visitedlocation", {"ordering": ["position"]}),
        migrations.RemoveField("visitedlocation", "order"),
        migrations.RemoveField("trail", "show_on_route"),
        migrations.RemoveField("trail", "route_order"),
        migrations.AlterField("visitedlocation", "position", models.FloatField(
            verbose_name="Position on route (%)",
            validators=[django.core.validators.MinValueValidator(0), django.core.validators.MaxValueValidator(100)],
            help_text="Click the picture below to choose the spot.")),
    ]
