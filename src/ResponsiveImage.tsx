import { useState, type ImgHTMLAttributes } from 'react'
import { imageSources, optimizedImage, contentWidths, contentSizes } from './imageDelivery'
type Props=Omit<ImgHTMLAttributes<HTMLImageElement>,'src'|'srcSet'|'sizes'> & {src:string;widths?:readonly number[];sizes?:string;progressive?:boolean}
export function ResponsiveImage({src,widths=contentWidths,sizes=contentSizes,progressive=true,onError,onLoad,style,...props}:Props){
 const [loaded,setLoaded]=useState('')
 const [fallback,setFallback]=useState('')
 const original=fallback===src
 const sources=original?{src}:imageSources(src,widths,sizes)
 const preview=optimizedImage(src,32,'auto:low')
 // Only use the extra tiny request for eager images, never defeat native lazy loading.
 const placeholder=progressive&&props.loading==='eager'&&loaded!==src&&!original&&preview!==src
 return <img {...props} {...sources} decoding="async" style={{...style,...(placeholder?{backgroundImage:'url("'+preview.replace(/["\\]/g,'')+'")',backgroundSize:'cover',backgroundPosition:'center'}:{})}} onLoad={e=>{setLoaded(src);onLoad?.(e)}} onError={e=>{if(!original&&sources.src!==src)setFallback(src);else onError?.(e)}}/>
}
