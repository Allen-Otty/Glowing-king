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

DEFAULT_SECTIONS = [
    ("home", 10, "text", "YOUR PARTNER IN AGRIBUSINESS", "Better farming starts with the right support.", "Elfarm Agro Ventures is a commercial agricultural enterprise offering livestock and horticultural solutions. We bring quality products and practical technical support together to help farmers establish, maintain and grow profitable enterprises.", "", "", "", "light"),
    ("home", 20, "feature_list", "OUR FARM UNITS", "Five areas. One integrated farm.", "Explore our livestock and horticulture units.", "Piggery unit\nIndigenous poultry unit\nDairy goat unit\nRabbit unit\nHorticulture unit", "Explore the farm", "/farms", "white"),
    ("home", 30, "feature_list", "WHAT WE OFFER", "Products and services that work together.", "Quality products and personalized support for farmers.", "Livestock and breeding stock\nHorticulture\nAgricultural inputs\nExtension and farmer education\nVeterinary support\nFarm planning and management", "Explore services", "/services", "white"),
    ("home", 40, "callout", "WHY CHOOSE ELFARM", "Practical models. Real farming goals.", "We focus on practical and profitable models, efficiency, accountability and personalized farmer support.", "Quality\nProfitability\nAccountability\nAccessibility", "", "", "dark"),
    ("home", 50, "cta", "LET'S WORK TOGETHER", "Ready to grow? Talk to Elfarm.", "Discuss your farm, production goals and the support you need.", "", "Start a conversation", "/contact", "dark"),
    ("about", 10, "text", "WHO WE ARE", "Quality products. Practical expertise.", "Our livestock units include pigs, indigenous poultry, dairy goats and rabbits, with a focus on quality breeding genetics. Our horticultural range includes high-value fruit trees, seedlings and African leafy vegetables, complemented by seeds, fertilizers and animal feeds.\n\nWe support individual farmers and communities through extension education, veterinary support, farm planning, management, visits and consultations.", "", "Explore our solutions", "/services", "white"),
    ("about", 20, "callout", "OUR APPROACH", "Helping farmers build profitable enterprises.", "We aim to provide practical and profitable models, efficiency and accountability, personalized extension support, and convenient, cost-effective solutions.", "", "Talk to our team", "/contact", "dark"),
    ("services", 10, "feature_list", "WHAT WE OFFER", "Products and services that work together.", "Discover quality agricultural products and personalized support for livestock, horticulture and agribusiness.", "Livestock and breeding stock\nHorticulture\nAgricultural inputs\nExtension and farmer education\nVeterinary support\nFarm planning and management", "Discuss your needs", "/contact", "light"),
    ("farms", 10, "feature_list", "OUR FARM UNITS", "Five areas. One integrated farm.", "Explore the livestock and horticultural units at Elfarm Agro Ventures.", "Piggery unit\nIndigenous poultry unit\nDairy goat unit\nRabbit unit\nHorticulture unit", "Enquire about a farm visit", "/contact", "light"),
    ("knowledge", 10, "text", "KNOWLEDGE CENTRE", "Ideas, insights and learning for the field.", "Explore practical learning notes for Vihiga and Western Kenya, including mixed farming, crop planning, livestock feeding, soil care, water management and farm enterprise records. These resources are educational guides, not site-specific prescriptions.", "", "", "", "white"),
    ("contact", 10, "cta", "CONTACT ELFARM", "Let's grow something together.", "Contact Elfarm about livestock, horticulture, agricultural inputs, farm visits, extension, veterinary support or agribusiness planning.", "", "Send an enquiry", "/contact", "light"),
    ("livestock", 10, "feature_list", "HOW WE CAN SUPPORT", "Quality livestock genetics.", "Elfarm raises pigs, indigenous poultry, dairy goats and rabbits, with an emphasis on quality breeding genetics and commercially viable farm enterprises.", "Piggery unit\nIndigenous poultry unit\nDairy goat unit\nRabbit unit\nBreeding stock enquiries and husbandry support", "Discuss livestock", "/contact", "light"),
    ("horticulture", 10, "feature_list", "HOW WE CAN SUPPORT", "High-value crops and seedlings.", "Explore Elfarm’s horticultural range and crop production support.", "High-value fruit trees\nSeedlings\nAfrican leafy vegetables\nCrop and farm planning enquiries", "Discuss horticulture", "/contact", "light"),
    ("animal-feeds", 10, "feature_list", "HOW WE CAN SUPPORT", "Essential inputs for productive farms.", "Elfarm offers agricultural inputs to support your crop and livestock enterprise.", "Seeds\nFertilizers\nAnimal feeds\nProduct and quotation enquiries", "Request a quotation", "/contact", "light"),
    ("extension", 10, "feature_list", "HOW WE CAN SUPPORT", "Practical guidance for farmers and communities.", "We provide personalized extension support to individual farmers and community-level education on smart farming.", "Individual farmer support\nCommunity-level farmer education\nOn-farm visits\nExtension consultations", "Discuss farmer support", "/contact", "light"),
    ("veterinary-support", 10, "feature_list", "HOW WE CAN SUPPORT", "Support for livestock challenges.", "Elfarm offers support to farmers experiencing livestock health and production challenges.", "Discuss livestock concerns\nRequest animal-health support\nArrange appropriate follow-up\nConfirm the scope and qualified provider before treatment", "Contact Elfarm", "/contact", "light"),
    ("farm-management", 10, "feature_list", "HOW WE CAN SUPPORT", "Build a practical agribusiness plan.", "We provide farm planning, farm management and consultations for farmers interested in starting or improving an agricultural enterprise.", "Farm planning consultations\nFarm management support\nPractical, profitable enterprise models\nFarm visits and personalized guidance", "Discuss farm planning", "/contact", "light"),
]


