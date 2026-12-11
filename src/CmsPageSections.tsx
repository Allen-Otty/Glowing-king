import { sectionStyle } from './sectionAppearance'
import { ResponsiveImage } from './ResponsiveImage'
import type { CSSProperties } from 'react'
import { elementStyle } from './elementAppearance'
import { BusinessLink as Link } from './BusinessLink'
import { ArrowUpRight } from 'lucide-react'
import { usePage } from './siteData'

function safeHref(value:string):string|undefined {
 const target=value.trim()
 if(!target)return undefined
 if(target.startsWith('/')&&!target.startsWith('//')&&!target.includes('\\'))return target
 if(target.startsWith('#'))return target
 try {const url=new URL(target);if(url.protocol==='https:'&&!url.username&&!url.password)return target}catch{}
 return undefined
}
function SectionButton({label,url,dark=false,style}:{label:string;url:string;dark?:boolean;style?:CSSProperties}) {
 const href=safeHref(url)
 if(!label||!href)return null
 const className='studio-element studio-button button '+(dark?'button-light':'button-dark')
 if(href.startsWith('#'))return <a className={className} style={style} href={href}>{label} <ArrowUpRight size={16}/></a>
 return href.startsWith('/')?<Link className={className} style={style} to={href}>{label} <ArrowUpRight size={16}/></Link>:<a className={className} style={style} href={href} target="_blank" rel="noopener noreferrer">{label} <ArrowUpRight size={16}/></a>
}
function Copy({value,style}:{value:string;style?:CSSProperties}) {return <>{value.split(/\n\s*\n/).filter(Boolean).map((paragraph,i)=><p className="studio-element studio-body" style={style} key={i}>{paragraph}</p>)}</>}
type TreeNode={id:string;kind:string;text:string;url:string;styles:unknown;children:TreeNode[];image_url?:string}
function Tree({items,image,dark,depth=1}:{items:unknown;image?:string;dark:boolean;depth?:number}){
 if(!Array.isArray(items)||depth>6)return null
 return <>{items.slice(0,80).map((raw:TreeNode,index:number)=>{
  if(!raw||typeof raw!=='object')return null
  const style=elementStyle({elements:{container:raw.styles}},'container')
  const text=typeof raw.text==='string'?raw.text:''
  const key=String(raw.id||index)
  switch(raw.kind){
   case 'container':return <div key={key} className="studio-element studio-tree-container" style={style}><Tree items={raw.children} image={image} dark={dark} depth={depth+1}/></div>
   case 'heading':return <h2 key={key} className="studio-element" style={style}>{text}</h2>
   case 'body':return <div key={key} className="studio-element studio-tree-text" style={style}>{text}</div>
   case 'button':return <SectionButton key={key} label={text} url={typeof raw.url==='string'?raw.url:''} dark={dark} style={style}/>
   case 'image':{const source=raw.image_url&&/^https:\/\//.test(raw.image_url)?raw.image_url:image;return source?<ResponsiveImage key={key} className="studio-element studio-tree-image" src={source} alt={text} loading="lazy" style={style}/>:null}
   case 'divider':return <hr key={key} className="studio-element" style={style}/>
   default:return null
  }
 })}</>
}
// Metadata is managed centrally by WebsiteBranding to avoid competing effects.
export function CmsPageMeta(_props:{pageKey:string}) {return null}
export function CmsPageSections({pageKey}:{pageKey:string}) {
 const page=usePage(pageKey)
 if(!page?.sections.length)return null
 return <div className="cms-page-sections">{page.sections.map(section=>{
  const style=sectionStyle(section.appearance)
  const el=(name:string)=>elementStyle(section.appearance,name)
  const background='cms-section--'+section.background
  const tree=(section.appearance as {tree?:unknown}|undefined)?.tree
  if(Array.isArray(tree))return <section className={'cms-section '+background} key={section.id} style={style}><div className="cms-section-inner studio-element studio-container" style={el('container')}><Tree items={tree} image={section.image} dark={section.background==='dark'}/></div></section>
  const photo=section.image?<ResponsiveImage className="cms-section-image" src={section.image} alt={section.heading||section.eyebrow||'Page photograph'} loading="lazy"/>:null
  const image=photo&&Object.keys(el("image")).length?<div className="studio-element studio-image-wrap" style={el("image")}>{photo}</div>:photo
  const bullets=section.bullets.split('\n').map(x=>x.trim()).filter(Boolean)
  if(['cards','accordion','centered'].includes(section.sectionType))return <section className={'cms-section cms-layout-'+section.sectionType+' '+background} key={section.id} style={style}><div className="cms-section-inner studio-element studio-container" style={el("container")}><span className="eyebrow studio-element" style={el("eyebrow")}>{section.eyebrow}</span><h2 className="studio-element" style={el("heading")}>{section.heading}</h2><Copy value={section.body} style={el("body")}/>{image}{bullets.length>0&&(section.sectionType==='accordion'?<div className="cms-accordion studio-element" style={el("columns")}>{bullets.map((item,i)=>{const separator=item.indexOf(' | ');return <details key={i}><summary>{separator>=0?item.slice(0,separator):item}</summary>{separator>=0&&<p>{item.slice(separator+3)}</p>}</details>})}</div>:<ul className={(section.sectionType==='cards'?'cms-card-grid':'cms-section-list')+' studio-element'} style={el("columns")}>{bullets.map((item,i)=>{const separator=item.indexOf(' | ');return <li key={i}>{section.sectionType==='cards'&&separator>=0?<><strong>{item.slice(0,separator)}</strong><span>{item.slice(separator+3)}</span></>:item}</li>})}</ul>)}<SectionButton label={section.buttonLabel} url={section.buttonUrl} dark={section.background==='dark'} style={el("button")}/></div></section>
  if(section.sectionType==='cta')return <section className={'cms-section cms-section-cta '+background} key={section.id} style={style}><div className="cms-section-inner studio-element studio-container" style={el("container")}><span className="eyebrow studio-element" style={el("eyebrow")}>{section.eyebrow}</span><h2 className="studio-element" style={el("heading")}>{section.heading}</h2><Copy value={section.body} style={el("body")}/><SectionButton label={section.buttonLabel} url={section.buttonUrl} dark={section.background==='dark'} style={el("button")}/></div></section>
  if(section.sectionType==='image_text'&&image)return <section className={'cms-section cms-section-split '+background} key={section.id} style={style}><div className={'cms-section-inner studio-element studio-container '+(section.imagePosition==='right'?'image-right':'image-left')} style={el('container')}>{image}<div className="cms-section-copy"><span className="eyebrow studio-element" style={el("eyebrow")}>{section.eyebrow}</span><h2 className="studio-element" style={el("heading")}>{section.heading}</h2><Copy value={section.body} style={el("body")}/>{bullets.length>0&&<ul className="detail-points studio-element" style={el("columns")}>{bullets.map((item,i)=><li key={i}>{item}</li>)}</ul>}<SectionButton label={section.buttonLabel} url={section.buttonUrl} dark={section.background==='dark'} style={el("button")}/></div></div></section>
  return <section className={'cms-section '+(section.sectionType==='callout'?'cms-section-callout ':'')+(section.sectionType==='feature_list'?'cms-section-features ':'')+background} key={section.id} style={style}><div className="cms-section-inner studio-element studio-container" style={el("container")}><span className="eyebrow studio-element" style={el("eyebrow")}>{section.eyebrow}</span><h2 className="studio-element" style={el("heading")}>{section.heading}</h2><Copy value={section.body} style={el("body")}/>{bullets.length>0&&<ul className="cms-section-list studio-element" style={el("columns")}>{bullets.map((item,i)=><li key={i}>{item}</li>)}</ul>}{image}<SectionButton label={section.buttonLabel} url={section.buttonUrl} dark={section.background==='dark'} style={el("button")}/></div></section>
 })}</div>
}
