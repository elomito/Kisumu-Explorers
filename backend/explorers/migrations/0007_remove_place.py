from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("explorers", "0006_trail_category_dropdown")]

    operations = [
        migrations.RemoveField("galleryphoto", "place"),
        migrations.DeleteModel("Place"),
    ]
