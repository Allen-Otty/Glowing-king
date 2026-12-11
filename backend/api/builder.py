import hashlib
import json
from datetime import timedelta
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from urllib.parse import urlsplit
from django.contrib import admin
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_http_methods
from .layout_tree import validate_tree, tree_images
from .studio_fonts import font_families
from .element_styles import element_styles, ELEMENTS, DEVICES, NUMERIC, COLORS, CHOICES
from .models import SitePage, PageSection, GalleryItem, PageRevision, ScheduledPageRelease

FIELDS = ("section_type", "eyebrow", "heading", "body", "bullets", "image_position", "button_label", "button_url", "background")
LIMITS = {"eyebrow":120,"heading":240,"body":20000,"bullets":12000,"button_label":80,"button_url":500}
STYLES = {"font":["inherit","Georgia","Arial","Verdana","DM Sans","Playfair Display"],"size":[0,24,32,40,48,56],"align":["inherit","left","center","right"],"spacing":[0,24,48,72,96],"radius":[0,8,16,24],"columns":[0,2,3,4]}
def appearance(raw):
    if not isinstance(raw,dict):
        return {}
    result={k:v for k,v in raw.items() if k in STYLES and any(type(v) is type(x) and v==x for x in STYLES[k])}
    if "elements" in raw:
        try:
            result["elements"]=element_styles(raw["elements"])
        except ValidationError:
            pass
    if "tree" in raw:
        try:
            result["tree"]=validate_tree(raw["tree"])
        except ValidationError:
            pass
    return result
def snapshot(page):
    return [{"id":s.pk, **{k:getattr(s,k) for k in FIELDS}, "image":s.image.name or "", "appearance":appearance(s.appearance), "is_published":s.is_published} for s in page.sections.all()]
def revision(rows, layout):
    return hashlib.sha256(json.dumps([rows,layout],sort_keys=True).encode()).hexdigest()
def validate_rows(rows, originals, media):
    if not isinstance(rows,list) or len(rows)>100:
        raise ValidationError("Use at most 100 sections.")
    result=[]; seen=set()
    for row in rows:
        if not isinstance(row,dict):
            raise ValidationError("Invalid section.")
        pk=row.get("id")
        if pk is not None:
            if type(pk) is not int or pk not in originals or pk in seen:
                raise ValidationError("Invalid or duplicate section ID.")
            seen.add(pk)
        clean={"id":pk}
        for key in FIELDS:
            value=row.get(key,"")
            if not isinstance(value,str) or len(value)>LIMITS.get(key,100):
                raise ValidationError("Invalid "+key)
            clean[key]=value
        for key,choices in (("section_type",PageSection.SectionType.values),("background",PageSection.Background.values),("image_position",PageSection.ImagePosition.values)):
            if clean[key] not in choices:
                raise ValidationError("Invalid "+key)
        url=clean["button_url"]
        if url:
            try:
                parsed=urlsplit(url)
                valid=(url.startswith("/") and not url.startswith("//") and not parsed.netloc) or url.startswith("#") or (parsed.scheme=="https" and parsed.hostname and not parsed.username and not parsed.password)
            except ValueError:
                valid=False
            if not valid or "\\" in url or any(ord(c)<32 for c in url):
                raise ValidationError("Invalid button URL.")
        image=row.get("image","")
        if not isinstance(image,str) or image not in media:
            raise ValidationError("Choose an existing CMS photograph.")
        clean["image"]=image
        raw=row.get("appearance",{})
        clean["appearance"]=appearance(raw)
        if not isinstance(raw,dict) or len(clean["appearance"])!=len(raw):
            raise ValidationError("Invalid appearance settings.")
        if any(name not in media for name in tree_images(clean["appearance"].get("tree",[]))):
            raise ValidationError("Choose existing CMS photographs for all image components.")
        if type(row.get("is_published",True)) is not bool:
            raise ValidationError("Invalid visibility.")
        clean["is_published"]=row.get("is_published",True)
        result.append(clean)
    return result

def draft_token(page):
    return hashlib.sha256(json.dumps(page.builder_draft,sort_keys=True).encode()).hexdigest()

def record_revision(page, rows, layout, user, action):
    PageRevision.objects.create(page=page, rows=rows, use_cms_layout=layout, actor=user.get_username()[:150], action=action)

def can_publish(user):
    return user.has_perm("api.publish_studio_page")

def publish_rows(page,current,rows,layout,user):
    if not can_publish(user):
        raise PermissionDenied
    record_revision(page,current,page.use_cms_layout,user,"before_publish")
    retained={r["id"] for r in rows if r["id"] is not None}
    removed={r["id"] for r in current}-retained
    if removed and not user.has_perm("api.delete_pagesection"):
        raise PermissionDenied
    page.sections.filter(pk__in=removed).update(is_published=False)
    for i,row in enumerate(rows):
        values={k:v for k,v in row.items() if k!="id"}
        values["sort_order"]=i*10
        if row["id"] is None:
            PageSection.objects.create(page=page,**values)
        else:
            page.sections.filter(pk=row["id"]).update(**values)
    page.use_cms_layout=layout
    page.builder_draft={}
    page.save(update_fields=["use_cms_layout","builder_draft","updated_at"])
    record_revision(page,snapshot(page),page.use_cms_layout,user,"published")

def permitted(request):
    return all(request.user.has_perm("api."+p) for p in ("change_sitepage","change_pagesection","add_pagesection"))

