import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("explorers", "0005_move_places_into_trails")]

    operations = [
        migrations.RemoveField("trail", "category"),
        migrations.RenameField("trail", "category_link", "category"),
        migrations.AlterField("trail", "category", models.ForeignKey(
            on_delete=django.db.models.deletion.PROTECT, related_name="trails", to="explorers.category")),
    ]
