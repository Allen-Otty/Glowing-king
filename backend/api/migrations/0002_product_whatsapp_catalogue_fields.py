from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("api", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="product",
            name="sku",
            field=models.CharField(blank=True, help_text="Optional unique stock keeping unit for internal product tracking.", max_length=64, null=True, unique=True),
        ),
        migrations.AddField(
            model_name="product",
            name="regular_price",
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True),
        ),
        migrations.AddField(
            model_name="product",
            name="sale_price",
            field=models.DecimalField(blank=True, decimal_places=2, help_text="Optional discounted price. Enter a regular price as well.", max_digits=12, null=True),
        ),
        migrations.AddField(
            model_name="product",
            name="availability",
            field=models.CharField(choices=[("in_stock", "In stock"), ("on_request", "Availability on request"), ("out_of_stock", "Out of stock")], default="on_request", max_length=16),
        ),
        migrations.AddField(
            model_name="product",
            name="whatsapp_product_url",
            field=models.URLField(blank=True, help_text="Optional HTTPS product-share link copied from the Elfarm WhatsApp Business catalogue.", max_length=500),
        ),
        migrations.AlterField(
            model_name="product",
            name="price",
            field=models.DecimalField(blank=True, decimal_places=2, help_text="Legacy/current public price. Regular and discounted prices below take display priority when provided.", max_digits=12, null=True),
        ),
        migrations.AlterField(
            model_name="product",
            name="image",
            field=models.ImageField(blank=True, help_text="Public product photograph. Stored using the configured Cloudinary media storage.", upload_to="products/"),
        ),
    ]
