from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("api","0010_page_revision"), migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.AlterModelOptions(name="pagerevision",options={"ordering":["-pk"],"permissions":[("publish_studio_page","Can publish Studio page sections")]}),
        migrations.CreateModel(name="ScheduledPageRelease",fields=[
            ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
            ("rows",models.JSONField(default=list)),
            ("use_cms_layout",models.BooleanField(default=False)),
            ("base_revision",models.CharField(max_length=64)),
            ("draft_revision",models.CharField(max_length=64)),
            ("due_at",models.DateTimeField(db_index=True)),
            ("status",models.CharField(default="pending",max_length=16)),
            ("error",models.CharField(blank=True,max_length=250)),
            ("created_at",models.DateTimeField(auto_now_add=True)),
            ("actor",models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,to=settings.AUTH_USER_MODEL)),
            ("page",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="scheduled_releases",to="api.sitepage")),
        ]),
    ]
