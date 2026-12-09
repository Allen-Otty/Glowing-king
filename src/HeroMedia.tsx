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
 const [index,setIndex]=useState(0)
 const [paused,setPaused]=useState(false)
 const [broken,setBroken]=useState<string[]>([])
 const available=slides.filter(image=>!broken.includes(image))
 const count=available.length
 const active=count?index%count:0
 const reduceMotion=useReducedMotion()
 const {scrollY}=useScroll()
 const offset=useTransform(scrollY,[0,800],[0,64])
 const slideshow=style==='slideshow'&&count>1
 useEffect(()=>{
  if(!slideshow||paused||reduceMotion)return
  const timer=window.setInterval(()=>setIndex(i=>(i+1)%count),6500)
  return ()=>window.clearInterval(timer)
 },[count,slideshow,paused,reduceMotion])
 const markBroken=(image:string)=>setBroken(old=>old.includes(image)?old:[...old,image])
 const visible=slideshow?available:available.slice(0,1)
 return <><div className={'hero-media'+(paused?' hero-motion-paused':'')} aria-hidden="true">{visible.map((image,i)=><motion.img key={image} className={'hero-bg'+(style==='parallax'?' hero-parallax':style==='panorama'?' hero-panorama':'')+(slideshow?' hero-slide'+(i===active?' is-active':''):'')} src={image} alt="" fetchPriority={i===0?'high':'low'} loading={i===active?'eager':'lazy'} onError={()=>markBroken(image)} style={style==='parallax'&&!reduceMotion?{y:offset}:undefined}/>)}</div>{slideshow?<div className="hero-media-controls" role="group" aria-label="Hero slideshow controls" onFocus={event=>{if(!event.currentTarget.contains(event.relatedTarget))setPaused(true)}}><button type="button" aria-label="Previous slide" onClick={()=>{setPaused(true);setIndex((active+count-1)%count)}}>‹</button>{available.map((_,i)=><button type="button" key={i} aria-label={'Show slide '+(i+1)} aria-pressed={i===active} onClick={()=>{setPaused(true);setIndex(i)}}>{i+1}</button>)}<button type="button" aria-label="Next slide" onClick={()=>{setPaused(true);setIndex((active+1)%count)}}>›</button>{!reduceMotion&&<button className="hero-motion-toggle" type="button" onClick={()=>setPaused(p=>!p)}>{paused?'Play':'Pause'}</button>}</div>:style==='panorama'&&!reduceMotion&&count>0?<div className="hero-media-controls"><button className="hero-motion-toggle" type="button" onClick={()=>setPaused(p=>!p)}>{paused?'Play panorama':'Pause panorama'}</button></div>:null}</>
}
