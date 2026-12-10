// Route-scoped reads. Settings are deliberately excluded from the cache.
export function resourcesForPath(path:string){
 const segment=path.split('/').filter(Boolean)[0]||'home'
 const slug=['home','about','services','livestock','horticulture','animal-feeds','feed-production','farm-management','veterinary-support','extension','gallery','events','farms','knowledge','shop','contact','admin'].includes(segment)?segment:'home'
 const resources=['pages','website-settings','website-media']
 if(['home','farms'].includes(slug))resources.push('farms')
 if(slug==='knowledge')resources.push('articles')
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
 try {const parsed=new URL(url);return !parsed.username&&!parsed.password&&!parsed.hash&&/^\/(?:cms-api|api\/v1)\/(?:pages|website-media|gallery|farms|articles|events)\/$/.test(parsed.pathname)}catch{return false}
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
 if(allowed&&data&&typeof data==='object'&&(url.includes('/website-media/')?!Array.isArray(data):Array.isArray(data.results))){
  entries.delete(url)
  entries.set(url,{at:now(),data})
  if(entries.size>MAX_ENTRIES)entries.delete(entries.keys().next().value!)
 }
 return data
}
