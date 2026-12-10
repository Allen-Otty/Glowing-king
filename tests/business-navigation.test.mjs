import test from 'node:test'
import assert from 'node:assert/strict'
import { businessDestination, businessChatUrl, DEFAULT_WHATSAPP_CATALOGUE_URL, ELFARM_WHATSAPP_NUMBER } from '../src/whatsapp.ts'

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
