from django.db import migrations, models

def seed_settings(apps, schema_editor):
    apps.get_model("api", "WebsiteSettings").objects.using(schema_editor.connection.alias).get_or_create(pk=1)

class Migration(migrations.Migration):
    dependencies = [("api", "0005_publish_ellfarm_content")]
    operations = [
        migrations.CreateModel(
            name="WebsiteSettings",
            fields=[
                ("id", models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False, serialize=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("business_name", models.CharField(max_length=120, default="Ellfarm Agri-Ventures")),
                ("tagline", models.CharField(max_length=180, default="Farm · Innovation · Sustainability", blank=True)),
                ("logo", models.ImageField(upload_to="branding/", blank=True)),
                ("dark_logo", models.ImageField(upload_to="branding/", blank=True)),
                ("favicon", models.ImageField(upload_to="branding/", blank=True)),
                ("social_image", models.ImageField(upload_to="branding/", blank=True)),
                ("whatsapp_number", models.CharField(max_length=24, default="254719728383", help_text="International number, e.g. +254719728383.")),
                ("secondary_phone", models.CharField(max_length=40, blank=True)),
                ("catalogue_url", models.URLField(max_length=500, blank=True, help_text="Leave blank to derive the catalogue link from your WhatsApp number.")),
                ("whatsapp_message", models.CharField(max_length=500, default="Hello Ellfarm Agri-Ventures, I would like to make an enquiry.")),
                ("whatsapp_contact", models.BooleanField(default=True)),
                ("whatsapp_catalogue", models.BooleanField(default=True)),
                ("floating_whatsapp", models.BooleanField(default=True)),
                ("email", models.EmailField(default="elfarmagroventures@gmail.com", blank=True)),
                ("address", models.CharField(max_length=250, default="Mwibona Ward, Luanda Township, Vihiga County, Kenya")),
                ("opening_hours", models.CharField(max_length=250, blank=True)),
                ("maps_url", models.URLField(max_length=500, blank=True)),
                ("facebook", models.URLField(max_length=500, blank=True)),
                ("instagram", models.URLField(max_length=500, blank=True)),
                ("tiktok", models.URLField(max_length=500, blank=True)),
                ("linkedin", models.URLField(max_length=500, blank=True)),
                ("youtube", models.URLField(max_length=500, blank=True)),
                ("primary_color", models.CharField(max_length=7, default="#173e29")),
                ("secondary_color", models.CharField(max_length=7, default="#578344")),
                ("accent_color", models.CharField(max_length=7, default="#dfc478")),
                ("background_color", models.CharField(max_length=7, default="#f3f2e9")),
                ("seo_title", models.CharField(max_length=70, default="Ellfarm Agri-Ventures | Integrated Agriculture Kenya", blank=True)),
                ("seo_description", models.CharField(max_length=160, default="Integrated agriculture, consultancy and practical farmer education in Vihiga County, Kenya.", blank=True)),
                ("footer_text", models.CharField(max_length=250, default="Growing with farmers.", blank=True)),
                ("show_gallery_nav", models.BooleanField(default=False)),
                ("show_events_nav", models.BooleanField(default=False)),
            ],
            options={"verbose_name": "Website settings", "verbose_name_plural": "Website settings", "constraints": [models.CheckConstraint(condition=models.Q(id=1), name="website_settings_singleton")]},
        ),
        migrations.RunPython(seed_settings, migrations.RunPython.noop),
    ]
