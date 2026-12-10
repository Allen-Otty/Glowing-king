import { useEffect } from 'react'
import { Link as RouterLink, type LinkProps } from 'react-router-dom'
import { businessDestination } from './whatsapp'
import { useSiteData } from './siteData'

export function BusinessLink(props: LinkProps) {
  const {whatsappCatalogueUrl}=useSiteData()
  const href=typeof props.to==='string'?businessDestination(props.to,whatsappCatalogueUrl):undefined
  if(!href)return <RouterLink {...props}/>
  const {children,className,onClick,title,id}=props
  return <a href={href} className={className} onClick={onClick} title={title} id={id} aria-label={props['aria-label']} target="_blank" rel="noopener noreferrer">{children}</a>
}

export function WhatsAppDestination({kind}:{kind:'contact'|'catalogue'}) {
  const {whatsappCatalogueUrl}=useSiteData()
  const href=businessDestination(kind==='contact'?'/contact':'/shop',whatsappCatalogueUrl)!
  useEffect(()=>{window.location.replace(href)},[href])
  const label=kind==='contact'?'Chat on WhatsApp':'Browse WhatsApp Business catalogue'
  return <section className="section"><h1>{label}</h1><p>If WhatsApp does not open automatically, use the link below.</p><a className="button button-dark" href={href}>{label}</a></section>
}
