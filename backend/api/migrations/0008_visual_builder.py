from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("api", "0007_studio_design_tokens")]
    operations = [
        migrations.AddField(model_name="sitepage", name="builder_draft", field=models.JSONField(default=dict, blank=True, editable=False)),
        migrations.AddField(model_name="pagesection", name="appearance", field=models.JSONField(default=dict, blank=True, editable=False)),
    ]
