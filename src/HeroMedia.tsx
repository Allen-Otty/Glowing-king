import { imageSources, optimizedImage, heroWidths, heroSizes } from './imageDelivery'
import { useEffect, useState } from 'react'
import { motion, useReducedMotion, useScroll, useTransform } from 'framer-motion'
import type { CmsPage } from './siteData'

export function heroDesignClass(page?: CmsPage) {
 const controls=page?.heroStyle==='slideshow'||page?.heroStyle==='panorama'
 return 'hero refresh-hero hero-align-'+(page?.heroAlignment||'left')+' hero-height-'+(page?.heroHeight||'standard')+(controls?' has-media-controls':'')
}
export function HeroMedia({page,images}:{page?:CmsPage;images:(string|undefined)[]}) {
 const style=page?.heroStyle||'static'
 const slides=Array.from(new Set(images.filter((image):image is string=>Boolean(image))))
 const first=slides[0]
 useEffect(()=>{if(!first)return;const sources=imageSources(first,heroWidths,heroSizes);const link=document.createElement('link');link.rel='preload';link.as='image';link.href=sources.src;if(sources.srcSet)link.imageSrcset=sources.srcSet;if(sources.sizes)link.imageSizes=sources.sizes;link.fetchPriority='high';document.head.appendChild(link);return ()=>link.remove()},[first])
 const [index,setIndex]=useState(0)
 const [paused,setPaused]=useState(false)
 const [loaded,setLoaded]=useState<string[]>([])
 const [fallback,setFallback]=useState<string[]>([])
 const [broken,setBroken]=useState<string[]>([])
 const available=slides.filter(image=>!broken.includes(image))
 const count=available.length
 const active=count?index%count:0
 const reduceMotion=useReducedMotion()
 const {scrollY}=useScroll()
 const offset=useTransform(scrollY,[0,800],[0,64])
 const slideshow=style==='slideshow'&&count>1
 useEffect(()=>{
  if(!slideshow||paused||reduceMotion||!loaded.includes(available[active]))return
  const timer=window.setTimeout(()=>setIndex(i=>(i+1)%count),6500)
  return ()=>window.clearTimeout(timer)
 },[count,slideshow,paused,reduceMotion,active,available[active],loaded])
 const markBroken=(image:string)=>setBroken(old=>old.includes(image)?old:[...old,image])
 useEffect(()=>{
  if(!slideshow||paused||reduceMotion||!loaded.includes(available[active]))return
  const next=available[(active+1)%count]
  if(!next||loaded.includes(next))return
  const timer=window.setTimeout(()=>{
   const img=new Image();const sources=imageSources(next,heroWidths,heroSizes)
   img.fetchPriority='low';if(sources.sizes)img.sizes=sources.sizes;if(sources.srcSet)img.srcset=sources.srcSet;img.src=sources.src
  },1500)
  return ()=>window.clearTimeout(timer)
 },[slideshow,paused,reduceMotion,active,count,available[active],available[(active+1)%Math.max(count,1)],loaded])
 const [lastShown,setLastShown]=useState<string>()
 useEffect(()=>{if(loaded.includes(available[active]))setLastShown(available[active])},[available[active],loaded])
 const shown=loaded.includes(available[active])?available[active]:lastShown&&available.includes(lastShown)?lastShown:available[active]
 const visible=slideshow?available.filter((_,i)=>i===active||loaded.includes(available[i])):available.slice(0,1)
 return <><div className={'hero-media'+(paused?' hero-motion-paused':'')} aria-hidden="true">{visible.map((image)=><motion.img key={image} className={'hero-bg'+(style==='parallax'?' hero-parallax':style==='panorama'?' hero-panorama':'')+(slideshow?' hero-slide'+(image===shown?' is-active':''):'')} {...(fallback.includes(image)?{src:image}:imageSources(image,heroWidths,heroSizes))} alt="" decoding="async" fetchPriority={image===available[active]?'high':'low'} loading={image===available[active]?'eager':'lazy'} onLoad={()=>setLoaded(old=>old.includes(image)?old:[...old,image])} onError={()=>{if(!fallback.includes(image)&&optimizedImage(image,768)!==image)setFallback(old=>[...old,image]);else markBroken(image)}} style={style==='parallax'&&!reduceMotion?{y:offset}:undefined}/>)}</div>{slideshow?<div className="hero-media-controls" role="group" aria-label="Hero slideshow controls" onFocus={event=>{if(!event.currentTarget.contains(event.relatedTarget))setPaused(true)}}><button type="button" aria-label="Previous slide" onClick={()=>{setPaused(true);setIndex((active+count-1)%count)}}>‹</button>{available.map((_,i)=><button type="button" key={i} aria-label={'Show slide '+(i+1)} aria-pressed={i===active} onClick={()=>{setPaused(true);setIndex(i)}}>{i+1}</button>)}<button type="button" aria-label="Next slide" onClick={()=>{setPaused(true);setIndex((active+1)%count)}}>›</button>{!reduceMotion&&<button className="hero-motion-toggle" type="button" onClick={()=>setPaused(p=>!p)}>{paused?'Play':'Pause'}</button>}</div>:style==='panorama'&&!reduceMotion&&count>0?<div className="hero-media-controls"><button className="hero-motion-toggle" type="button" onClick={()=>setPaused(p=>!p)}>{paused?'Play panorama':'Pause panorama'}</button></div>:null}</>
}
