import json
from django.http import JsonResponse
from django import forms
from django.contrib import admin
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from .models import WebsiteSettings, SitePage, SectionTemplate
from .layout_tree import clear_tree_images
from .builder import permitted, snapshot, revision, validate_rows, media_library

ROUTES = [("/", "Home"), ("/about", "About"), ("/services", "Services"), ("/farms", "Farm units"), ("/livestock", "Livestock"), ("/horticulture", "Horticulture"), ("/animal-feeds", "Agricultural inputs"), ("/feed-production", "Feed production"), ("/farm-management", "Farm management"), ("/veterinary-support", "Veterinary support"), ("/extension", "Farmer education"), ("/shop", "Catalogue"), ("/knowledge", "Knowledge"), ("/contact", "Contact"), ("/gallery", "Gallery"), ("/events", "Events")]
ALLOWED = dict(ROUTES)
DEFAULT_NAV = [["About","/about"],["What we do","/services"],["Farm units","/farms"],["Catalogue","/shop"],["Knowledge","/knowledge"],["Contact","/contact"]]
def clean_menu(value):
    if not isinstance(value,list) or len(value)>16:
        raise ValidationError("Choose at most 16 menu entries.")
    seen=set(); result=[]
    for item in value:
        if not isinstance(item,list) or len(item)!=2 or not all(isinstance(x,str) for x in item):
            raise ValidationError("Invalid menu entry.")
        label,path=item
        if path not in ALLOWED or path in seen or not label.strip() or len(label)>60:
            raise ValidationError("Use distinct public routes and labels of 1–60 characters.")
        seen.add(path); result.append([label.strip(),path])
    return result

def public_components(raw):
    if not isinstance(raw,dict) or not raw:
        return {}
    try:
        menu=clean_menu(raw.get("menu",[]))
        footer=clean_menu(raw.get("footer_menu",[]))
    except ValidationError:
        return {}
    header=raw.get("header")
    footer_style=raw.get("footer")
    if header not in ("classic","centered","compact") or footer_style not in ("classic","compact","light"):
        return {}
    return {"menu":menu,"footer_menu":footer,"header":header,"footer":footer_style}

class GlobalForm(forms.Form):
    header=forms.ChoiceField(choices=[(x,x.title()) for x in ("classic","centered","compact")])
    footer=forms.ChoiceField(choices=[(x,x.title()) for x in ("classic","compact","light")])
    menu=forms.CharField(widget=forms.Textarea,help_text="One Label | /route per line, in display order.",required=False,max_length=2000)
    footer_menu=forms.CharField(widget=forms.Textarea,required=False,max_length=2000)
    def clean_menu(self):
        return self.parse_menu("menu")
    def clean_footer_menu(self):
        return self.parse_menu("footer_menu")
    def parse_menu(self,key):
        return clean_menu([ [part.strip() for part in line.split("|")] for line in self.cleaned_data[key].splitlines() if line.strip()])

@require_http_methods(["GET","POST"])
def globals_editor(request):
    if not request.user.has_perm("api.change_websitesettings"):
        raise PermissionDenied
    record=WebsiteSettings.objects.filter(pk=1).first()
    value=public_components(record.global_components if record else {})
    nav=[*DEFAULT_NAV]
    if record and record.show_gallery_nav:
        nav.append(["Gallery","/gallery"])
    if record and record.show_events_nav:
        nav.append(["Events","/events"])
    initial={**(value or {"header":"classic","footer":"classic","menu":nav,"footer_menu":[*DEFAULT_NAV,["Gallery","/gallery"],["Training enquiries","/events"]]})}
    for key in ("menu","footer_menu"):
        initial[key]="\n".join(" | ".join(item) for item in initial[key])
    form=GlobalForm(request.POST if request.method=="POST" else None,initial=initial)
    if request.method=="POST":
        reset=request.POST.get("action")=="reset"
        if reset or form.is_valid():
            with transaction.atomic():
                record,_=WebsiteSettings.objects.select_for_update().get_or_create(pk=1)
                record.global_components={} if reset else form.cleaned_data
                record.save(update_fields=["global_components","updated_at"])
            return redirect("ellfarm_globals")
    return render(request,"admin/global_components.html",{**admin.site.each_context(request),"title":"Global components","form":form,"routes":ROUTES})

