import { designVariables, normalizeDesign } from './designTokens'
import { ResponsiveImage } from './ResponsiveImage'
import { optimizedImage, heroWidths, heroSizes } from './imageDelivery'
import { routeSeo, origin } from './seo'
import { lazy, Suspense, useEffect, useMemo, useState } from 'react'
import { Route, Routes, useLocation, useParams } from 'react-router-dom'
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUpRight, PlayCircle, Menu, X, Sprout, ShoppingBag, Leaf, Tractor, Wheat, BookOpen, MapPin, Phone, Mail, Instagram, Facebook, Plus, Minus, CheckCircle2, LayoutDashboard, Package, Images, ClipboardList, Settings, Users, Search, CalendarDays, FileText, MessageSquare, BarChart3, ShieldCheck, PlusCircle, Eye, Pencil, Trash2 } from 'lucide-react'
import { services, products, articles, business, farmUnits, enquiryLink } from './data'
import { SiteDataProvider, SitePhoto, useSiteData, usePage, type CatalogueProduct } from './siteData'
import { CmsPageMeta, CmsPageSections } from './CmsPageSections'
import { catalogueCheckoutUrl, configuredBusinessDestination } from './whatsapp'
import { BusinessLink as Link, WhatsAppDestination } from './BusinessLink'
import { HeroMedia, heroDesignClass } from './HeroMedia'

