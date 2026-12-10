import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {routeSeo,publicPages,origin} from '../src/seo.ts'
const read=p=>readFileSync(new URL('../'+p,import.meta.url),'utf8')
test('robots is plain text, references sitemap and excludes staff routes',()=>{
 const robots=read('public/robots.txt')
 assert.match(robots,/^User-agent: \*/m)
 assert.match(robots,/^Disallow: \/admin/m)
 assert.ok(robots.includes('Sitemap: '+origin+'/sitemap.xml'))
 assert.ok(!robots.includes('<html'))
})
test('sitemap and llms advertise public pages only',()=>{
 const sitemap=read('public/sitemap.xml'),llms=read('public/llms.txt')
 assert.match(sitemap,/<urlset xmlns=/)
 assert.match(llms,/^# Ellfarm Agri-Ventures/)
 for(const [path] of publicPages){assert.ok(sitemap.includes('<loc>'+origin+path+'</loc>'));assert.ok(llms.includes('('+origin+path+')'))}
 assert.ok(!sitemap.includes('/admin'))
 assert.ok(!sitemap.includes('/shop'))
})
test('routing does not return SPA HTML to discovery requests',()=>{
 const config=JSON.parse(read('vercel.json'))
 const paths=['/robots.txt','/sitemap.xml','/llms.txt','/.well-known/ard.json','/.well-known/ai-catalog.json','/ard.json','/.well-known/agent-resources.json','/missing.js']
 const spa=config.rewrites.filter(r=>r.destination==='/index.html')
 for(const route of spa){
  const regex=new RegExp('^'+route.source.replace(/:\w+\(([^)]+)\)/g,'($1)').replace(/:\w+/g,'[^/]+')+'$')
  for(const path of paths)assert.ok(!regex.test(path),path)
 }
 assert.equal(config.rewrites.filter(r=>r.source.startsWith('/cms-api/')).length,8)
})
test('canonical metadata excludes queries, unknown routes and redirects',()=>{
 assert.equal(routeSeo('/horticulture/').canonical,origin+'/horticulture')
 assert.equal(routeSeo('/horticulture').noindex,false)
 assert.notEqual(routeSeo('/horticulture').title,routeSeo('/livestock').title)
 assert.equal(routeSeo('/shop').noindex,true)
 assert.equal(routeSeo('/contact').noindex,true)
 assert.equal(routeSeo('/admin').noindex,true)
 assert.equal(routeSeo('/missing').noindex,true)
 assert.equal(routeSeo('/knowledge/example').canonical,origin+'/knowledge/example')
})
test('secondary pages are lazy and the shell retains accessible navigation',()=>{
 const app=read('src/App.tsx')
 assert.match(app,/lazy\(\(\)=>import\('\.\/SecondaryPages'\)/)
 assert.match(app,/aria-controls="primary-navigation"/)
 assert.match(app,/href="#main-content"/)
 assert.match(app,/configuredBusinessDestination/)
})
