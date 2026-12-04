import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { products } from './data'
import { normalizeWhatsAppShareUrl } from './whatsapp'

type WebsitePhoto = {url:string;alt:string}
export type CatalogueProduct = {id:number;name:string;category:string;pack:string;price:string;regularPrice?:string;salePrice?:string;sku?:string;availability:'in_stock'|'on_request'|'out_of_stock';whatsappProductUrl?:string;image?:string;featured?:boolean;fallback?:boolean}
export type GalleryPhoto={id:number;title:string;category:string;url:string;alt:string}
type SiteData={gallery:GalleryPhoto[];galleryState:'static'|'loading'|'ready'|'error';photos:Record<string,WebsitePhoto>;catalogue:CatalogueProduct[];catalogueState:'static'|'loading'|'ready'|'error';whatsappCatalogueUrl?:string}
const staticCatalogue=products.map(({id,name,category,pack,price})=>({id,name,category,pack,price,availability:'on_request' as const,fallback:true}))
const base=(()=>{try {const url=new URL(import.meta.env.VITE_API_URL || '');if(url.username||url.password||url.search||url.hash)return '';if(url.protocol==='https:'||(import.meta.env.DEV&&url.protocol==='http:'&&['localhost','127.0.0.1'].includes(url.hostname)))return url.href.replace(/\/$/,'')}catch{}return ''})()
const whatsappCatalogueUrl=normalizeWhatsAppShareUrl(import.meta.env.VITE_WHATSAPP_CATALOG_URL)\nconst Context=createContext<SiteData>({gallery:[],galleryState:'static',photos:{},catalogue:staticCatalogue,catalogueState:'static',whatsappCatalogueUrl})
async function getJson(url:string,signal:AbortSignal){
 const response=await fetch(url,{signal,credentials:'omit',headers:{Accept:'application/json'}})
 if(!response.ok)throw Error('Website data unavailable')
 return response.json()
}
function safeUrl(value:unknown):string|undefined{
 if(typeof value!=='string'||!value.trim())return
 try {const u=new URL(value,base+'/');if(!u.username&&!u.password&&(u.protocol==='https:'||(import.meta.env.DEV&&u.protocol==='http:'&&['localhost','127.0.0.1'].includes(u.hostname))))return u.href}catch{}
}
export function SiteDataProvider({children}:{children:ReactNode}){
 const [gallery,setGallery]=useState<GalleryPhoto[]>([])
 const [galleryState,setGalleryState]=useState<SiteData['galleryState']>(base?'loading':'static')
 const [photos,setPhotos]=useState<Record<string,WebsitePhoto>>({})
 const [catalogue,setCatalogue]=useState<CatalogueProduct[]>(base?[]:staticCatalogue)
 const [catalogueState,setState]=useState<SiteData['catalogueState']>(base?'loading':'static')
 useEffect(()=>{
  if(!base)return
  const controller=new AbortController()
  getJson(base+'/website-media/',controller.signal).then(raw=>{
   const result:Record<string,WebsitePhoto>={}
   for(const [slot,entry] of Object.entries(raw as Record<string,WebsitePhoto>)){
    const url=safeUrl(entry?.url);if(url&&typeof entry.alt==='string')result[slot]={url,alt:entry.alt}
   }
   setPhotos(result)
  }).catch(()=>{})
  ;(async()=>{
   let next:string|null=base+'/gallery/'
   const rows:GalleryPhoto[]=[]
   let pages=0
   while(next){
    const candidate=new URL(next,base+'/')
    if(candidate.origin!==new URL(base).origin||candidate.pathname!==new URL(base+'/gallery/').pathname||++pages>50)throw Error('Unexpected gallery pagination')
    const data=await getJson(candidate.href,controller.signal)
    if(!Array.isArray(data.results))throw Error('Invalid gallery')
    for(const p of data.results){const url=safeUrl(p.image);if(p.media_type==='image'&&url)rows.push({id:p.id,title:p.title,category:p.category.includes(':')?'Farm and services':p.category||'Gallery',url,alt:p.alt_text||p.title})}
    next=data.next
   }
   setGallery(rows);setGalleryState('ready')
  })().catch(()=>{if(!controller.signal.aborted)setGalleryState('error')})
  ;(async()=>{
   let next:string|null=base+'/products/'
   const rows:CatalogueProduct[]=[]
   let pages=0
   while(next){
    const candidate=new URL(next,base+'/')
    if(candidate.origin!==new URL(base).origin||candidate.pathname!==new URL(base+'/products/').pathname||++pages>50)throw Error('Unexpected catalogue pagination')
    const data=await getJson(candidate.href,controller.signal)
    if(!Array.isArray(data.results))throw Error('Invalid catalogue')
    for(const p of data.results){rows.push({id:p.id,name:p.name,category:p.category.name,pack:p.pack_size||p.summary||'Availability on request',price:p.sale_price!==null&&p.sale_price!==undefined?'KES '+p.sale_price:(p.price!==null&&p.price!==undefined?'KES '+p.price:(p.regular_price!==null&&p.regular_price!==undefined?'KES '+p.regular_price:(p.price_label||'Request price'))),regularPrice:p.regular_price!==null&&p.regular_price!==undefined?'KES '+p.regular_price:undefined,salePrice:p.sale_price!==null&&p.sale_price!==undefined?'KES '+p.sale_price:undefined,sku:typeof p.sku==='string'?p.sku:undefined,availability:['in_stock','on_request','out_of_stock'].includes(p.availability)?p.availability:'on_request',whatsappProductUrl:normalizeWhatsAppShareUrl(p.whatsapp_product_url),image:safeUrl(p.image),featured:p.is_featured})}
    next=data.next
   }
   setCatalogue(rows);setState('ready')
  })().catch(()=>{if(!controller.signal.aborted)setState('error')})
  return ()=>controller.abort()
 },[])
 return <Context.Provider value={{photos,catalogue,catalogueState,gallery,galleryState,whatsappCatalogueUrl}}>{children}</Context.Provider>
}
export const useSiteData=()=>useContext(Context)
export function SitePhoto({slot,className='',image,alt}:{slot?:string;className?:string;image?:string;alt:string}){
 const {photos}=useSiteData()
 const selected=slot?photos[slot]:undefined
 const url=image||selected?.url
 const [broken,setBroken]=useState<string>()
 return <div className={'site-photo '+className}>{url&&broken!==url?<img src={url} alt={image?alt:(selected?.alt||alt)} loading="lazy" onError={()=>setBroken(url)}/>:<span className="photo-unavailable">Photo coming soon</span>}</div>
}
