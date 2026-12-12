from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("explorers", "0014_stop_coordinates")]

    operations = [
        migrations.AlterModelOptions("visitedlocation", {"ordering": ["pk"]}),
        migrations.RemoveField("visitedlocation", "position"),
        migrations.AlterField("visitedlocation", "x", models.FloatField(verbose_name="Across")),
        migrations.AlterField("visitedlocation", "y", models.FloatField(verbose_name="Down")),
    ]