def seed_default_pages(apps, schema_editor):
    SitePage = apps.get_model("api", "SitePage")
    PageSection = apps.get_model("api", "PageSection")
    for slug, name, tag, title, description in DEFAULT_PAGES:
        defaults = {"name": name, "hero_tag": tag, "title": title, "description": description,
                    "is_published": True, "use_cms_layout": False}
        if slug == "home":
            defaults.update({"primary_button_label": "Explore our products", "primary_button_url": "/shop",
                             "secondary_button_label": "Speak to our team", "secondary_button_url": "/contact"})
        page, _ = SitePage.objects.get_or_create(slug=slug, defaults=defaults)
    for slug, order, kind, eyebrow, heading, body, bullets, button_label, button_url, background in DEFAULT_SECTIONS:
        page = SitePage.objects.get(slug=slug)
        PageSection.objects.get_or_create(page=page, sort_order=order, defaults={
            "section_type": kind, "eyebrow": eyebrow, "heading": heading, "body": body,
            "bullets": bullets, "button_label": button_label, "button_url": button_url,
            "background": background, "is_published": True,
        })
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    group = Group.objects.filter(name="Content Manager").first()
    if group:
        permissions = Permission.objects.filter(content_type__app_label="api",
            content_type__model__in=["sitepage", "pagesection"],
            codename__in=["view_sitepage", "add_sitepage", "change_sitepage",
                          "view_pagesection", "add_pagesection", "change_pagesection"])
        group.permissions.add(*permissions)


def unseed_default_pages(apps, schema_editor):
    SitePage = apps.get_model("api", "SitePage")
    Group = apps.get_model("auth", "Group")
    Permission = apps.get_model("auth", "Permission")
    group = Group.objects.filter(name="Content Manager").first()
    if group:
        permissions = Permission.objects.filter(content_type__app_label="api",
            content_type__model__in=["sitepage", "pagesection"])
        group.permissions.remove(*permissions)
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