@require_http_methods(["GET","POST"])
def builder(request, page_id=None):
    if not permitted(request):
        raise PermissionDenied
    if page_id is None:
        if request.method!="GET":
            return JsonResponse({"error":"Select a page"},status=405)
        return render(request,"admin/builder_index.html",{**admin.site.each_context(request),"title":"Visual page builder","pages":SitePage.objects.all()})
    page=get_object_or_404(SitePage,pk=page_id)
    if request.method=="GET":
        rows=snapshot(page)
        media=media_library(page)
        state=page.builder_draft or {"rows":rows,"revision":revision(rows,page.use_cms_layout),"use_cms_layout":page.use_cms_layout}
        state={**state,"draft_token":draft_token(page)}
        return render(request,"admin/builder.html",{**admin.site.each_context(request),"title":"Visual page builder","page":page,"state":state,"media":media,"styles":STYLES,"types":list(PageSection.SectionType.choices),"element_schema":{"elements":ELEMENTS,"devices":DEVICES,"numeric":NUMERIC,"colors":COLORS,"choices":{**CHOICES,"font":CHOICES["font"]+font_families()}},"revisions":page.studio_revisions.all()[:50],"can_publish":can_publish(request.user),"scheduled":page.scheduled_releases.filter(status="pending").order_by("due_at")})
    try:
        if len(request.body)>2000000:
            return JsonResponse({"error":"Draft too large"},status=413)
        data=json.loads(request.body)
        if not isinstance(data,dict) or data.get("action") not in ("save","publish","discard","restore","submit_review","schedule","cancel_schedule"):
            raise ValidationError("Invalid action.")
        with transaction.atomic():
            page=SitePage.objects.select_for_update().get(pk=page_id)
            list(page.sections.select_for_update())
            current=snapshot(page)
            if data.get("draft_token")!=draft_token(page):
                return JsonResponse({"error":"Another editor changed the draft. Reload before saving."},status=409)
            if data["action"] in ("publish","schedule","cancel_schedule") and not can_publish(request.user):
                raise PermissionDenied
            if data["action"]=="cancel_schedule":
                release=get_object_or_404(ScheduledPageRelease,page=page,pk=data.get("restore_id"),status="pending")
                release.status="cancelled"
                release.save(update_fields=["status"])
                record_revision(page,current,page.use_cms_layout,request.user,"cancel_schedule")
                return JsonResponse({"ok":True,"draft_token":draft_token(page)})
            if data.get("action")=="restore":
                saved=get_object_or_404(PageRevision,page=page,pk=data.get("restore_id"))
                ids={r["id"] for r in current}
                rows=[dict(r,id=r["id"] if r["id"] in ids else None) for r in saved.rows]
                rows=validate_rows(rows,ids,{"",*media_library(page).keys()})
                page.builder_draft={"rows":rows,"revision":revision(current,page.use_cms_layout),"use_cms_layout":saved.use_cms_layout}
                page.save(update_fields=["builder_draft"])
                record_revision(page,rows,saved.use_cms_layout,request.user,"restore_draft")
                return JsonResponse({"ok":True,"draft_token":draft_token(page)})
            if data.get("action")=="discard":
                record_revision(page,current,page.use_cms_layout,request.user,"discard_draft")
                page.builder_draft={}
                page.save(update_fields=["builder_draft"])
                return JsonResponse({"ok":True,"draft_token":draft_token(page)})
            if data.get("revision")!=revision(current,page.use_cms_layout):
                return JsonResponse({"error":"Published content changed. Reload before editing."},status=409)
            rows=validate_rows(data.get("rows"),{r["id"] for r in current},{"",*media_library(page).keys()})
            if type(data.get("use_cms_layout")) is not bool:
                raise ValidationError("Invalid layout option.")
            if data["action"] in ("publish","schedule","submit_review") and data["use_cms_layout"] and not any(r["is_published"] for r in rows):
                raise ValidationError("Publish at least one visible section when CMS layout is enabled.")
            if data["action"] in ("save","submit_review","schedule"):
                page.builder_draft={"rows":rows,"revision":revision(current,page.use_cms_layout),"use_cms_layout":data["use_cms_layout"]}
                page.save(update_fields=["builder_draft"])
                if data["action"]=="submit_review":
                    record_revision(page,rows,data["use_cms_layout"],request.user,"submitted_review")
                elif data["action"]=="schedule":
                    due=parse_datetime(data.get("due_at",""))
                    if not due or timezone.is_naive(due) or not timezone.now()<due<timezone.now()+timedelta(days=365):
                        raise ValidationError("Choose a timezone-aware future date within one year.")
                    retained={r["id"] for r in rows if r["id"] is not None}
                    if {r["id"] for r in current}-retained and not request.user.has_perm("api.delete_pagesection"):
                        raise PermissionDenied
                    if page.scheduled_releases.filter(status="pending").exists():
                        raise ValidationError("Cancel the existing scheduled release first.")
                    ScheduledPageRelease.objects.create(page=page,rows=rows,use_cms_layout=data["use_cms_layout"],base_revision=revision(current,page.use_cms_layout),draft_revision=draft_token(page),actor=request.user,due_at=due)
                    record_revision(page,rows,data["use_cms_layout"],request.user,"scheduled")
            else:
                publish_rows(page,current,rows,data["use_cms_layout"],request.user)
            return JsonResponse({"ok":True,"draft_token":draft_token(page)})
    except (ValidationError,ValueError,TypeError) as exc:
        return JsonResponse({"error":str(exc)},status=400)

def media_library(page):
    result={}
    for item in GalleryItem.objects.filter(is_published=True,media_type="image").exclude(image="")[:500]:
        result[item.image.name]={"url":item.image.url,"label":item.title}
    for section in page.sections.exclude(image=""):
        result[section.image.name]={"url":section.image.url,"label":section.heading or "Existing section image"}
    return result
