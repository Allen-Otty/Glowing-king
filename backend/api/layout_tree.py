"""Validated nested layout trees. Images refer to the owning section's CMS image."""
import re
from urllib.parse import urlsplit
from django.core.exceptions import ValidationError
from .element_styles import element_styles

KINDS=("container","heading","body","image","button","divider")
def safe_url(value):
    if not isinstance(value,str) or len(value)>500 or "\\" in value or any(ord(c)<32 for c in value):
        return False
    try:
        p=urlsplit(value)
        return not value or value.startswith("#") or (value.startswith("/") and not value.startswith("//") and not p.netloc) or (p.scheme=="https" and bool(p.hostname) and not p.username and not p.password)
    except ValueError:
        return False

def validate_tree(raw):
    seen=set()
    def walk(items,depth):
        if not isinstance(items,list) or depth>6:
            raise ValidationError("Invalid layout nesting (maximum 6 levels).")
        result=[]
        for item in items:
            if not isinstance(item,dict) or set(item)-{"id","kind","text","url","styles","children","image"}:
                raise ValidationError("Invalid component.")
            key=item.get("id")
            kind=item.get("kind")
            if not isinstance(key,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",key) or key in seen or len(seen)>=80 or kind not in KINDS:
                raise ValidationError("Invalid or duplicate component; maximum 80 per section.")
            seen.add(key)
            value=item.get("text","")
            url=item.get("url","")
            if not isinstance(value,str) or len(value)>4000 or not safe_url(url) or (kind!="button" and url):
                raise ValidationError("Invalid component content.")
            children=item.get("children",[])
            if not isinstance(children,list) or (kind!="container" and children!=[]):
                raise ValidationError("Only containers can have children.")
            styles=element_styles({"container":item.get("styles",{})})["container"]
            image=item.get("image","")
            if not isinstance(image,str) or len(image)>500 or (kind!="image" and image):
                raise ValidationError("Invalid component image.")
            result.append({"id":key,"kind":kind,"text":value,"url":url,"styles":styles,"children":walk(children,depth+1) if children else [],**({"image":image} if "image" in item else {})})
        return result
    return walk(raw,1)


def tree_images(items):
    for item in items:
        if item.get("image"):
            yield item["image"]
        yield from tree_images(item.get("children",[]))

def clear_tree_images(items):
    return [{**item,**({"image":""} if "image" in item else {}),"children":clear_tree_images(item.get("children",[]))} for item in items]
