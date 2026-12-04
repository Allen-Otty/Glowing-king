/** Public click-to-chat link. No WhatsApp API credentials or automated message sending. */
export function normalizeWhatsAppNumber(value: string | undefined): string | null {
  const raw = (value || '').trim()
  if (!/^\+?[\d\s()-]+$/.test(raw)) return null
  const digits = raw.replace(/[^\d]/g, '')
  // An explicitly configured international number, not a local 07... number.
  return /^[1-9]\d{7,14}$/.test(digits) ? digits : null
}
export function whatsappQuoteUrl(number: string | undefined, items: ReadonlyArray<{name: string; quantity: number}>): string | null {
  const recipient = normalizeWhatsAppNumber(number)
  if (!recipient || !items.length || items.some(item => !item.name.trim() || !Number.isSafeInteger(item.quantity) || item.quantity <= 0)) return null
  const lines = items.map(item => `- ${item.name} × ${item.quantity}`)
  const message = [
    'Hello Elfarm Agro Ventures,',
    '',
    'I would like a quotation for:',
    ...lines,
    '',
    'Please confirm prices, availability and delivery options.',
    '',
    'Name: ',
    'Town / county: ',
    '',
    'Thank you!'
  ].join('\n')
  return 'https://wa.me/' + recipient + '?text=' + encodeURIComponent(message)
}

/** Confirmed public business recipient. Catalogue checkout must always reach Elfarm. */
export const ELFARM_WHATSAPP_NUMBER = '254719728383'
export function catalogueCheckoutUrl(items: ReadonlyArray<{name: string; quantity: number}>): string | null {
  return whatsappQuoteUrl(ELFARM_WHATSAPP_NUMBER, items)
}

/** Accept only secure links hosted by WhatsApp for catalogue/product sharing. */
export function normalizeWhatsAppShareUrl(value: string | undefined): string | undefined {
  if (!value?.trim()) return undefined
  try {
    const url = new URL(value.trim())
    const host = url.hostname.toLowerCase()
    const trustedHost = host === 'wa.me' || host === 'whatsapp.com' || host.endsWith('.whatsapp.com')
    if (url.protocol !== 'https:' || !trustedHost || url.username || url.password || url.port || url.hash) return undefined
    return url.toString()
  } catch {
    return undefined
  }
}
