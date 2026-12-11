from django import forms
from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.utils.cache import add_never_cache_headers
from .models import WebsiteSettings
from .studio_fonts import font_families

CHOICES = {"heading_font":["Playfair Display","DM Sans","Georgia","Arial","Verdana"],"body_font":["DM Sans","Arial","Georgia","Verdana","Playfair Display"],"theme":["classic","modern","editorial","compact"],"heading_weight":[400,500,600,700],"body_size":[14,16,18,20],"section_spacing":[48,64,80,105,128],"mobile_spacing":[32,48,68,80],"content_width":[960,1120,1280,1440],"card_columns":[2,3,4],"corner_radius":[0,4,8,12,20,28],"line_height":[1.4,1.6,1.8]}
for key in ("heading_font","body_font"):
    CHOICES[key].extend(["Inter","Poppins","Montserrat","Manrope","Lora","Roboto","Open Sans","Nunito","Lato","Work Sans","Oswald","Raleway","Libre Baskerville","Cormorant Garamond"])
DEFAULTS = {"heading_font":"Playfair Display","body_font":"DM Sans","theme":"classic","heading_weight":500,"body_size":16,"section_spacing":105,"mobile_spacing":68,"content_width":1120,"card_columns":3,"corner_radius":0,"line_height":1.6}
BLOCK_TYPES = ("text", "image_text", "feature_list", "callout", "cta", "cards", "accordion", "centered")
MODULES = (("WhatsApp Business", "Website settings"), ("Catalogue", "Products"), ("Events", "Events"), ("Knowledge Centre", "Articles"), ("Media library", "Gallery items"))

class DesignForm(forms.Form):
    for key, options in CHOICES.items():
        locals()[key] = forms.TypedChoiceField(choices=[(value, str(value)) for value in options], coerce=type(DEFAULTS[key]), initial=DEFAULTS[key])
    del key, options

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        custom=font_families()
        for key in ('heading_font','body_font'):
            self.fields[key].choices=[(v,v) for v in CHOICES[key]+custom]

def design_values(record):
    stored = record.design_tokens if record and isinstance(record.design_tokens, dict) else {}
    custom=font_families()
    return {key: stored.get(key) if type(stored.get(key)) is type(DEFAULTS[key]) and stored.get(key) in (options+custom if key in ("heading_font","body_font") else options) else DEFAULTS[key] for key, options in CHOICES.items()}

@require_http_methods(["GET"])
def public_design(request):
    response = JsonResponse(design_values(WebsiteSettings.objects.filter(pk=1).first()))
    add_never_cache_headers(response)
    return response

@csrf_protect
@require_http_methods(["GET", "POST"])
def studio(request):
    if not request.user.has_perm("api.change_websitesettings"):
        raise PermissionDenied
    record = WebsiteSettings.objects.filter(pk=1).first()
    form = DesignForm(request.POST if request.method == "POST" else None, initial=design_values(record))
    if request.method == "POST" and request.POST.get("action") == "reset":
        with transaction.atomic():
            record, _ = WebsiteSettings.objects.select_for_update().get_or_create(pk=1)
            record.design_tokens = {}
            record.save(update_fields=["design_tokens", "updated_at"])
        return redirect("ellfarm_studio")
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            record, _ = WebsiteSettings.objects.select_for_update().get_or_create(pk=1)
            record.design_tokens = form.cleaned_data
            record.save(update_fields=["design_tokens", "updated_at"])
        return redirect("ellfarm_studio")
    context = {**admin.site.each_context(request), "title": "Ellfarm Studio", "form": form, "modules": MODULES, "block_types": BLOCK_TYPES}
    response = render(request, "admin/studio.html", context)
    add_never_cache_headers(response)
    return response
