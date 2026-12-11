"""Small, persistent, licensed WOFF2 library; no uploaded HTML, SVG or CSS."""
import hashlib
import io
import re
import struct
from django.contrib import admin
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction, IntegrityError
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from fontTools.ttLib import TTFont
from .models import StudioFont, WebsiteSettings

MAX_BYTES=524288
MAX_FONTS=20
def font_bytes(upload):
    if not upload or upload.size>MAX_BYTES or not upload.name.lower().endswith(".woff2"):
        raise ValidationError("Choose a WOFF2 font of at most 512 KB.")
    raw=upload.read(MAX_BYTES+1)
    if len(raw)<48 or raw[:4]!=b"wOF2" or struct.unpack_from(">I",raw,8)[0]!=len(raw) or struct.unpack_from(">I",raw,16)[0]>8*1024*1024:
        raise ValidationError("Invalid WOFF2 container.")
    try:
        with TTFont(io.BytesIO(raw),lazy=False) as font:
            if not {"head","maxp","cmap","name"}.issubset(font.keys()) or "SVG " in font or "fvar" in font:
                raise ValueError("Unsupported font")
            for key in font.keys():
                if key!="GlyphOrder":
                    font[key]
            if not font.getBestCmap() or font["maxp"].numGlyphs>12000:
                raise ValueError("Invalid glyph table")
    except Exception as exc:
        raise ValidationError("Unsupported or malformed WOFF2 font.") from exc
    return raw

def font_families():
    return list(StudioFont.objects.order_by("family").values_list("family",flat=True))

def font_css(request):
    lines=[]
    for item in StudioFont.objects.order_by("family").values("family","digest","weight"):
        if re.fullmatch(r"Custom [A-Za-z0-9 ]{1,50}",item["family"]) and re.fullmatch(r"[0-9a-f]{64}",item["digest"]) and item["weight"] in (400,500,600,700):
            url=request.build_absolute_uri("/api/v1/fonts/"+item["digest"]+".woff2")
            lines.append('@font-face{font-family:"'+item["family"]+'";src:url("'+url+'") format("woff2");font-weight:'+str(item["weight"])+';font-display:swap;}')
    response=HttpResponse("\n".join(lines),content_type="text/css; charset=utf-8")
    response["Cache-Control"]="no-cache"
    response["X-Content-Type-Options"]="nosniff"
    return response

@require_http_methods(["GET","HEAD"])
def font_file(request,digest):
    if not re.fullmatch(r"[0-9a-f]{64}",digest):
        from django.http import Http404
        raise Http404
    item=get_object_or_404(StudioFont,digest=digest)
    response=HttpResponse(bytes(item.data),content_type="font/woff2")
    response["Cache-Control"]="public, max-age=31536000, immutable"
    response["X-Content-Type-Options"]="nosniff"
    response["Access-Control-Allow-Origin"]="*"
    return response

@require_http_methods(["GET","POST"])
def font_manager(request):
    if not request.user.has_perm("api.change_websitesettings"):
        raise PermissionDenied
    error=""
    if request.method=="POST":
        try:
            name=request.POST.get("family","").strip()
            if not re.fullmatch(r"[A-Za-z0-9 ]{1,50}",name) or request.POST.get("licensed")!="yes":
                raise ValidationError("Enter a font name and confirm web embedding rights.")
            weight=int(request.POST.get("weight","400"))
            if weight not in (400,500,600,700):
                raise ValidationError("Choose a supported font weight.")
            raw=font_bytes(request.FILES.get("font"))
            with transaction.atomic():
                WebsiteSettings.objects.select_for_update().get_or_create(pk=1)
                if StudioFont.objects.count()>=MAX_FONTS:
                    raise ValidationError("The custom font library is full.")
                StudioFont.objects.create(family="Custom "+name,digest=hashlib.sha256(raw).hexdigest(),data=raw,weight=weight)
            return redirect("ellfarm_fonts")
        except (ValidationError,ValueError,IntegrityError) as exc:
            error="Duplicate font or invalid upload." if isinstance(exc,IntegrityError) else str(exc)
    return render(request,"admin/studio_fonts.html",{**admin.site.each_context(request),"title":"Font manager","fonts":StudioFont.objects.defer("data").order_by("family"),"error":error})
