from django.db import migrations, models
import django.db.models.deletion


DEFAULT_PAGES = [
    ("home", "Homepage", "LUANDA · VIHIGA COUNTY · KENYA", "", "Quality livestock genetics, high-value horticulture, agricultural inputs and personalized farmer support — together in one commercial agricultural enterprise."),
    ("about", "About", "ABOUT ELFARM AGRO VENTURES", "Livestock and horticultural solutions.", "We are a commercial agricultural enterprise based in Luanda, Vihiga County, Kenya, providing smart, quality products and services essential to profitable agribusiness."),
    ("services", "What we do", "OUR PRODUCTS & SERVICES", "Practical solutions for every stage of growth.", "Discover quality agricultural products and personalized support for livestock, horticulture and agribusiness."),
    ("farms", "Farm units", "OUR FARM UNITS", "See what we grow and raise.", "Explore the livestock and horticultural units at Elfarm Agro Ventures in Luanda, Vihiga County."),
    ("shop", "Product catalogue", "ELFARM PRODUCT CATALOGUE", "Quality products for your farm.", "Explore our livestock, horticultural products and agricultural inputs. Request a quote to confirm specifications, stock, price and delivery options."),
    ("knowledge", "Knowledge centre", "KNOWLEDGE CENTRE", "Ideas, insights and learning for the field.", "Explore practical learning notes for Vihiga and Western Kenya, including mixed farming, crop planning, livestock feeding, soil care, water management and farm enterprise records. These resources are educational guides, not site-specific prescriptions."),
    ("contact", "Contact", "CONTACT ELFARM", "Let's grow something together.", "Contact Elfarm about livestock, horticulture, agricultural inputs, farm visits, extension, veterinary support or agribusiness planning."),
    ("gallery", "Gallery", "GALLERY", "A closer look at agriculture in action.", "Explore photographs published by Elfarm Agro Ventures."),
    ("events", "Training and visits", "FARMER EDUCATION & VISITS", "Learn together. Put knowledge to work.", "Elfarm offers individual and community-level extension education, farm visits and consultations. Contact us about current arrangements."),
    ("livestock", "Livestock", "LIVESTOCK", "Quality livestock genetics.", "Elfarm raises pigs, indigenous poultry, dairy goats and rabbits, with an emphasis on quality breeding genetics and commercially viable farm enterprises."),
    ("horticulture", "Horticulture", "HORTICULTURE", "High-value crops and seedlings.", "Explore Elfarm’s horticultural range and crop production support."),
    ("animal-feeds", "Agricultural inputs", "AGRICULTURAL INPUTS", "Essential inputs for productive farms.", "Elfarm offers agricultural inputs to support your crop and livestock enterprise. Confirm current product specifications and availability with our team."),
    ("extension", "Extension and farmer education", "EXTENSION & FARMER EDUCATION", "Practical guidance for farmers and communities.", "We provide personalized extension support to individual farmers and community-level education on smart farming."),
    ("veterinary-support", "Veterinary support", "VETERINARY SUPPORT", "Support for livestock challenges.", "Elfarm offers support to farmers experiencing livestock health and production challenges."),
    ("farm-management", "Farm planning and management", "FARM PLANNING & MANAGEMENT", "Build a practical agribusiness plan.", "We provide farm planning, farm management and consultations for farmers interested in starting or improving an agricultural enterprise."),
    ("feed-production", "Feed production", "FARM PLANNING & MANAGEMENT", "Build a practical agribusiness plan.", "We provide farm planning, farm management and consultations for farmers interested in starting or improving an agricultural enterprise."),
]


def seed_default_pages(apps, schema_editor):
    SitePage = apps.get_model("api", "SitePage")
    for slug, name, tag, title, description in DEFAULT_PAGES:
        defaults = {"name": name, "hero_tag": tag, "title": title, "description": description,
                    "is_published": True, "use_cms_layout": False}
        if slug == "home":
            defaults.update({"primary_button_label": "Explore our products", "primary_button_url": "/shop",
                             "secondary_button_label": "Speak to our team", "secondary_button_url": "/contact"})
        SitePage.objects.get_or_create(slug=slug, defaults=defaults)


def unseed_default_pages(apps, schema_editor):
    SitePage = apps.get_model("api", "SitePage")
    SitePage.objects.filter(slug__in=[item[0] for item in DEFAULT_PAGES]).delete()


class Migration(migrations.Migration):
    dependencies = [("api", "0002_product_whatsapp_catalogue_fields")]

    operations = [
        migrations.CreateModel(
            name="SitePage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("slug", models.SlugField(help_text="Route key, e.g. home, about, services, farms, shop, knowledge, contact, gallery or events.", max_length=100, unique=True)),
                ("name", models.CharField(help_text="Internal page name shown in the staff CMS.", max_length=120)),
                ("hero_tag", models.CharField(blank=True, max_length=120)),
                ("title", models.CharField(blank=True, max_length=240)),
                ("description", models.TextField(blank=True)),
                ("hero_image", models.ImageField(blank=True, upload_to="pages/")),
                ("primary_button_label", models.CharField(blank=True, max_length=80)),
                ("primary_button_url", models.CharField(blank=True, max_length=500)),
                ("secondary_button_label", models.CharField(blank=True, max_length=80)),
                ("secondary_button_url", models.CharField(blank=True, max_length=500)),
                ("seo_title", models.CharField(blank=True, max_length=70)),
                ("seo_description", models.CharField(blank=True, max_length=160)),
                ("use_cms_layout", models.BooleanField(default=False, help_text="When enabled and at least one section is published, the CMS sections replace the page's built-in body layout.")),
                ("is_published", models.BooleanField(default=True)),
            ],
            options={"ordering": ("name",)},
        ),
        migrations.CreateModel(
            name="PageSection",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("section_type", models.CharField(choices=[("text", "Text section"), ("image_text", "Image and text"), ("feature_list", "Feature list"), ("callout", "Callout"), ("cta", "Call to action")], default="text", max_length=16)),
                ("eyebrow", models.CharField(blank=True, max_length=120)),
                ("heading", models.CharField(blank=True, max_length=240)),
                ("body", models.TextField(blank=True, help_text="Plain text. Separate paragraphs with a blank line.")),
                ("bullets", models.TextField(blank=True, help_text="Optional list: enter one item per line.")),
                ("image", models.ImageField(blank=True, upload_to="page-sections/")),
                ("image_position", models.CharField(choices=[("left", "Image left"), ("right", "Image right")], default="left", max_length=8)),
                ("button_label", models.CharField(blank=True, max_length=80)),
                ("button_url", models.CharField(blank=True, help_text="Use a site path such as /contact or a full HTTPS URL.", max_length=500)),
                ("background", models.CharField(choices=[("white", "White"), ("light", "Light"), ("dark", "Dark green")], default="white", max_length=8)),
                ("sort_order", models.PositiveSmallIntegerField(default=0)),
                ("is_published", models.BooleanField(default=True)),
                ("page", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="sections", to="api.sitepage")),
            ],
            options={"ordering": ("sort_order", "pk")},
        ),
        migrations.RunPython(seed_default_pages, unseed_default_pages),
    ]
