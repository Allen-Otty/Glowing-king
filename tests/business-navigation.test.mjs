import test from 'node:test'
import assert from 'node:assert/strict'
import { configuredBusinessDestination, catalogueCheckoutUrl, businessDestination, businessChatUrl, DEFAULT_WHATSAPP_CATALOGUE_URL, ELFARM_WHATSAPP_NUMBER } from '../src/whatsapp.ts'

test('contact opens the official business conversation with an enquiry', () => {
  const url = new URL(businessDestination('/contact'))
  assert.equal(url.hostname, 'wa.me')
  assert.equal(url.pathname, '/' + ELFARM_WHATSAPP_NUMBER)
  assert.match(url.searchParams.get('text'), /enquiry/)
  assert.equal(businessDestination('/contact/'), url.href)
})
test('catalogue uses WhatsApp Business rather than the local shop', () => {
  assert.equal(businessDestination('/shop'), DEFAULT_WHATSAPP_CATALOGUE_URL)
  assert.equal(businessDestination('/shop/', 'https://wa.me/c/254719728383'), DEFAULT_WHATSAPP_CATALOGUE_URL)
  assert.equal(businessDestination('/shop', 'https://example.com/fake'), DEFAULT_WHATSAPP_CATALOGUE_URL)
})
test('unrelated site navigation is not redirected', () => {
  for (const path of ['/about','/farms','/services','/events','/contact-us','/shop/12','https://example.com/contact']) assert.equal(businessDestination(path), undefined)
})
test('prefilled enquiry is properly encoded', () => {
  const message = 'Farm visit & training?'
  assert.equal(new URL(businessChatUrl(message)).searchParams.get('text'), message)
})

test('CMS number controls both chat and catalogue and rejects stale recipient',()=>{
 const settings={whatsapp_number:'254700000001',whatsapp_message:'Hello from the CMS',whatsapp_contact:true,whatsapp_catalogue:true}
 const chat=new URL(configuredBusinessDestination('/contact',settings))
 assert.equal(chat.pathname,'/254700000001')
 assert.equal(chat.searchParams.get('text'),'Hello from the CMS')
 assert.equal(configuredBusinessDestination('/shop',settings,'https://wa.me/c/254719728383'),'https://wa.me/c/254700000001')
 assert.equal(configuredBusinessDestination('/contact',{...settings,whatsapp_contact:false}),undefined)
 assert.equal(configuredBusinessDestination('/shop',{...settings,whatsapp_catalogue:false}),undefined)
 assert.match(catalogueCheckoutUrl([{name:'Maize',quantity:1}],settings.whatsapp_number),/^https:\/\/wa\.me\/254700000001\?/)
})