def preset(kind,heading,body="",bullets="",background="white"):
    return dict(id=None,section_type=kind,eyebrow="",heading=heading,body=body,bullets=bullets,image="",image_position="left",button_label="",button_url="",background=background,appearance={},is_published=True)
PRESETS={
    "editorial": [preset("centered","Introduce your enterprise","Add your introduction here."),preset("feature_list","Our focus",bullets="Add your key points",background="light")],
    "services": [preset("cards","Our services",bullets="Service | Description"),preset("cta","Get in touch",background="dark")],
    "story": [preset("image_text","Our story"),preset("callout","Our approach",background="light")],
}
def design_pack(heading,description,palette,font):
    primary,accent,background=palette
    hero=preset("centered",heading,description,background="light")
    hero["appearance"]={"tree":[
        {"id":"intro","kind":"container","styles":{"desktop":{"direction":"column","padding":48,"background":background,"gap":24},"mobile":{"padding":16}},"children":[
            {"id":"title","kind":"heading","text":heading,"styles":{"desktop":{"font":font,"fontSize":48,"color":primary},"mobile":{"fontSize":28}}},
            {"id":"description","kind":"body","text":description,"styles":{"desktop":{"fontSize":18,"color":primary}}},
            {"id":"action","kind":"button","text":"Explore our services","url":"/services","styles":{"desktop":{"background":primary,"color":"#ffffff","radius":8,"padding":16,"hoverBackground":accent}}}
        ]}
    ]}
    return [hero,preset("cards","What we offer",bullets="Our services | Discover our expertise\nOur farms | Explore our enterprises\nOur people | Meet our team"),preset("cta","Let's grow together",background="dark")]

PRESETS.update({
    "modern-agriculture":design_pack("Growing a better tomorrow","Integrated agriculture and practical solutions.",("#173e29","#578344","#e8f0e5"),"Manrope"),
    "organic-premium":design_pack("Rooted in nature","Discover agriculture with care and purpose.",("#34432b","#786331","#f4efe4"),"Lora"),
    "agritech-innovation":design_pack("Innovation in every field","Modern agricultural expertise and technology.",("#133c38","#286f60","#e6f1ef"),"Inter"),
    "minimalist":design_pack("Agriculture, simplified","Explore our work and our commitment.",("#24362b","#536d58","#f6f7f3"),"DM Sans"),
    "african-heritage":design_pack("Rooted in our communities","Growing local enterprise and opportunity.",("#523726","#8b5638","#f6e8d6"),"Cormorant Garamond"),
    "corporate-enterprise":design_pack("Building agricultural value","Professional services for sustainable growth.",("#163a32","#356652","#edf2f0"),"Montserrat"),
})

