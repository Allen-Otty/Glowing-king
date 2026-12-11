from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("api", "0011_editorial_workflow")]
    operations = [migrations.CreateModel(name="StudioFont",fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
        ("family",models.CharField(max_length=64,unique=True)),
        ("digest",models.CharField(max_length=64,unique=True)),
        ("data",models.BinaryField(editable=False)),
        ("weight",models.PositiveSmallIntegerField(default=400)),
        ("created_at",models.DateTimeField(auto_now_add=True)),
    ])]
