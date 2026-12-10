from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("api", "0006_website_settings")]
    operations = [migrations.AddField(model_name="websitesettings", name="design_tokens", field=models.JSONField(default=dict, blank=True, editable=False))]
