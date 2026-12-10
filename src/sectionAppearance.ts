import type {CSSProperties} from 'react'
const allowed={font:['inherit','Georgia','Arial','Verdana','DM Sans','Playfair Display'],size:[0,24,32,40,48,56],align:['inherit','left','center','right'],spacing:[0,24,48,72,96],radius:[0,8,16,24],columns:[0,2,3,4]} as const
export function sectionStyle(raw:unknown):CSSProperties{
 const input=raw&&typeof raw==='object'?raw as Record<string,unknown>:{}
 const result:Record<string,string>={}
 for(const [key,values] of Object.entries(allowed)){
  const value=input[key]
  if(!(values as readonly unknown[]).includes(value)||value==='inherit'||(value===0&&key!=='radius'))continue
  result['--block-'+key]=String(value)+(['size','spacing','radius'].includes(key)?'px':'')
 }
 return result as CSSProperties
}
