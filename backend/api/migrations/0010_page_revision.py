from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("api", "0009_studio_global_components")]
    operations = [
        migrations.CreateModel(name="PageRevision", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("rows", models.JSONField(default=list)),
            ("use_cms_layout", models.BooleanField(default=False)),
            ("actor", models.CharField(max_length=150)),
            ("action", models.CharField(max_length=24)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
            ("page", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="studio_revisions", to="api.sitepage")),
        ], options={"ordering":["-pk"]}),
    ]