const ProductDetail=lazy(()=>import('./SecondaryPages').then(m=>({default:m.ProductDetail})))
const About=lazy(()=>import('./SecondaryPages').then(m=>({default:m.About})))
const Services=lazy(()=>import('./SecondaryPages').then(m=>({default:m.Services})))
const Farms=lazy(()=>import('./SecondaryPages').then(m=>({default:m.Farms})))
const FarmProfile=lazy(()=>import('./SecondaryPages').then(m=>({default:m.FarmProfile})))
const Knowledge=lazy(()=>import('./SecondaryPages').then(m=>({default:m.Knowledge})))
const ArticleDetail=lazy(()=>import('./SecondaryPages').then(m=>({default:m.ArticleDetail})))
const Contact=lazy(()=>import('./SecondaryPages').then(m=>({default:m.Contact})))
const Shop=lazy(()=>import('./SecondaryPages').then(m=>({default:m.Shop})))
const Admin=lazy(()=>import('./SecondaryPages').then(m=>({default:m.Admin})))
const ServiceDetail=lazy(()=>import('./pages/ServicePages').then(m=>({default:m.ServiceDetail})))
const Gallery=lazy(()=>import('./pages/ServicePages').then(m=>({default:m.Gallery})))
const Events=lazy(()=>import('./pages/ServicePages').then(m=>({default:m.Events})))
const nav = [['About', '/about'], ['What we do', '/services'], ['Farm units', '/farms'], ['Catalogue', '/shop'], ['Knowledge', '/knowledge'], ['Contact', '/contact']]
function Brand({dark=false}:{dark?:boolean}) { const {settings}=useSiteData();const logo=(dark?settings.dark_logo:undefined)||settings.logo;const [broken,setBroken]=useState(''); return <Link to="/" className="brand" aria-label={settings.business_name}>{logo&&broken!==logo?<ResponsiveImage className="brand-logo" src={logo} alt={settings.business_name} widths={[120,240,360]} sizes="115px" loading="eager" progressive={false} onError={()=>setBroken(logo)}/>:<span className="brand-mark"><Sprout size={23}/></span>}<span className="brand-wordmark">{settings.business_name}<small>{settings.tagline}</small></span></Link> }
function Header() {
 const {settings}=useSiteData(); const navItems=settings.global_components?.menu??[...nav,...(settings.show_gallery_nav?[['Gallery','/gallery']]:[]),...(settings.show_events_nav?[['Events','/events']]:[])];
 const [open,setOpen] = useState(false)
 const location=useLocation()
 useEffect(()=>{setOpen(false)},[location.pathname])
 useEffect(()=>{const close=(event:KeyboardEvent)=>{if(event.key==='Escape'&&open){setOpen(false);document.getElementById('menu-toggle')?.focus()}};window.addEventListener('keydown',close);return ()=>window.removeEventListener('keydown',close)},[open])
 return <header className={"header header-layout-"+(settings.global_components?.header||"classic")}><div className="nav-wrap"><Brand/><nav id="primary-navigation" aria-label="Primary navigation" className={open?'nav-links open':'nav-links'}>{navItems.map(([label,path])=><Link key={path} to={path} aria-current={location.pathname===path?'page':undefined} onClick={()=>setOpen(false)}>{label}</Link>)}</nav><div className="nav-actions"><Link className="nav-shop" to="/shop"><ShoppingBag size={16}/> Catalogue</Link><Link className="nav-cta" to="/contact">Let's talk <ArrowUpRight size={16}/></Link></div><button id="menu-toggle" aria-controls="primary-navigation" type="button" className="menu-btn" onClick={()=>setOpen(!open)} aria-label="Toggle menu" aria-expanded={open}>{open?<X/>:<Menu/>}</button></div></header>
}
function Footer() { const {settings}=useSiteData();const maps=settings.maps_url||'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(settings.address);const socials=[['Facebook',settings.facebook],['Instagram',settings.instagram],['TikTok',settings.tiktok],['LinkedIn',settings.linkedin],['YouTube',settings.youtube]];return <footer className={"footer footer-layout-"+(settings.global_components?.footer||"classic")}><div className="footer-top"><div><Brand dark/><p>{settings.tagline}</p></div><div><b>Explore</b>{(settings.global_components?.footer_menu??[...nav,["Gallery","/gallery"],["Training enquiries","/events"]]).map(([n,p])=><Link key={p} to={p}>{n}</Link>)}</div><div><b>Our focus</b>{services.map(s=><Link key={s.n} to={s.path}>{s.title}</Link>)}</div><div><b>Get in touch</b><a href={maps} target="_blank" rel="noreferrer"><MapPin size={15}/> {settings.address}</a>{settings.email&&<a href={'mailto:'+settings.email}><Mail size={15}/> {settings.email}</a>}{settings.secondary_phone&&<a href={'tel:'+settings.secondary_phone.replace(/[^+0-9]/g,'')}><Phone size={15}/> {settings.secondary_phone}</a>}{settings.opening_hours&&<p>{settings.opening_hours}</p>}<Link to="/contact">Send an enquiry <ArrowUpRight size={14}/></Link>{socials.filter(([,url])=>url).map(([name,url])=><a key={name} href={url} target="_blank" rel="noopener noreferrer">{name}</a>)}</div></div><div className="footer-bottom"><span>© {new Date().getFullYear()} {settings.business_name}. All rights reserved.</span><span>{settings.footer_text}</span></div></footer> }
function safePageHref(value:string|undefined,fallback:string):string {
 const target=(value||'').trim()
 if(target.startsWith('/')&&!target.startsWith('//'))return target
 try {const url=new URL(target);if(url.protocol==='https:'&&!url.username&&!url.password)return target}catch{}
 return fallback
}
function PageAction({label,url,fallback,secondary=false}:{label:string;url?:string;fallback:string;secondary?:boolean}) {
 const href=safePageHref(url,fallback)
 const className=secondary?'button button-outline':'button button-light'
 const content=<>{label} {secondary?<ArrowRight size={16}/>:<ArrowUpRight size={17}/>}</>
 return href.startsWith('/')?<Link className={className} to={href}>{content}</Link>:<a className={className} href={href} target="_blank" rel="noopener noreferrer">{content}</a>
}
function Home() {
 const {photos,catalogue,catalogueState,farms,farmsState,settings}=useSiteData()
 const units=farmsState==='ready'?farms:farmsState==='static'?farmUnits:farms
 const page=usePage('home')
 const heroTitle=page?.title||'Smart farming. Quality solutions. Profitable agribusiness.'
 const heroDescription=page?.description||'Quality livestock genetics, high-value horticulture, agricultural inputs and personalized farmer support — together in one commercial agricultural enterprise.'
 if(page?.useCmsLayout&&page.sections.length>0)return <><CmsPageMeta pageKey="home"/><section className={heroDesignClass(page)}><HeroMedia page={page} images={[page?.heroImage||photos['home:hero']?.url,photos['home:hero-slide-2']?.url,photos['home:hero-slide-3']?.url,photos['home:hero-slide-4']?.url]}/><div className="hero-shade"/><div className="hero-content"><div className="eyebrow light"><span/> {page.heroTag||'LUANDA · VIHIGA COUNTY · KENYA'}</div><h1>{heroTitle}</h1><p>{heroDescription}</p><div className="hero-actions">{page.primaryButtonLabel&&<PageAction label={page.primaryButtonLabel} url={page.primaryButtonUrl} fallback="/shop"/>}{page.secondaryButtonLabel&&<PageAction label={page.secondaryButtonLabel} url={page.secondaryButtonUrl} fallback="/contact" secondary/>}</div></div></section><CmsPageSections pageKey="home"/></>
 return <><CmsPageMeta pageKey="home"/><section className={heroDesignClass(page)}><HeroMedia page={page} images={[page?.heroImage||photos['home:hero']?.url,photos['home:hero-slide-2']?.url,photos['home:hero-slide-3']?.url,photos['home:hero-slide-4']?.url]}/><div className="hero-shade"/><div className="hero-content"><div className="eyebrow light"><span/> {page?.heroTag||'LUANDA · VIHIGA COUNTY · KENYA'}</div><h1>{heroTitle}</h1><p>{heroDescription}</p><div className="hero-actions"><PageAction label={page?.primaryButtonLabel||"Explore our products"} url={page?.primaryButtonUrl} fallback="/shop"/><PageAction label={page?.secondaryButtonLabel||"Speak to our team"} url={page?.secondaryButtonUrl} fallback="/contact" secondary/></div></div><div className="hero-bottom"><span>ELFARM AGRO VENTURES</span><span>{(page?.heroImage||photos['home:hero'])?'Elfarm photography':'Farm photograph not yet published'}</span><a href="#intro">EXPLORE <ArrowDown size={14}/></a></div></section>
 <div className="refresh-proof"><span><ShieldCheck size={21}/> Quality genetics</span><span><Sprout size={21}/> High-value crops</span><span><Users size={21}/> Personalized support</span><span><MapPin size={21}/> Based in Luanda</span></div>
 <section className="section refresh-intro" id="intro"><div><span className="eyebrow">YOUR PARTNER IN AGRIBUSINESS</span><h2>Better farming starts with <em>the right support.</em></h2></div><div><p>Elfarm Agro Ventures is a commercial agricultural enterprise offering livestock and horticultural solutions. We bring quality products and practical technical support together to help farmers establish, maintain and grow profitable enterprises.</p><Link className="under-link" to="/about">Get to know Elfarm <ArrowUpRight size={16}/></Link></div></section>
 <section className="section refresh-units"><div className="section-head"><div><span className="eyebrow">OUR FARM UNITS</span><h2>Diverse enterprises. <em>One integrated farm.</em></h2></div><Link className="under-link" to="/farms">Explore the farm <ArrowUpRight size={16}/></Link></div>{farmsState==='loading'&&<p role="status">Loading farm units…</p>}{farmsState==='error'&&<p role="alert">Farm records temporarily unavailable.</p>}<div className="unit-grid">{units.map(f=><Link key={f.slug} to={'/farms/'+f.slug} className="unit-card"><SitePhoto slot={"farm:"+f.slug} className="unit-photo" image={'image' in f?String(f.image||''):undefined} alt={f.name}/><span className="eyebrow">{f.type}</span><h3>{f.name}</h3><p>{f.description}</p><ArrowUpRight size={18}/></Link>)}</div></section>
 <section className="services-section section"><div className="section-head"><div><span className="eyebrow">WHAT WE OFFER</span><h2>Products and services <em>that work together.</em></h2></div><Link className="under-link" to="/services">All solutions <ArrowUpRight size={16}/></Link></div><div className="service-grid">{services.map(s=><Link className="service-card" to={s.path} key={s.n}><div className="service-top"><span>{s.n}</span><SitePhoto slot={"service:"+s.path.slice(1)} className="service-photo" alt={s.title}/></div><h3>{s.title}</h3><p>{s.desc}</p><span className="circle-arrow"><ArrowUpRight size={17}/></span></Link>)}</div></section>
 <section className="section refresh-benefits"><div><span className="eyebrow light">WHY CHOOSE ELFARM</span><h2>Practical models.<br/><em>Real farming goals.</em></h2><p>We focus on practical and profitable models, efficiency, accountability and personalized farmer support.</p><Link className="button button-light" to="/contact">Discuss your farm <ArrowUpRight size={16}/></Link></div><div className="benefit-grid">{[['Quality','Quality livestock genetics and agricultural products.'],['Profitability','Practical income-oriented agribusiness models.'],['Accountability','Efficiency and accountability in our support.'],['Accessibility','Convenient, cost-effective solutions tailored to farmers.']].map(([title,desc])=><article key={title}><CheckCircle2 size={23}/><h3>{title}</h3><p>{desc}</p></article>)}</div></section>
 <section className="shop-section section"><div className="section-head"><div><span className="eyebrow">ELFARM PRODUCT CATALOGUE</span><h2>Find what your <em>farm needs.</em></h2></div><Link className="under-link" to="/shop">Full catalogue <ArrowUpRight size={16}/></Link></div><p>Browse our latest products, prices and availability.</p><Link className="button button-dark" to="/shop"><ShoppingBag size={16}/> {settings.whatsapp_catalogue?'Browse WhatsApp catalogue':'Browse catalogue'} <ArrowUpRight size={16}/></Link></section>
 <section className="contact-strip"><div><span className="eyebrow light">LET'S WORK TOGETHER</span><h2>Ready to grow?<br/><em>Talk to Elfarm.</em></h2><p>{business.location}</p></div><Link className="button button-light" to="/contact">Start a conversation <ArrowUpRight size={17}/></Link></section></>
}
function CmsConnectionNotice(){const {pagesState,settingsState,refresh}=useSiteData();return pagesState==='error'||settingsState==='error'?<div role="alert" className="section" style={{paddingBlock:12}}><p>Live website content is temporarily unavailable. Some information may not be current.</p><button type="button" className="button button-dark" onClick={refresh}>Retry live content</button></div>:null}
function Shell() { const {settings,settingsState,whatsappCatalogueUrl}=useSiteData();const ready=settingsState==='ready'||settingsState==='static';const location=useLocation(); const isAdmin=location.pathname.startsWith('/admin'); return isAdmin?<Suspense fallback={<p role="status">Loading staff access…</p>}><Admin/></Suspense>:<><WebsiteBranding/><a className="skip-link" href="#main-content">Skip to main content</a><Header/><main id="main-content" tabIndex={-1}><CmsConnectionNotice/><Suspense fallback={<p className="route-loading" role="status">Loading page…</p>}><Routes><Route path="/" element={<Home/>}/><Route path="/about" element={<About/>}/><Route path="/services" element={<Services/>}/><Route path="/livestock" element={<ServiceDetail kind="livestock"/>}/><Route path="/horticulture" element={<ServiceDetail kind="horticulture"/>}/><Route path="/animal-feeds" element={<ServiceDetail kind="feeds"/>}/><Route path="/feed-production" element={<ServiceDetail kind="management"/>}/><Route path="/farm-management" element={<ServiceDetail kind="management"/>}/><Route path="/veterinary-support" element={<ServiceDetail kind="veterinary"/>}/><Route path="/extension" element={<ServiceDetail kind="extension"/>}/><Route path="/gallery" element={<Gallery/>}/><Route path="/events" element={<Events/>}/><Route path="/farms" element={<Farms/>}/><Route path="/farms/:slug" element={<FarmProfile/>}/><Route path="/knowledge" element={<Knowledge/>}/><Route path="/knowledge/:slug" element={<ArticleDetail/>}/><Route path="/shop/:id" element={ready&&!settings.whatsapp_catalogue?<ProductDetail/>:<WhatsAppDestination kind="catalogue"/>}/><Route path="/shop" element={ready&&!settings.whatsapp_catalogue?<Shop/>:<WhatsAppDestination kind="catalogue"/>}/><Route path="/contact" element={ready&&!settings.whatsapp_contact?<Contact/>:<WhatsAppDestination kind="contact"/>}/><Route path="*" element={<Home/>}/></Routes></Suspense></main><Footer/>{ready&&settings.floating_whatsapp&&<a className="floating-whatsapp" href={configuredBusinessDestination('/contact',{...settings,whatsapp_contact:true},whatsappCatalogueUrl)} target="_blank" rel="noopener noreferrer" aria-label="Chat on WhatsApp"><MessageSquare size={24}/><span>WhatsApp</span></a>}</> }
export default function App(){return <SiteDataProvider><Shell/></SiteDataProvider>}

function WebsiteBranding(){
 const {settings,pages,farms,articles,farmsState,articlesState}=useSiteData();const location=useLocation()
 useEffect(()=>{
  const root=document.documentElement
  if(!document.getElementById('studio-custom-fonts')){const link=document.createElement('link');link.id='studio-custom-fonts';link.rel='stylesheet';link.href='https://glowing-king.onrender.com/api/v1/fonts.css';document.head.appendChild(link)}
  root.toggleAttribute('data-studio',!!settings.design_tokens)
  root.dataset.studioTheme=String(normalizeDesign(settings.design_tokens).theme)
  for(const [key,value] of Object.entries(designVariables(settings.design_tokens)))root.style.setProperty(key,value)
  for(const [name,value] of Object.entries({'--brand-primary':settings.primary_color,'--brand-secondary':settings.secondary_color,'--brand-accent':settings.accent_color,'--brand-background':settings.background_color}))root.style.setProperty(name,value)
  const icon=document.querySelector<HTMLLinkElement>('link[rel="icon"]')||document.createElement('link')
  icon.rel='icon'
  if(settings.favicon||settings.logo){icon.href=optimizedImage((settings.favicon||settings.logo)!,64);if(!icon.parentNode)document.head.appendChild(icon)}else if(icon.parentNode)icon.remove()
  const slug=location.pathname.split('/')[1]||'home'
  const page=pages[slug]
  const seo=routeSeo(location.pathname)
  const parts=location.pathname.split('/').filter(Boolean)
  const detail=parts.length===2?(slug==='farms'?farms.find(f=>f.slug===parts[1]):slug==='knowledge'?articles.find(a=>a.slug===parts[1]):undefined):undefined
  const title=detail?('name' in detail?detail.name:detail.title)+' | '+settings.business_name:page?.seoTitle||(slug==='home'?settings.seo_title:page?.title)||seo.title
  const description=detail?('summary' in detail?detail.summary:detail.description):page?.seoDescription||page?.description||(slug==='home'?settings.seo_description:seo.description)
  document.title=title
  const canonical=document.querySelector<HTMLLinkElement>('link[rel="canonical"]')||document.createElement('link')
  canonical.rel='canonical';canonical.href=seo.canonical;if(!canonical.parentNode)document.head.appendChild(canonical)
  function meta(key:string,value:string,property=false){const attr=property?'property':'name';let el=document.querySelector<HTMLMetaElement>('meta['+attr+'="'+key+'"]');if(!el){el=document.createElement('meta');el.setAttribute(attr,key);document.head.appendChild(el)}el.content=value}
  meta('description',description)
  meta('robots',seo.noindex||parts.length===2&&!detail?'noindex, follow':'index, follow')
  meta('theme-color',settings.primary_color)
  meta('og:title',title,true)
  meta('og:url',seo.canonical,true)
  meta('og:description',description,true)
  meta('og:image',detail?.image||page?.heroImage||settings.social_image||settings.logo||'',true)
  meta('og:site_name',settings.business_name,true)
  const shareImage=detail?.image||page?.heroImage||settings.social_image||settings.logo||''
  meta('twitter:card',shareImage?'summary_large_image':'summary')
  meta('twitter:title',title)
  meta('twitter:description',description)
  meta('twitter:image',shareImage)
  const schema=document.getElementById('business-schema')||document.createElement('script')
  schema.id='business-schema';schema.setAttribute('type','application/ld+json')
  schema.textContent=JSON.stringify({'@context':'https://schema.org','@type':'LocalBusiness','@id':origin+'/#business',name:settings.business_name,url:origin,description:settings.seo_description,address:{'@type':'PostalAddress',streetAddress:settings.address,addressCountry:'KE'},...(settings.logo?{logo:settings.logo}:{}),...(settings.whatsapp_number?{telephone:'+'+settings.whatsapp_number}:{}),...(settings.email?{email:settings.email}:{}),sameAs:[settings.facebook,settings.instagram,settings.tiktok,settings.linkedin,settings.youtube].filter(Boolean)})
  if(!schema.parentNode)document.head.appendChild(schema)
 },[settings,pages,farms,articles,farmsState,articlesState,location.pathname])
 return null
}
