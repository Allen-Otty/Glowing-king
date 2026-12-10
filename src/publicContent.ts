// Route-scoped reads. Settings are deliberately excluded from the cache.
export function resourcesForPath(path:string){
 const slug=path.split('/').filter(Boolean)[0]||'home'
 const resources=['pages','website-settings','website-media']
 if(['home','farms'].includes(slug))resources.push('farms')
 if(['home','knowledge'].includes(slug))resources.push('articles')
 if(slug==='gallery')resources.push('gallery')
 if(slug==='events')resources.push('events')
 if(slug==='shop')resources.push('products')
 return resources
}
const TTL=30_000
const MAX_ENTRIES=80
const entries=new Map<string,{at:number;data:unknown}>()
export function clearPublicCache(){entries.clear()}
function cacheable(url:string){
 try {return /\/(?:pages|website-media|gallery|farms|articles|events)\/$/.test(new URL(url).pathname)}catch{return false}
}
export async function readPublicJson(url:string,signal:AbortSignal,fetcher:typeof fetch=fetch,now:()=>number=Date.now){
 if(signal.aborted)throw new DOMException('Aborted','AbortError')
 const allowed=cacheable(url)
 const hit=allowed?entries.get(url):undefined
 if(hit&&now()-hit.at<TTL)return hit.data as any
 const response=await fetcher(url,{signal,cache:'no-store',credentials:'omit',headers:{Accept:'application/json'}})
 if(!response.ok)throw Error('Website data unavailable (HTTP '+response.status+')')
 const data=await response.json()
 if(signal.aborted)throw new DOMException('Aborted','AbortError')
 if(allowed&&data&&typeof data==='object'){
  entries.delete(url)
  entries.set(url,{at:now(),data})
  if(entries.size>MAX_ENTRIES)entries.delete(entries.keys().next().value!)
 }
 return data
}
