from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("explorers", "0007_remove_place")]

    operations = [
        migrations.RemoveField("visitedlocation", "x_percent"),
        migrations.RemoveField("visitedlocation", "y_percent"),
        migrations.AlterField("visitedlocation", "order", models.PositiveIntegerField(
            help_text="Smaller numbers come first on the route.")),
    ]
