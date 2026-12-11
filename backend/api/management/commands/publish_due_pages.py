from django.core.management.base import BaseCommand
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from api.models import SitePage, ScheduledPageRelease
from api.builder import snapshot, revision, draft_token, validate_rows, media_library, publish_rows, can_publish

def execute_release(pk):
    with transaction.atomic():
        # Same lock order as the editor to avoid deadlocks.
        reference=ScheduledPageRelease.objects.get(pk=pk)
        page=SitePage.objects.select_for_update().get(pk=reference.page_id)
        release=ScheduledPageRelease.objects.select_for_update().get(pk=pk)
        if release.status!="pending" or release.due_at>timezone.now():
            return False
        list(page.sections.select_for_update())
        current=snapshot(page)
        try:
            with transaction.atomic():
                user=release.actor
                if not user or not user.is_active or not user.is_staff or not can_publish(user) or not all(user.has_perm("api."+p) for p in ("change_sitepage","change_pagesection","add_pagesection")):
                    raise PermissionDenied("Publishing authority revoked.")
                if revision(current,page.use_cms_layout)!=release.base_revision or draft_token(page)!=release.draft_revision:
                    raise ValidationError("Content changed after scheduling; reschedule explicitly.")
                rows=validate_rows(release.rows,{r["id"] for r in current},{"",*media_library(page)})
                if release.use_cms_layout and not any(r["is_published"] for r in rows):
                    raise ValidationError("No visible sections.")
                publish_rows(page,current,rows,release.use_cms_layout,user)
        except (ValidationError,PermissionDenied) as exc:
            release.status="blocked"
            release.error=str(exc)[:250]
        else:
            release.status="published"
        release.save(update_fields=["status","error"])
        return release.status=="published"

class Command(BaseCommand):
    help="Publish due, approved Studio releases. Run periodically using a trusted scheduler."
    def handle(self,*args,**options):
        ids=list(ScheduledPageRelease.objects.filter(status="pending",due_at__lte=timezone.now()).order_by("due_at").values_list("pk",flat=True)[:100])
        count=sum(execute_release(pk) for pk in ids)
        self.stdout.write(f"Published {count} of {len(ids)} due releases.")
