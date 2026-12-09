from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("api", "0003_editable_site_pages")]
    operations = [
        migrations.AddField(model_name="sitepage", name="hero_style", field=models.CharField(choices=[("static", "Static photograph"), ("parallax", "Parallax scroll"), ("panorama", "Horizontal panorama"), ("slideshow", "Image slideshow")], default="static", max_length=12, help_text="Homepage hero effect. Add slideshow photos in Gallery items using Homepage slide slots.")),
        migrations.AddField(model_name="sitepage", name="hero_alignment", field=models.CharField(choices=[("left", "Left"), ("center", "Centered"), ("right", "Right")], default="left", max_length=8, help_text="Homepage hero text alignment.")),
        migrations.AddField(model_name="sitepage", name="hero_height", field=models.CharField(choices=[("standard", "Standard"), ("compact", "Compact"), ("full", "Full viewport")], default="standard", max_length=8, help_text="Homepage hero height.")),
        migrations.AlterField(model_name="pagesection", name="section_type", field=models.CharField(choices=[("text", "Text section"), ("image_text", "Image and text"), ("feature_list", "Feature list"), ("callout", "Callout"), ("cta", "Call to action"), ("cards", "Card grid"), ("accordion", "Expandable information"), ("centered", "Centered editorial section")], default="text", max_length=16)),
        migrations.AlterField(model_name="pagesection", name="bullets", field=models.TextField(blank=True, help_text="Optional list: enter one item per line. For cards and accordion, use Title | Description.")),
    ]
