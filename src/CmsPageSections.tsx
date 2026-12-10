import { ResponsiveImage } from './ResponsiveImage'
import { useEffect } from 'react'
import { BusinessLink as Link } from './BusinessLink'
import { ArrowUpRight } from 'lucide-react'
import { usePage } from './siteData'

function safeHref(value:string):string|undefined {
 const target=value.trim()
 if(!target)return undefined
 if(target.startsWith('/')&&!target.startsWith('//'))return target
 if(target.startsWith('#'))return target
 try {const url=new URL(target);if(url.protocol==='https:'&&!url.username&&!url.password)return target}catch{}
 return undefined
}
function SectionButton({label,url,dark=false}:{label:string;url:string;dark?:boolean}) {
 const href=safeHref(url)
 if(!label||!href)return null
 const className='button '+(dark?'button-light':'button-dark')
 if(href.startsWith('#'))return <a className={className} href={href}>{label} <ArrowUpRight size={16}/></a>
 return href.startsWith('/')?<Link className={className} to={href}>{label} <ArrowUpRight size={16}/></Link>:<a className={className} href={href} target="_blank" rel="noopener noreferrer">{label} <ArrowUpRight size={16}/></a>
}
function Copy({value}:{value:string}) {return <>{value.split(/\n\s*\n/).filter(Boolean).map((paragraph,i)=><p key={i}>{paragraph}</p>)}</>}
export function CmsPageMeta({pageKey}:{pageKey:string}) {
 const page=usePage(pageKey)
 useEffect(()=>{
  if(!page)return
  const previousTitle=document.title
  document.title=page.seoTitle||page.title||previousTitle
  let meta=document.querySelector('meta[name="description"]') as HTMLMetaElement|null
  const created=!meta
  if(!meta){meta=document.createElement('meta');meta.name='description';document.head.appendChild(meta)}
  const previousDescription=meta.content
  if(page.seoDescription)meta.content=page.seoDescription
  return ()=>{
   document.title=previousTitle
   if(created)meta?.remove()
   else if(meta)meta.content=previousDescription
  }
 },[page])
 return null
}
export function CmsPageSections({pageKey}:{pageKey:string}) {
 const page=usePage(pageKey)
 if(!page?.sections.length)return null
 return <div className="cms-page-sections">{page.sections.map(section=>{
  const background='cms-section--'+section.background
  const image=section.image?<ResponsiveImage className="cms-section-image" src={section.image} alt={section.heading||section.eyebrow||'Page photograph'} loading="lazy"/>:null
  const bullets=section.bullets.split('\n').map(x=>x.trim()).filter(Boolean)
  if(['cards','accordion','centered'].includes(section.sectionType))return <section className={'cms-section cms-layout-'+section.sectionType+' '+background} key={section.id}><div className="cms-section-inner"><span className="eyebrow">{section.eyebrow}</span><h2>{section.heading}</h2><Copy value={section.body}/>{image}{bullets.length>0&&(section.sectionType==='accordion'?<div className="cms-accordion">{bullets.map((item,i)=>{const separator=item.indexOf(' | ');return <details key={i}><summary>{separator>=0?item.slice(0,separator):item}</summary>{separator>=0&&<p>{item.slice(separator+3)}</p>}</details>})}</div>:<ul className={section.sectionType==='cards'?'cms-card-grid':'cms-section-list'}>{bullets.map((item,i)=>{const separator=item.indexOf(' | ');return <li key={i}>{section.sectionType==='cards'&&separator>=0?<><strong>{item.slice(0,separator)}</strong><span>{item.slice(separator+3)}</span></>:item}</li>})}</ul>)}<SectionButton label={section.buttonLabel} url={section.buttonUrl} dark={section.background==='dark'}/></div></section>
  if(section.sectionType==='cta')return <section className={'cms-section cms-section-cta '+background} key={section.id}><div className="cms-section-inner"><span className="eyebrow">{section.eyebrow}</span><h2>{section.heading}</h2><Copy value={section.body}/><SectionButton label={section.buttonLabel} url={section.buttonUrl} dark={section.background==='dark'}/></div></section>
  if(section.sectionType==='image_text'&&image)return <section className={'cms-section cms-section-split '+background} key={section.id}><div className={'cms-section-inner '+(section.imagePosition==='right'?'image-right':'image-left')}>{image}<div className="cms-section-copy"><span className="eyebrow">{section.eyebrow}</span><h2>{section.heading}</h2><Copy value={section.body}/>{bullets.length>0&&<ul className="detail-points">{bullets.map((item,i)=><li key={i}>{item}</li>)}</ul>}<SectionButton label={section.buttonLabel} url={section.buttonUrl} dark={section.background==='dark'}/></div></div></section>
  return <section className={'cms-section '+(section.sectionType==='callout'?'cms-section-callout ':'')+(section.sectionType==='feature_list'?'cms-section-features ':'')+background} key={section.id}><div className="cms-section-inner"><span className="eyebrow">{section.eyebrow}</span><h2>{section.heading}</h2><Copy value={section.body}/>{bullets.length>0&&<ul className="cms-section-list">{bullets.map((item,i)=><li key={i}>{item}</li>)}</ul>}{image}<SectionButton label={section.buttonLabel} url={section.buttonUrl} dark={section.background==='dark'}/></div></section>
 })}</div>
}
