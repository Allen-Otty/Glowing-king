import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowUpRight, CheckCircle2 } from 'lucide-react'
import { enquiryLink } from '../data'
import { SitePhoto } from '../siteData'

const photo = (id: string) => 'https://images.unsplash.com/' + id + '?auto=format&fit=crop&w=1200&q=85'
function Intro({tag,title,desc}:{tag:string,title:string,desc:string}) {
  return <section className="page-intro"><span className="eyebrow">{tag}</span><h1>{title}</h1><p>{desc}</p></section>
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
 return <><Intro tag={item.tag} title={item.title} desc={item.desc}/><section className="split-section section"><SitePhoto slot={"service:"+({feeds:"animal-feeds",veterinary:"veterinary-support",management:"farm-management"}[kind as "feeds"|"veterinary"|"management"]||kind)} className="detail-photo" alt={item.tag}/><div><span className="eyebrow">HOW WE CAN SUPPORT</span><h2>Good decisions begin with <em>useful support.</em></h2><p>Talk to our team in Luanda, Vihiga County about your farm, production goals and the support you need.</p><ul className="detail-points">{item.points.map(point=><li key={point}><CheckCircle2 size={17}/>{point}</li>)}</ul><Link to="/contact" className="button button-dark">Discuss this service <ArrowUpRight size={16}/></Link></div></section></>
}
const galleryItems=[['Horticulture','photo-1416879595882-3373a0480b5b'],['Farm landscapes','photo-1500382017468-9049fed747ef'],['Livestock','photo-1472396961693-142e6e269027'],['Farm learning','photo-1523742813662-2a78c3f9f6a9'],['Growing systems','photo-1500937386664-56d1dfef3854']]
export function Gallery() {
 const [category,setCategory]=useState('All')
 const items=galleryItems.filter(g=>category==='All'||g[0]===category)
 return <><Intro tag="GALLERY" title="A closer look at agriculture in action." desc="A visual collection for Elfarm's work, learning activities and agricultural themes. The gallery is organised around local crop, livestock, feed and farmer-learning themes. Approved photographs from Elfarm activities will replace these temporary visual references."/><section className="section gallery-section"><div className="filters gallery-filters">{['All',...galleryItems.map(g=>g[0])].map(c=><button key={c} className={category===c?'active':''} onClick={()=>setCategory(c)}>{c}</button>)}</div><div className="gallery-grid">{items.map((g,i)=><figure key={g[0]}><img src={photo(g[1])} alt={g[0]}/><figcaption><span>0{i+1}</span><b>{g[0]}</b></figcaption></figure>)}</div><p className="small-note">These are illustrative stock photographs, not a representation of Elfarm-owned projects.</p></section></>
}
export function Events() {
 return <><Intro tag="FARMER EDUCATION & VISITS" title="Learn together. Put knowledge to work." desc="Elfarm offers individual and community-level extension education, farm visits and consultations. Contact us about current arrangements."/><section className="split-section section"><SitePhoto slot="service:extension" className="detail-photo" alt="Farmer education"/><div><span className="eyebrow">FARMER SUPPORT</span><h2>Request a <em>learning visit.</em></h2><p>Discuss livestock, horticulture or farm management with our team. No event dates have been confirmed.</p><a className="button button-dark" href={enquiryLink('Farmer training or farm visit enquiry','Name: \nContact: \nTopic: \nPreferred date: ')}>Enquire by email <ArrowUpRight size={16}/></a></div></section></>
}
