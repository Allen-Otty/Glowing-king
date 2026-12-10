import test from 'node:test'
import assert from 'node:assert/strict'
import {mkdtemp,writeFile,readFile,rm} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {renderMetadata,generate,collection} from '../scripts/prerender.mjs'
const template='<html><head><title>Old</title><meta name="description" content="old"><link rel="canonical" href="/"><meta property="og:title" content="old"></head><body><div id="root"></div><script src="/assets/app.js"></script></body></html>'
test('metadata is present without running React, escaped and not duplicated',()=>{
 const html=renderMetadata(template,'/about',{seo_title:'Farm <script>alert(1)</script>',seo_description:'"Farm" & crops',hero_image:'https://res.cloudinary.com/demo/image/upload/farm.jpg'},{business_name:'</script><script>alert(1)</script>'})
 assert.match(html,/<title>Farm &lt;script&gt;/)
 assert.match(html,/&quot;Farm&quot; &amp; crops/)
 assert.equal((html.match(/<title>/g)||[]).length,1)
 assert.equal((html.match(/property="og:title"/g)||[]).length,1)
 assert.match(html,/name="twitter:image"/)
 assert.ok(!html.includes('</script><script>alert(1)'))
 assert.ok(html.includes('/assets/app.js'))
})
test('unsafe image URLs are not advertised',()=>{
 const html=renderMetadata(template,'/',{hero_image:'javascript:alert(1)'},{logo:'https://user:secret@example.com/x'})
 assert.ok(!html.includes('javascript:'))
 assert.ok(!html.includes('secret'))
 assert.ok(!html.includes('property="og:image"'))
})
test('offline build always emits static page metadata and sitemap',async()=>{
 const directory=await mkdtemp(join(tmpdir(),'ellfarm-seo-'))
 try{
  await writeFile(join(directory,'index.html'),template)
  await generate({directory,online:false})
  assert.match(await readFile(join(directory,'horticulture.html'),'utf8'),/Horticulture \| Ellfarm/)
  assert.match(await readFile(join(directory,'sitemap.xml'),'utf8'),/\/horticulture<\/loc>/)
 }finally{await rm(directory,{recursive:true,force:true})}
})
test('online build uses published CMS routes, rejects path traversal',async()=>{
 const directory=await mkdtemp(join(tmpdir(),'ellfarm-seo-'))
 try{
  await writeFile(join(directory,'index.html'),template)
  const fetcher=async url=>{
   const path=new URL(url).pathname
   const data=path.endsWith('/website-settings/')?{business_name:'Ellfarm',logo:'https://example.org/logo.png'}:{results:path.endsWith('/pages/')?[{slug:'home',seo_title:'CMS home'}]:path.endsWith('/farms/')?[{slug:'piggery',name:'Pigs',description:'Farm profile'},{slug:'../private',name:'Invalid'}]:[],next:null}
   return new Response(JSON.stringify(data))
  }
  await generate({directory,fetcher})
  assert.match(await readFile(join(directory,'index.html'),'utf8'),/<title>CMS home<\/title>/)
  assert.match(await readFile(join(directory,'farms/piggery.html'),'utf8'),/<title>Pigs \| Ellfarm<\/title>/)
  const sitemap=await readFile(join(directory,'sitemap.xml'),'utf8')
  assert.match(sitemap,/\/farms\/piggery<\/loc>/)
  assert.ok(!sitemap.includes('private'))
 }finally{await rm(directory,{recursive:true,force:true})}
})
test('pagination cannot request an unrelated service',async()=>{
 let calls=0
 await assert.rejects(collection('pages',async()=>{calls++;return new Response(JSON.stringify({results:[],next:'https://example.org/private'}))}),/Invalid public collection/)
 assert.equal(calls,1)
})
