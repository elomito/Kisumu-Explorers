from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("explorers", "0012_remove_route_order")]

    operations = [
        migrations.CreateModel("RouteShape", [
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("extensions", models.JSONField(blank=True, default=list)),
        ]),
        migrations.AddField("visitedlocation", "x", models.FloatField(default=0, verbose_name="Across")),
        migrations.AddField("visitedlocation", "y", models.FloatField(default=0, verbose_name="Down")),
    ]
