const routes=new Set(['/','/about','/services','/farms','/livestock','/horticulture','/animal-feeds','/feed-production','/farm-management','/veterinary-support','/extension','/shop','/knowledge','/contact','/gallery','/events'])
function menu(raw:unknown):[string,string][]|undefined{
 if(!Array.isArray(raw)||raw.length>16)return undefined
 const seen=new Set<string>();const result:[string,string][]=[]
 for(const item of raw){
  if(!Array.isArray(item)||item.length!==2||typeof item[0]!=='string'||typeof item[1]!=='string'||!item[0].trim()||item[0].length>60||!routes.has(item[1])||seen.has(item[1]))return undefined
  seen.add(item[1]);result.push([item[0].trim(),item[1]])
 }
 return result
}
export function normalizeComponents(raw:unknown){
 if(!raw||typeof raw!=='object')return undefined
 const r=raw as Record<string,unknown>,nav=menu(r.menu),footer=menu(r.footer_menu)
 if(!nav||!footer||typeof r.header!=='string'||typeof r.footer!=='string'||!['classic','centered','compact'].includes(r.header)||!['classic','compact','light'].includes(r.footer))return undefined
 return {menu:nav,footer_menu:footer,header:r.header,footer:r.footer}
}
