// Transform only unsigned, original Ellfarm Cloudinary assets. Other providers stay untouched.
export function optimizedImage(url:string,width:number,quality='auto'):string {
 try {
  const u=new URL(url)
  if(u.origin!=='https://res.cloudinary.com'||u.username||u.password||u.search||u.hash)return url
  if(!/^\/[^/]+\/image\/upload\/(?:v\d+\/)?elfarm\/(?:[\w.-]+\/)*[\w.-]+\.(?:webp|png|jpe?g)$/i.test(u.pathname))return url
  const w=Math.min(1920,Math.max(32,Math.round(width)))
  if(!Number.isFinite(w))return url
  const q=quality==='auto:low'?'auto:low':'auto'
  return url.replace('/image/upload/','/image/upload/f_auto,q_'+q+',c_limit,w_'+w+'/')
 }catch{return url}
}
export function imageSources(url:string,widths:readonly number[],sizes:string){
 const src=optimizedImage(url,widths[Math.floor(widths.length/2)])
 return {src,srcSet:src===url?undefined:widths.map(w=>optimizedImage(url,w)+' '+w+'w').join(', '),sizes:src===url?undefined:sizes}
}
export const heroSizes='100vw'
export const heroWidths=[480,768,1200,1600,1920] as const
export const cardSizes='(max-width: 680px) 90vw, (max-width: 1000px) 45vw, 360px'
export const cardWidths=[320,480,720,1080] as const
export const contentSizes='(max-width: 680px) 90vw, 55vw'
export const contentWidths=[480,768,1200,1600] as const
