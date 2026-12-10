import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {join} from 'node:path'
import {origin,publicPages,routeSeo} from '../src/seo.ts'

export const escapeHtml=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
export const safeImage=value=>{try{const u=new URL(value);return u.protocol==='https:'&&!u.username&&!u.password?u.href:''}catch{return ''}}
export function renderMetadata(template,path,page={},settings={},detail={}){
 const seo=routeSeo(path)
 const name=settings.business_name||'Ellfarm Agri-Ventures'
 const title=detail.title?detail.title+' | '+name:page.seo_title||(path==='/'?settings.seo_title:page.title)||seo.title
 const description=detail.description||page.seo_description||page.description||(path==='/'?settings.seo_description:'')||seo.description
 const image=safeImage(detail.image)||safeImage(page.hero_image)||safeImage(settings.social_image)||safeImage(settings.logo)
 const schema={'@context':'https://schema.org','@type':'LocalBusiness','@id':origin+'/#business',name,url:origin,address:{'@type':'PostalAddress',streetAddress:settings.address||'Mwibona Ward, Luanda, Vihiga County, Kenya',addressCountry:'KE'}}
 if(safeImage(settings.logo))schema.logo=safeImage(settings.logo)
 const meta=(key,value,property=false)=>'<meta '+(property?'property':'name')+'="'+key+'" content="'+escapeHtml(value)+'">'
 const tags=['<title>'+escapeHtml(title)+'</title>',meta('description',description),'<link rel="canonical" href="'+escapeHtml(seo.canonical)+'">',meta('robots',seo.noindex?'noindex, follow':'index, follow'),meta('og:type','website',true),meta('og:title',title,true),meta('og:description',description,true),meta('og:url',seo.canonical,true),meta('og:site_name',name,true),meta('twitter:card',image?'summary_large_image':'summary'),meta('twitter:title',title),meta('twitter:description',description)]
 if(image)tags.push(meta('og:image',image,true),meta('twitter:image',image))
 tags.push('<script id="business-schema" type="application/ld+json">'+JSON.stringify(schema).replace(/</g,'\\u003c')+'</script>')
 return template.replace(/<title>[\s\S]*?<\/title>/gi,'').replace(/<meta\s+(?:name="(?:description|robots|twitter:[^"]+)"|property="og:[^"]+")[^>]*>/gi,'').replace(/<link\s+rel="canonical"[^>]*>/gi,'').replace('</head>',()=>tags.join('\n')+'\n</head>')
}
const backend='https://glowing-king.onrender.com/api/v1/'
export async function collection(resource,fetcher=fetch){
 const deadline=Date.now()+12000;const result=[];let next=new URL(resource+'/',backend);const visited=new Set()
 while(next){
  if(next.origin!==new URL(backend).origin||next.pathname!==new URL(resource+'/',backend).pathname||next.username||next.password||visited.has(next.href)||visited.size>=20)throw Error('Invalid public collection pagination')
  visited.add(next.href)
  const response=await fetcher(next,{signal:AbortSignal.timeout(Math.max(1,Math.min(8000,deadline-Date.now()))),redirect:'error',headers:{Accept:'application/json'}})
  if(!response.ok)throw Error('CMS '+resource+' unavailable')
  const data=await response.json()
  if(!Array.isArray(data.results))throw Error('Invalid CMS collection')
  result.push(...data.results)
  next=data.next?new URL(data.next,next):null
 }
 return result
}
export async function generate({directory='dist',fetcher=fetch,online=true}={}){
 const template=await readFile(join(directory,'index.html'),'utf8')
 const safe=async(fn,fallback)=>{try{return await fn()}catch(error){console.warn('SEO snapshot fallback:',error.message);return fallback}}
 const [pages,settings,farms,articles]=online?await Promise.all([safe(()=>collection('pages',fetcher),[]),safe(async()=>{const r=await fetcher(backend+'website-settings/',{signal:AbortSignal.timeout(8000),redirect:'error'});if(!r.ok)throw Error('settings unavailable');return await r.json()},{}),safe(()=>collection('farms',fetcher),[]),safe(()=>collection('articles',fetcher),[])]):[[],{},[],[]]
 const routes=publicPages.map(([path])=>({path,page:pages.find(p=>p.slug===(path==='/'?'home':path.slice(1)))||{}}))
 for(const [prefix,rows] of [['farms',farms],['knowledge',articles]])for(const row of rows){
  if(typeof row.slug!=='string'||!/^([a-z0-9]+-)*[a-z0-9]+$/.test(row.slug))continue
  routes.push({path:'/'+prefix+'/'+row.slug,detail:{title:row.name||row.title,description:row.excerpt||row.description,image:row.image||row.cover_image}})
 }
 for(const route of routes){
  const destination=route.path==='/'?join(directory,'index.html'):join(directory,route.path.slice(1)+'.html')
  await mkdir(join(destination,'..'),{recursive:true})
  await writeFile(destination,renderMetadata(template,route.path,route.page,settings,route.detail))
 }
 const unique=[...new Set(routes.map(r=>r.path))]
 await writeFile(join(directory,'sitemap.xml'),'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+unique.map(path=>'  <url><loc>'+escapeHtml(origin+path)+'</loc></url>').join('\n')+'\n</urlset>\n')
 console.log('Generated '+unique.length+' public metadata snapshots')
}
if(process.argv[1]&&import.meta.url===new URL('file://'+process.argv[1]).href)await generate({online:process.env.VERCEL==='1'&&process.env.ELLFARM_SEO_OFFLINE!=='1'})
