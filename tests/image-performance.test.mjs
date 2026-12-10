import test from 'node:test'
import assert from 'node:assert/strict'
import {optimizedImage,imageSources,heroWidths,heroSizes} from '../src/imageDelivery.ts'
import {resourcesForPath,readPublicJson,clearPublicCache} from '../src/publicContent.ts'

const image='https://res.cloudinary.com/test/image/upload/v123/elfarm/gallery/photo.webp'
test('responsive delivery retains asset identity and caps width',()=>{
 assert.equal(optimizedImage(image,600),'https://res.cloudinary.com/test/image/upload/f_auto,q_auto,c_limit,w_600/v123/elfarm/gallery/photo.webp')
 assert.match(optimizedImage(image,9000),/w_1920\//)
 assert.match(optimizedImage(image,32,'auto:low'),/q_auto:low/)
 const sources=imageSources(image,heroWidths,heroSizes)
 assert.match(sources.srcSet,/480w/)
 assert.match(sources.srcSet,/1920w/)
 assert.equal(sources.sizes,'100vw')
})
test('external and already transformed images remain intact',()=>{
 for(const url of ['https://example.org/photo.webp','https://res.cloudinary.com/test/image/upload/s--signature--/elfarm/gallery/photo.webp','https://res.cloudinary.com/test/image/upload/w_600/elfarm/gallery/photo.webp',image+'?token=x','https://res.cloudinary.com/test/image/upload/other/photo.webp']){
  assert.equal(optimizedImage(url,600),url)
  assert.equal(imageSources(url,[320,600],'100vw').srcSet,undefined)
 }
})
test('route scoped fetches preserve settings and necessary content',()=>{
 assert.deepEqual(resourcesForPath('/'),['pages','website-settings','website-media','farms'])
 for(const [route,resource] of [['/gallery','gallery'],['/shop/12','products'],['/farms/pigs','farms'],['/knowledge/article','articles'],['/events','events']]){
  const result=resourcesForPath(route)
  assert.equal(result.length,4)
  assert.ok(result.includes(resource))
 }
 assert.equal(resourcesForPath('/horticulture').length,3)
 assert.ok(resourcesForPath('/unknown').includes('farms'))
})
test('public cache expires and refresh clears it; contact settings always fresh',async()=>{
 clearPublicCache()
 let calls=0, time=100
 const fetcher=async(url,options)=>{assert.equal(options.credentials,'omit');assert.equal(options.cache,'no-store');return new Response(JSON.stringify({results:[++calls]}))}
 const signal=new AbortController().signal
 const read=url=>readPublicJson(url,signal,fetcher,()=>time)
 const pages='https://example.org/cms-api/pages/'
 const settings='https://example.org/cms-api/website-settings/'
 assert.deepEqual(await read(pages),{results:[1]})
 assert.deepEqual(await read(pages),{results:[1]})
 time+=30001
 assert.deepEqual(await read(pages),{results:[2]})
 clearPublicCache()
 assert.deepEqual(await read(pages),{results:[3]})
 assert.deepEqual(await read(settings),{results:[4]})
 assert.deepEqual(await read(settings),{results:[5]})
})
test('failed and aborted requests are not cached',async()=>{
 clearPublicCache()
 const url='https://example.org/cms-api/gallery/'
 const controller=new AbortController()
 await assert.rejects(readPublicJson(url,controller.signal,async()=>new Response('',{status:503})))
 const fetcher=async()=>new Response(JSON.stringify({results:[]}))
 assert.deepEqual(await readPublicJson(url,controller.signal,fetcher),{results:[]})
 controller.abort()
 await assert.rejects(readPublicJson(url,controller.signal,fetcher),{name:'AbortError'})
})
