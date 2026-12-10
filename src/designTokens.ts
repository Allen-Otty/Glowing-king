export const designChoices={"heading_font":["Playfair Display","DM Sans","Georgia","Arial","Verdana"],"body_font":["DM Sans","Arial","Georgia","Verdana","Playfair Display"],"theme":["classic","modern","editorial","compact"],"heading_weight":[400,500,600,700],"body_size":[14,16,18,20],"section_spacing":[48,64,80,105,128],"mobile_spacing":[32,48,68,80],"content_width":[960,1120,1280,1440],"card_columns":[2,3,4],"corner_radius":[0,4,8,12,20,28],"line_height":[1.4,1.6,1.8]} as const
export const designDefaults={"heading_font":"Playfair Display","body_font":"DM Sans","theme":"classic","heading_weight":500,"body_size":16,"section_spacing":105,"mobile_spacing":68,"content_width":1120,"card_columns":3,"corner_radius":0,"line_height":1.6} as const
export function normalizeDesign(raw:unknown){
 const input=raw&&typeof raw==='object'?raw as Record<string,unknown>:{}
 return Object.fromEntries(Object.entries(designChoices).map(([key,options])=>[key,(options as readonly unknown[]).includes(input[key])?input[key]:designDefaults[key as keyof typeof designDefaults]])) as Record<keyof typeof designDefaults,string|number>
}
export function designVariables(raw:unknown){
 const d=normalizeDesign(raw)
 return {'--studio-heading-font':String(d.heading_font)+', serif','--studio-body-font':String(d.body_font)+', sans-serif','--studio-heading-weight':String(d.heading_weight),'--studio-body-size':d.body_size+'px','--studio-section-spacing':d.section_spacing+'px','--studio-mobile-spacing':d.mobile_spacing+'px','--studio-content-width':d.content_width+'px','--studio-card-columns':String(d.card_columns),'--studio-radius':d.corner_radius+'px','--studio-line-height':String(d.line_height)}
}
