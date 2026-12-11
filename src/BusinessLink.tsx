import { useEffect } from 'react'
import { Link as RouterLink, type LinkProps } from 'react-router-dom'
import { configuredBusinessDestination } from './whatsapp'
import { useSiteData } from './siteData'

export function BusinessLink(props: LinkProps) {
 const {settings,settingsState,whatsappCatalogueUrl}=useSiteData()
 const href=(settingsState==='ready'||settingsState==='static')&&typeof props.to==='string'?configuredBusinessDestination(props.to,settings,whatsappCatalogueUrl):undefined
 if(!href)return <RouterLink {...props}/>
 const {children,className,onClick,title,id,style}=props
 return <a href={href} className={className} style={style} onClick={onClick} title={title} id={id} aria-label={props['aria-label']} target="_blank" rel="noopener noreferrer">{children}</a>
}

export function WhatsAppDestination({kind}:{kind:'contact'|'catalogue'}) {
 const {settings,settingsState,whatsappCatalogueUrl,refresh}=useSiteData()
 const href=(settingsState==='ready'||settingsState==='static')?configuredBusinessDestination(kind==='contact'?'/contact':'/shop',settings,whatsappCatalogueUrl):undefined
 useEffect(()=>{if(href)window.location.replace(href)},[href])
 const label=kind==='contact'?'Chat on WhatsApp':'Browse WhatsApp Business catalogue'
 return <section className="section"><h1>{label}</h1>{href?<><p>If WhatsApp does not open automatically, use the link below.</p><a className="button button-dark" href={href}>{label}</a></>:settingsState==='error'?<><p role="alert">Business contact settings are temporarily unavailable.</p><button className="button button-dark" onClick={refresh}>Retry</button></>:<p role="status">Loading business settings…</p>}</section>
}