@require_http_methods(["GET","POST"])
def templates_editor(request):
    if not permitted(request) or not request.user.has_perm("api.view_sectiontemplate"):
        raise PermissionDenied
    error=""
    if request.method=="GET" and request.GET.get("export"):
        item=get_object_or_404(SectionTemplate,pk=request.GET["export"])
        response=JsonResponse({"format":"ellfarm-template","version":1,"name":item.name,"rows":validate_rows(item.rows,set(),{""})})
        response["Content-Disposition"]="attachment; filename=ellfarm-template.json"
        return response
    if request.method=="POST" and request.POST.get("action")=="import":
        if not request.user.has_perm("api.add_sectiontemplate"):
            raise PermissionDenied
        try:
            upload=request.FILES.get("template_file")
            if not upload or upload.size>1000000:
                raise ValidationError("Choose a native JSON template under 1 MB.")
            data=json.loads(upload.read().decode("utf-8"))
            if not isinstance(data,dict) or data.get("format")!="ellfarm-template" or type(data.get("version")) is not int or data["version"]!=1:
                raise ValidationError("Unsupported template format.")
            name=data.get("name")
            if not isinstance(name,str) or not name.strip() or len(name)>120:
                raise ValidationError("Invalid template name.")
            rows=validate_rows(data.get("rows"),set(),{""})
            if not rows:
                raise ValidationError("Template must contain sections.")
            item,created=SectionTemplate.objects.get_or_create(name=name.strip(),defaults={"rows":rows})
            if not created:
                raise ValidationError("A template with this name already exists.")
            return redirect("ellfarm_templates")
        except (ValidationError,ValueError,TypeError,RecursionError) as exc:
            error=str(exc)
    elif request.method=="POST":
        action=request.POST.get("action")
        try:
            with transaction.atomic():
                page=get_object_or_404(SitePage.objects.select_for_update(),pk=request.POST.get("page"))
                current=snapshot(page)
                token=revision(current,page.use_cms_layout)
                if action=="capture":
                    if not request.user.has_perm("api.add_sectiontemplate"):
                        raise PermissionDenied
                    name=request.POST.get("name","").strip()
                    if not name or len(name)>120 or SectionTemplate.objects.filter(name=name).exists():
                        raise ValidationError("Use a unique template name of 1–120 characters.")
                    # Reusable snapshots intentionally omit image references: media is selected on the destination page.
                    rows=[dict(row,id=None,image="") for row in current if row["is_published"]]
                    for row in rows:
                        if "tree" in row["appearance"]:
                            row["appearance"]["tree"]=clear_tree_images(row["appearance"]["tree"])
                    rows=validate_rows(rows,set(),{""})
                    if not rows:
                        raise ValidationError("Choose a page with published sections.")
                    SectionTemplate.objects.create(name=name,rows=rows)
                elif action=="apply":
                    draft=page.builder_draft or {"rows":current,"revision":token,"use_cms_layout":page.use_cms_layout}
                    if draft["revision"]!=token:
                        raise ValidationError("The draft is stale; resolve it in the builder first.")
                    key=request.POST.get("template","")
                    if key.startswith("saved:"):
                        rows=get_object_or_404(SectionTemplate,pk=key[6:]).rows
                    elif key in PRESETS:
                        rows=PRESETS[key]
                    else:
                        raise ValidationError("Unknown template.")
                    new_rows=validate_rows(rows,set(),{""})
                    combined=validate_rows(draft["rows"]+new_rows,{r["id"] for r in current},{"",*media_library(page)})
                    page.builder_draft={"rows":combined,"revision":token,"use_cms_layout":draft["use_cms_layout"]}
                    page.save(update_fields=["builder_draft"])
                    return redirect("ellfarm_builder_page",page_id=page.pk)
                else:
                    raise ValidationError("Unknown action.")
            return redirect("ellfarm_templates")
        except (ValidationError,ValueError,TypeError) as exc:
            error=str(exc)
    return render(request,"admin/section_templates.html",{**admin.site.each_context(request),"title":"Template library","pages":SitePage.objects.all(),"presets":PRESETS.keys(),"design_previews":[{"key":key,"heading":rows[0]["heading"],"description":rows[0]["body"],"background":rows[0]["appearance"]["tree"][0]["styles"]["desktop"]["background"],"font":rows[0]["appearance"]["tree"][0]["children"][0]["styles"]["desktop"]["font"],"color":rows[0]["appearance"]["tree"][0]["children"][0]["styles"]["desktop"]["color"]} for key,rows in PRESETS.items() if "tree" in rows[0]["appearance"]],"templates":SectionTemplate.objects.all(),"error":error})
