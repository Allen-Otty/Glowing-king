from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("api", "0008_visual_builder")]
    operations = [
        migrations.AddField(model_name="websitesettings", name="global_components", field=models.JSONField(default=dict, blank=True, editable=False)),
        migrations.CreateModel(name="SectionTemplate", fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("name", models.CharField(max_length=120, unique=True)),
            ("rows", models.JSONField(default=list)),
            ("created_at", models.DateTimeField(auto_now_add=True)),
        ], options={"ordering": ["name"]}),
    ]
