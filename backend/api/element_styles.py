"""Bounded element design tokens shared by snapshots, drafts and releases."""
import re
from django.core.exceptions import ValidationError

ELEMENTS=("container","heading","body","eyebrow","image","button","columns")
DEVICES=("desktop","tablet","mobile")
NUMERIC={"width":(1,1200),"height":(1,800),"padding":(0,120),"margin":(0,120),"radius":(0,100),"border":(0,12),"fontSize":(10,96),"gap":(0,100),"weight":(100,900)}
COLORS=("color","background","borderColor","hoverColor","hoverBackground")
CHOICES={"align":["left","center","right"],"fit":["cover","contain"],"font":["Arial","Georgia","Verdana","DM Sans","Playfair Display"],"direction":["row","column"]}

CHOICES["font"].extend(["Inter","Poppins","Montserrat","Manrope","Lora","Roboto","Open Sans","Nunito","Lato","Work Sans","Oswald","Raleway","Libre Baskerville","Cormorant Garamond"])

def element_styles(raw):
    if not isinstance(raw,dict):
        raise ValidationError("Invalid element styles.")
    result={}
    for element,devices in raw.items():
        if element not in ELEMENTS or not isinstance(devices,dict):
            raise ValidationError("Invalid element.")
        result[element]={}
        for device,values in devices.items():
            if device not in DEVICES or not isinstance(values,dict):
                raise ValidationError("Invalid breakpoint.")
            clean={}
            for key,value in values.items():
                if key in NUMERIC:
                    low,high=NUMERIC[key]
                    valid=type(value) is int and low<=value<=high
                elif key in COLORS:
                    valid=isinstance(value,str) and bool(re.fullmatch(r"#[0-9a-fA-F]{6}",value))
                elif key in CHOICES:
                    valid=isinstance(value,str) and (value in CHOICES[key] or (key=="font" and bool(re.fullmatch(r"Custom [A-Za-z0-9 ]{1,50}",value))))
                else:
                    valid=False
                if not valid:
                    raise ValidationError("Invalid element property: "+key)
                clean[key]=value
            result[element][device]=clean
    return result
