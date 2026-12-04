import test from 'node:test'
import assert from 'node:assert/strict'
import {normalizeWhatsAppNumber, whatsappQuoteUrl, catalogueCheckoutUrl, ELFARM_WHATSAPP_NUMBER, normalizeWhatsAppShareUrl} from '../src/whatsapp.ts'

test('normalizes international number without guessing local country code', () => {
 assert.equal(normalizeWhatsAppNumber('+254 712 345 678'), '254712345678')
 assert.equal(normalizeWhatsAppNumber('254712345678'), '254712345678')
 for(const v of ['', undefined, '0712345678', 'API_KEY', 'https://evil.example', '2547?text=bad']) assert.equal(normalizeWhatsAppNumber(v), null)
})
test('quote includes all products and exact quantities and stays on WhatsApp', () => {
 const url = new URL(whatsappQuoteUrl('254712345678', [{name:'Seeds & seedlings',quantity:2},{name:'Dairy goats',quantity:1}]))
 assert.equal(url.origin,'https://wa.me')
 assert.equal(url.pathname,'/254712345678')
 const message = url.searchParams.get('text')
 assert.ok(message.includes('Seeds & seedlings × 2'))
 assert.ok(message.includes('Dairy goats × 1'))
 assert.ok(message.includes('prices, availability and delivery'))
 assert.ok(message.includes('Town / county:'))
})
test('refuses missing recipient, empty selection and invalid quantities', () => {
 assert.equal(whatsappQuoteUrl(undefined,[{name:'Seeds',quantity:1}]),null)
 assert.equal(whatsappQuoteUrl('254712345678',[]),null)
 assert.equal(whatsappQuoteUrl('254712345678',[{name:'Seeds',quantity:0}]),null)
})

test('catalogue checkout always targets the owner-confirmed public number without environment configuration', () => {
 const url = new URL(catalogueCheckoutUrl([{name:'Animal feeds',quantity:1},{name:'Seeds',quantity:1}]))
 assert.equal(ELFARM_WHATSAPP_NUMBER,'254719728383')
 assert.equal(url.origin,'https://wa.me')
 assert.equal(url.pathname,'/254719728383')
 assert.ok(url.searchParams.get('text').includes('Animal feeds × 1'))
 assert.ok(url.searchParams.get('text').includes('Seeds × 1'))
 assert.equal(catalogueCheckoutUrl([]),null)
})

test('accepts only secure WhatsApp catalogue/product share links', () => {
 assert.equal(normalizeWhatsAppShareUrl('https://wa.me/c/254719728383'), 'https://wa.me/c/254719728383')
 assert.equal(normalizeWhatsAppShareUrl('https://api.whatsapp.com/send?phone=254719728383'), 'https://api.whatsapp.com/send?phone=254719728383')
 assert.equal(normalizeWhatsAppShareUrl('http://wa.me/c/example'), undefined)
 assert.equal(normalizeWhatsAppShareUrl('https://evil.example/catalog'), undefined)
 assert.equal(normalizeWhatsAppShareUrl('https://user:pass@wa.me/c/example'), undefined)
})
