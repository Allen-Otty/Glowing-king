import { ResponsiveImage } from '../ResponsiveImage'
import { heroWidths, heroSizes, cardWidths, cardSizes } from '../imageDelivery'
import { useState } from 'react'
import { BusinessLink as Link } from '../BusinessLink'
import { ArrowUpRight, CheckCircle2 } from 'lucide-react'
import { businessChatUrl } from '../whatsapp'
import { SitePhoto, useSiteData, usePage } from '../siteData'
import { CmsPageMeta, CmsPageSections } from '../CmsPageSections'

function Intro({tag,title,desc,pageKey}:{tag:string,title:string,desc:string,pageKey?:string}) {
  const page=usePage(pageKey||'')
  return <>{pageKey&&<CmsPageMeta pageKey={pageKey}/>}<section className="page-intro"><span className="eyebrow">{page?.heroTag||tag}</span><h1>{page?.title||title}</h1><p>{page?.description||desc}</p>{page?.heroImage&&<ResponsiveImage className="cms-page-hero-image" src={page.heroImage} alt="" loading="eager" fetchPriority="high" widths={heroWidths} sizes={heroSizes}/>}</section></>
}
const content = {
 livestock: {tag:'LIVESTOCK',title:'Quality livestock genetics.',desc:'Elfarm raises pigs, indigenous poultry, dairy goats and rabbits, with an emphasis on quality breeding genetics and commercially viable farm enterprises.',icon:'🐐',points:['Piggery unit','Indigenous poultry unit','Dairy goat unit','Rabbit unit','Enquiries about breeding stock, availability and practical husbandry support']},
 horticulture: {tag:'HORTICULTURE',title:'High-value crops and seedlings.',desc:'Explore Elfarm’s horticultural range and crop production support.',icon:'🌱',points:['High-value fruit trees','Seedlings','African leafy vegetables','Crop and farm planning enquiries']},
 feeds: {tag:'AGRICULTURAL INPUTS',title:'Essential inputs for productive farms.',desc:'Elfarm offers agricultural inputs to support your crop and livestock enterprise. Confirm current product specifications and availability with our team.',icon:'🌾',points:['Seeds','Fertilizers','Animal feeds','Product and quotation enquiries']},
 extension: {tag:'EXTENSION & FARMER EDUCATION',title:'Practical guidance for farmers and communities.',desc:'We provide personalized extension support to individual farmers and community-level education on smart farming.',icon:'📚',points:['Individual farmer support','Community-level farmer education','On-farm visits','Extension consultations']},
 veterinary: {tag:'VETERINARY SUPPORT',title:'Support for livestock challenges.',desc:'Elfarm offers support to farmers experiencing livestock health and production challenges.',icon:'🩺',points:['Discuss livestock concerns','Request animal-health support','Arrange appropriate follow-up','Confirm the scope and qualified provider before treatment']},
 management: {tag:'FARM PLANNING & MANAGEMENT',title:'Build a practical agribusiness plan.',desc:'We provide farm planning, farm management and consultations for farmers interested in starting or improving an agricultural enterprise.',icon:'📋',points:['Farm planning consultations','Farm management support','Practical, profitable enterprise models','Farm visits and personalized guidance']}
}

export function ServiceDetail({kind}:{kind:keyof typeof content}) {
 const item=content[kind]
 const pageKey=kind==='management'&&window.location.pathname==='/feed-production'?'feed-production':kind==='feeds'?'animal-feeds':kind==='veterinary'?'veterinary-support':kind==='management'?'farm-management':kind
 const page=usePage(pageKey)
 if(page?.useCmsLayout&&page.sections.length>0)return <><Intro pageKey={pageKey} tag={item.tag} title={item.title} desc={item.desc}/><CmsPageSections pageKey={pageKey}/></>
 return <><Intro pageKey={pageKey} tag={item.tag} title={item.title} desc={item.desc}/><section className="split-section section"><SitePhoto slot={"service:"+({feeds:"animal-feeds",veterinary:"veterinary-support",management:"farm-management"}[kind as "feeds"|"veterinary"|"management"]||kind)} className="detail-photo" alt={item.tag}/><div><span className="eyebrow">HOW WE CAN SUPPORT</span><h2>Good decisions begin with <em>useful support.</em></h2><p>Talk to our team in Luanda, Vihiga County about your farm, production goals and the support you need.</p><ul className="detail-points">{item.points.map(point=><li key={point}><CheckCircle2 size={17}/>{point}</li>)}</ul><Link to="/contact" className="button button-dark">Discuss this service <ArrowUpRight size={16}/></Link></div></section></>
}
export function Gallery() {
 const {gallery,galleryState}=useSiteData()
 const page=usePage('gallery')
 const [category,setCategory]=useState('All')
 
 const categories=['All',...new Set(gallery.map(g=>g.category))]
 const items=gallery.filter(g=>category==='All'||g.category===category)
 return <><Intro pageKey="gallery" tag="GALLERY" title="A closer look at agriculture in action." desc="Explore photographs published by Elfarm Agro Ventures."/>{page?.useCmsLayout&&<CmsPageSections pageKey="gallery"/>}<section className="section gallery-section">{galleryState==='loading'&&<p role="status">Loading gallery…</p>}{galleryState==='error'&&<p role="alert">Gallery temporarily unavailable.</p>}{(galleryState==='static'||(galleryState==='ready'&&!gallery.length))&&<p>Farm photographs will appear here when published.</p>}{gallery.length>0&&<><div className="filters gallery-filters">{categories.map(c=><button key={c} className={category===c?'active':''} aria-pressed={category===c} onClick={()=>setCategory(c)}>{c}</button>)}</div><div className="gallery-grid">{items.map((g,i)=><figure key={g.id}><ResponsiveImage src={g.url} alt={g.alt} loading="lazy" widths={cardWidths} sizes={cardSizes}/><figcaption><span>{i+1}</span><b>{g.title}</b></figcaption></figure>)}</div></>}</section></>
}
export function Events() {
 const page=usePage('events')
 const {events,eventsState}=useSiteData()
 
 return <><Intro pageKey="events" tag="FARMER EDUCATION & VISITS" title="Learn together. Put knowledge to work." desc="Elfarm offers individual and community-level extension education, farm visits and consultations. Contact us about current arrangements."/>{page?.useCmsLayout&&<CmsPageSections pageKey="events"/>}<section className="section"><h2>Published agricultural events</h2>{eventsState==='loading'&&<p role="status">Loading events…</p>}{eventsState==='error'&&<p role="alert">Events temporarily unavailable.</p>}{eventsState==='ready'&&!events.length&&<p>No events are currently published.</p>}<div className="cms-card-grid">{events.map(event=><article key={event.id}><h3>{event.title}</h3><p>{new Date(event.startsAt).toLocaleString('en-KE',{timeZone:'Africa/Nairobi',dateStyle:'medium',timeStyle:'short'})} EAT</p><p>{event.venue}</p>{event.description.split(/\n\s*\n/).map((p,i)=><p key={i}>{p}</p>)}{event.registrationOpen&&<Link className="button button-dark" to="/contact">Enquire about registration</Link>}</article>)}</div></section><section className="split-section section"><SitePhoto slot="service:extension" className="detail-photo" alt="Farmer education"/><div><span className="eyebrow">FARMER SUPPORT</span><h2>Request a <em>learning visit.</em></h2><p>Discuss livestock, horticulture or farm management with our team. Check published events above for dates and arrangements.</p><Link className="button button-dark" to="/contact">Enquire about training <ArrowUpRight size={16}/></Link></div></section></>
}
