import { normalizeComponents } from './globalComponents'
import { normalizeDesign } from './designTokens'
import { useLocation } from 'react-router-dom'
import { ResponsiveImage } from './ResponsiveImage'
import { cardWidths, cardSizes, contentWidths, contentSizes } from './imageDelivery'
import { readPublicJson, clearPublicCache, resourcesForPath } from './publicContent'
import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { products } from './data'
import { normalizeWhatsAppShareUrl, normalizeWhatsAppNumber, ELFARM_WHATSAPP_NUMBER, DEFAULT_WHATSAPP_CATALOGUE_URL } from './whatsapp'

type WebsitePhoto = {url:string;alt:string}
export type CmsPageSection = {appearance?:unknown;id:number;sectionType:'text'|'image_text'|'feature_list'|'callout'|'cta'|'cards'|'accordion'|'centered';eyebrow:string;heading:string;body:string;bullets:string;image?:string;imagePosition:'left'|'right';buttonLabel:string;buttonUrl:string;background:'white'|'light'|'dark';sortOrder:number}
export type CmsPage = {slug:string;name:string;heroTag:string;title:string;description:string;heroImage?:string;heroStyle:'static'|'parallax'|'panorama'|'slideshow';heroAlignment:'left'|'center'|'right';heroHeight:'standard'|'compact'|'full';primaryButtonLabel:string;primaryButtonUrl:string;secondaryButtonLabel:string;secondaryButtonUrl:string;seoTitle:string;seoDescription:string;useCmsLayout:boolean;sections:CmsPageSection[]}
export type CatalogueProduct = {id:number;name:string;category:string;pack:string;price:string;regularPrice?:string;salePrice?:string;sku?:string;availability:'in_stock'|'on_request'|'out_of_stock';whatsappProductUrl?:string;image?:string;featured?:boolean;fallback?:boolean}
export type GalleryPhoto={id:number;title:string;category:string;url:string;alt:string}
export type FarmRecord={slug:string;name:string;type:string;description:string;topics:string[];image?:string}
export type ArticleRecord={slug:string;title:string;category:string;summary:string;body:string;image?:string}
export type EventRecord={id:number;slug:string;title:string;description:string;venue:string;startsAt:string;endsAt:string|null;registrationOpen:boolean}
type ReadState='static'|'loading'|'ready'|'error'
export type WebsiteSettings = {
 global_components?:ReturnType<typeof normalizeComponents>;
 design_tokens?:unknown;
 business_name:string;tagline:string;logo?:string;dark_logo?:string;favicon?:string;social_image?:string;
 whatsapp_number:string;secondary_phone:string;catalogue_url:string;whatsapp_message:string;
 whatsapp_contact:boolean;whatsapp_catalogue:boolean;floating_whatsapp:boolean;
 email:string;address:string;maps_url:string;opening_hours:string;facebook:string;instagram:string;tiktok:string;linkedin:string;youtube:string;
 primary_color:string;secondary_color:string;accent_color:string;background_color:string;seo_title:string;seo_description:string;footer_text:string;show_gallery_nav:boolean;show_events_nav:boolean
}
export const defaultWebsiteSettings:WebsiteSettings={
 business_name:'Ellfarm Agri-Ventures',tagline:'Farm · Innovation · Sustainability',whatsapp_number:ELFARM_WHATSAPP_NUMBER,secondary_phone:'',catalogue_url:'',whatsapp_message:'Hello Ellfarm Agri-Ventures, I would like to make an enquiry.',whatsapp_contact:true,whatsapp_catalogue:true,floating_whatsapp:true,email:'elfarmagroventures@gmail.com',address:'Mwibona Ward, Luanda Township, Vihiga County, Kenya',maps_url:'',opening_hours:'',facebook:'',instagram:'',tiktok:'',linkedin:'',youtube:'',primary_color:'#173e29',secondary_color:'#578344',accent_color:'#dfc478',background_color:'#f3f2e9',seo_title:'Ellfarm Agri-Ventures | Integrated Agriculture Kenya',seo_description:'Integrated agriculture, consultancy and practical farmer education in Vihiga County, Kenya.',footer_text:'Growing with farmers.',show_gallery_nav:false,show_events_nav:false
}
type SiteData={settings:WebsiteSettings;settingsState:ReadState;pagesState:ReadState;farms:FarmRecord[];farmsState:ReadState;articles:ArticleRecord[];articlesState:ReadState;events:EventRecord[];eventsState:ReadState;refresh:()=>void;gallery:GalleryPhoto[];galleryState:'static'|'loading'|'ready'|'error';photos:Record<string,WebsitePhoto>;catalogue:CatalogueProduct[];catalogueState:'static'|'loading'|'ready'|'error';whatsappCatalogueUrl?:string;pages:Record<string,CmsPage>}
const staticCatalogue=products.map(({id,name,category,pack,price})=>({id,name,category,pack,price,availability:'on_request' as const,fallback:true}))
const backendOrigin='https://glowing-king.onrender.com'
const base=(()=>{if(import.meta.env.PROD)return new URL('/cms-api',window.location.origin).href;try {const url=new URL(import.meta.env.VITE_API_URL || '');if(url.username||url.password||url.search||url.hash)return '';if(url.protocol==='https:'||(import.meta.env.DEV&&url.protocol==='http:'&&['localhost','127.0.0.1'].includes(url.hostname)))return url.href.replace(/\/$/,'')}catch{}return ''})()
function pageUrl(next:string,resource:string){
 const expected=new URL(base+'/'+resource+'/')
 const candidate=new URL(next,expected)
 if(candidate.username||candidate.password||candidate.hash)throw Error('Invalid CMS pagination')
 if(candidate.origin===expected.origin&&candidate.pathname===expected.pathname)return candidate
 if(import.meta.env.PROD&&candidate.origin===backendOrigin&&candidate.pathname==='/api/v1/'+resource+'/'){expected.search=candidate.search;return expected}
 throw Error('Unexpected '+resource+' pagination')
}
async function readCollection(resource:string,signal:AbortSignal){
 let next:string|null=base+'/'+resource+'/'
 const rows:any[]=[]
 const visited=new Set<string>()
 while(next){
  const candidate=pageUrl(next,resource)
  if(visited.has(candidate.href)||visited.size>=50)throw Error('Invalid pagination loop')
  visited.add(candidate.href)
  const data=await getJson(candidate.href,signal,'no-store')
  if(!Array.isArray(data.results))throw Error('Invalid '+resource+' response')
  rows.push(...data.results)
  next=typeof data.next==='string'&&data.next?data.next:null
 }
 return rows
}
const whatsappCatalogueUrl=normalizeWhatsAppShareUrl(import.meta.env.VITE_WHATSAPP_CATALOG_URL)||DEFAULT_WHATSAPP_CATALOGUE_URL
const Context=createContext<SiteData>({settings:defaultWebsiteSettings,settingsState:'static',gallery:[],galleryState:'static',photos:{},catalogue:staticCatalogue,catalogueState:'static',whatsappCatalogueUrl,pages:{},pagesState:'static',farms:[],farmsState:'static',articles:[],articlesState:'static',events:[],eventsState:'static',refresh:()=>{}})
async function getJson(url:string,signal:AbortSignal,_cache:RequestCache='default'){return readPublicJson(url,signal)}
function safeUrl(value:unknown):string|undefined{
 if(typeof value!=='string'||!value.trim())return
 try {const u=new URL(value,import.meta.env.PROD?backendOrigin+'/':base+'/');if(!u.username&&!u.password&&(u.protocol==='https:'||(import.meta.env.DEV&&u.protocol==='http:'&&['localhost','127.0.0.1'].includes(u.hostname))))return u.href}catch{}
}
export function SiteDataProvider({children}:{children:ReactNode}){
 const [settings,setSettings]=useState<WebsiteSettings>(defaultWebsiteSettings)
 const [settingsState,setSettingsState]=useState<ReadState>(base?'loading':'static')
 const activeCatalogueUrl=settingsState==='static'?whatsappCatalogueUrl:(normalizeWhatsAppShareUrl(settings.catalogue_url)||'https://wa.me/c/'+settings.whatsapp_number)
 const [gallery,setGallery]=useState<GalleryPhoto[]>([])
 const [galleryState,setGalleryState]=useState<SiteData['galleryState']>(base?'loading':'static')
 const [photos,setPhotos]=useState<Record<string,WebsitePhoto>>({})
 const [catalogue,setCatalogue]=useState<CatalogueProduct[]>(base?[]:staticCatalogue)
 const [catalogueState,setState]=useState<SiteData['catalogueState']>(base?'loading':'static')
 const [pages,setPages]=useState<Record<string,CmsPage>>({})
 const [pagesState,setPagesState]=useState<ReadState>(base?'loading':'static')
 const [farms,setFarms]=useState<FarmRecord[]>([])
 const [farmsState,setFarmsState]=useState<ReadState>(base?'loading':'static')
 const [articles,setArticles]=useState<ArticleRecord[]>([])
 const [articlesState,setArticlesState]=useState<ReadState>(base?'loading':'static')
 const [events,setEvents]=useState<EventRecord[]>([])
 const [eventsState,setEventsState]=useState<ReadState>(base?'loading':'static')
 const route=useLocation().pathname.split('/').filter(Boolean)[0]||'home'
 const [revision,setRevision]=useState(0)
 const refresh=()=>{clearPublicCache();setRevision(n=>n+1)}
 useEffect(()=>{let last=Date.now();const onFocus=()=>{if(document.visibilityState==='visible'&&Date.now()-last>15000){last=Date.now();clearPublicCache();setRevision(n=>n+1)}};window.addEventListener('focus',onFocus);document.addEventListener('visibilitychange',onFocus);return()=>{window.removeEventListener('focus',onFocus);document.removeEventListener('visibilitychange',onFocus)}},[])
 useEffect(()=>{
  if(!base)return
  const controller=new AbortController()
  const needed=resourcesForPath('/'+route)
  setSettingsState('loading')
  getJson(base+'/website-settings/',controller.signal,'no-store').then(raw=>{
   const number=normalizeWhatsAppNumber(raw?.whatsapp_number)
   if(!number||typeof raw?.business_name!=='string'||typeof raw?.whatsapp_contact!=='boolean'||typeof raw?.whatsapp_catalogue!=='boolean')throw Error('Invalid website settings')
   const next={...defaultWebsiteSettings} as WebsiteSettings
   for(const key of Object.keys(defaultWebsiteSettings) as (keyof WebsiteSettings)[]){
    if(typeof raw[key]===typeof defaultWebsiteSettings[key])Object.assign(next,{[key]:raw[key]})
   }
   next.global_components=normalizeComponents(raw.global_components)
   next.design_tokens=raw.design_tokens&&typeof raw.design_tokens==='object'&&Object.keys(raw.design_tokens).length?normalizeDesign(raw.design_tokens):undefined
   next.whatsapp_number=number
   for(const key of ['logo','dark_logo','favicon','social_image'] as const)next[key]=safeUrl(raw[key])
   for(const key of ['maps_url','facebook','instagram','tiktok','linkedin','youtube'] as const)next[key]=safeUrl(next[key])||''
   for(const key of ['primary_color','secondary_color','accent_color','background_color'] as const)if(!/^#[0-9a-f]{6}$/i.test(next[key]))next[key]=defaultWebsiteSettings[key]
   const shared=normalizeWhatsAppShareUrl(next.catalogue_url)
   next.catalogue_url=shared===('https://wa.me/c/'+number)||shared===('https://wa.me/c/'+number+'/')?shared:''
   if(!controller.signal.aborted){setSettings(next);setSettingsState('ready')}
  }).catch(error=>{if(!controller.signal.aborted){setSettingsState('error');console.warn('Website settings unavailable',error)}})
  getJson(base+'/website-media/',controller.signal,'no-store').then(raw=>{
   const result:Record<string,WebsitePhoto>={}
   for(const [slot,entry] of Object.entries(raw as Record<string,WebsitePhoto>)){
    const url=safeUrl(entry?.url);if(url&&typeof entry.alt==='string')result[slot]={url,alt:entry.alt}
   }
   if(!controller.signal.aborted)setPhotos(result)
  }).catch(error=>{if(!controller.signal.aborted)console.warn('CMS media unavailable',error)})
  if(needed.includes('gallery'))void (async()=>{
   let next:string|null=base+'/gallery/'
   const rows:GalleryPhoto[]=[]
   let pages=0
   while(next){
    const candidate=pageUrl(next,'gallery')
    if(++pages>50)throw Error('Unexpected gallery pagination')
    const data=await getJson(candidate.href,controller.signal,'no-store')
    if(!Array.isArray(data.results))throw Error('Invalid gallery')
    for(const p of data.results){const url=safeUrl(p.image);if(p.media_type==='image'&&url)rows.push({id:p.id,title:p.title,category:p.category.includes(':')?'Farm and services':p.category||'Gallery',url,alt:p.alt_text||p.title})}
    next=data.next
   }
   if(!controller.signal.aborted){setGallery(rows);setGalleryState('ready')}
  })().catch(()=>{if(!controller.signal.aborted)setGalleryState('error')})
  ;(async()=>{
   let next:string|null=base+'/pages/'
   const rows:Record<string,CmsPage>={}
   let pagesRead=0
   while(next){
    const candidate=pageUrl(next,'pages')
    if(++pagesRead>50)throw Error('Unexpected pages pagination')
    const data=await getJson(candidate.href,controller.signal,'no-store')
    if(!Array.isArray(data.results))throw Error('Invalid page content')
    for(const p of data.results){
     if(typeof p.slug!=='string'||!p.slug)continue
     const sections=Array.isArray(p.sections)?p.sections.map((s:any)=>({appearance:s.appearance,id:s.id,sectionType:s.section_type,eyebrow:s.eyebrow||'',heading:s.heading||'',body:s.body||'',bullets:s.bullets||'',image:safeUrl(s.image),imagePosition:s.image_position==='right'?'right':'left',buttonLabel:s.button_label||'',buttonUrl:typeof s.button_url==='string'?s.button_url:'',background:['white','light','dark'].includes(s.background)?s.background:'white',sortOrder:Number(s.sort_order)||0})): []
     rows[p.slug]={slug:p.slug,name:p.name||p.slug,heroTag:p.hero_tag||'',title:p.title||'',description:p.description||'',heroImage:safeUrl(p.hero_image),heroStyle:['static','parallax','panorama','slideshow'].includes(p.hero_style)?p.hero_style:'static',heroAlignment:['left','center','right'].includes(p.hero_alignment)?p.hero_alignment:'left',heroHeight:['standard','compact','full'].includes(p.hero_height)?p.hero_height:'standard',primaryButtonLabel:p.primary_button_label||'',primaryButtonUrl:p.primary_button_url||'',secondaryButtonLabel:p.secondary_button_label||'',secondaryButtonUrl:p.secondary_button_url||'',seoTitle:p.seo_title||'',seoDescription:p.seo_description||'',useCmsLayout:!!p.use_cms_layout,sections}
    }
    next=data.next
   }
   if(!controller.signal.aborted){setPages(rows);setPagesState('ready')}
  })().catch(error=>{if(!controller.signal.aborted){setPagesState('error');console.warn('Ellfarm CMS pages could not be loaded',error)}})
  if(needed.includes('products'))void (async()=>{
   let next:string|null=base+'/products/'
   const rows:CatalogueProduct[]=[]
   let pages=0
   while(next){
    const candidate=pageUrl(next,'products')
    if(++pages>50)throw Error('Unexpected products pagination')
    const data=await getJson(candidate.href,controller.signal,'no-store')
    if(!Array.isArray(data.results))throw Error('Invalid catalogue')
    for(const p of data.results){rows.push({id:p.id,name:p.name,category:p.category.name,pack:p.pack_size||p.summary||'Availability on request',price:p.sale_price!==null&&p.sale_price!==undefined?'KES '+p.sale_price:(p.price!==null&&p.price!==undefined?'KES '+p.price:(p.regular_price!==null&&p.regular_price!==undefined?'KES '+p.regular_price:(p.price_label||'Request price'))),regularPrice:p.regular_price!==null&&p.regular_price!==undefined?'KES '+p.regular_price:undefined,salePrice:p.sale_price!==null&&p.sale_price!==undefined?'KES '+p.sale_price:undefined,sku:typeof p.sku==='string'?p.sku:undefined,availability:['in_stock','on_request','out_of_stock'].includes(p.availability)?p.availability:'on_request',whatsappProductUrl:normalizeWhatsAppShareUrl(p.whatsapp_product_url),image:safeUrl(p.image),featured:p.is_featured})}
    next=data.next
   }
   if(!controller.signal.aborted){setCatalogue(rows);setState('ready')}
  })().catch(()=>{if(!controller.signal.aborted)setState('error')})
  if(needed.includes('farms'))readCollection('farms',controller.signal).then(rows=>{if(controller.signal.aborted)return;setFarms(rows.map(p=>({slug:p.slug,name:p.name,type:p.farm_type||'Farm enterprise',description:p.description||'',topics:Array.isArray(p.learning_topics)?p.learning_topics.filter((t:unknown)=>typeof t==='string'):[],image:safeUrl(p.image)})));setFarmsState('ready')}).catch(()=>{if(!controller.signal.aborted)setFarmsState('error')})
  if(needed.includes('articles'))readCollection('articles',controller.signal).then(rows=>{if(controller.signal.aborted)return;setArticles(rows.map(p=>({slug:p.slug,title:p.title,category:p.category||'Agriculture',summary:p.excerpt||'',body:p.body||'',image:safeUrl(p.cover_image)})));setArticlesState('ready')}).catch(()=>{if(!controller.signal.aborted)setArticlesState('error')})
  if(needed.includes('events'))readCollection('events',controller.signal).then(rows=>{if(controller.signal.aborted)return;setEvents(rows.map(p=>({id:p.id,slug:p.slug,title:p.title,description:p.description||'',venue:p.venue||'',startsAt:p.starts_at,endsAt:p.ends_at,registrationOpen:!!p.registration_open})));setEventsState('ready')}).catch(()=>{if(!controller.signal.aborted)setEventsState('error')})
  return ()=>controller.abort()
 },[revision,route])
 return <Context.Provider value={{settings,settingsState,photos,catalogue,catalogueState,gallery,galleryState,whatsappCatalogueUrl:activeCatalogueUrl,pages,pagesState,farms,farmsState,articles,articlesState,events,eventsState,refresh}}>{children}</Context.Provider>
}
export const useSiteData=()=>useContext(Context)
export const usePage=(slug:string)=>useContext(Context).pages[slug]
export function SitePhoto({slot,className='',image,alt}:{slot?:string;className?:string;image?:string;alt:string}){
 const {photos}=useSiteData()
 const selected=slot?photos[slot]:undefined
 const url=image||selected?.url
 const [broken,setBroken]=useState<string>()
 return <div className={'site-photo '+className}>{url&&broken!==url?<ResponsiveImage src={url} alt={image?alt:(selected?.alt||alt)} loading="lazy" widths={/detail|feature|intro/.test(className)?contentWidths:cardWidths} sizes={/detail|feature|intro/.test(className)?contentSizes:cardSizes} onError={()=>setBroken(url)}/>:<span className="photo-unavailable">Photo coming soon</span>}</div>
}
