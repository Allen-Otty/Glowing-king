import type {CSSProperties} from 'react'
const numeric:Record<string,[number,number]>={width:[1,1200],height:[1,800],padding:[0,120],margin:[0,120],radius:[0,100],border:[0,12],fontSize:[10,96],gap:[0,100],weight:[100,900]}
const colors=['color','background','borderColor','hoverColor','hoverBackground']
const choices:Record<string,string[]>={align:['left','center','right'],fit:['cover','contain'],font:['Arial','Georgia','Verdana','DM Sans','Playfair Display',"Inter","Poppins","Montserrat","Manrope","Lora","Roboto","Open Sans","Nunito","Lato","Work Sans","Oswald","Raleway","Libre Baskerville","Cormorant Garamond"],direction:['row','column']}
const css:Record<string,string>={radius:'border-radius',border:'border-width',fontSize:'font-size',weight:'font-weight',borderColor:'border-color',hoverColor:'hover-color',hoverBackground:'hover-background',align:'text-align',fit:'object-fit',font:'font-family',direction:'flex-direction'}
const record=(x:unknown):Record<string,unknown>=>x&&typeof x==='object'&&!Array.isArray(x)?x as Record<string,unknown>:{}
export function elementStyle(raw:unknown,element:string):CSSProperties{
 const source=record(record(record(raw).elements)[element]);const out:Record<string,string>={}
 for(const device of ['desktop','tablet','mobile']){
  for(const [key,value] of Object.entries(record(source[device]))){
   let val:string
   if(numeric[key]&&typeof value==='number'&&Number.isInteger(value)&&value>=numeric[key][0]&&value<=numeric[key][1])val=String(value)+(key==='weight'?'':'px')
   else if(colors.includes(key)&&typeof value==='string'&&/^#[0-9a-f]{6}$/i.test(value))val=value
   else if(typeof value==='string'&&(choices[key]?.includes(value)||(key==='font'&&/^Custom [A-Za-z0-9 ]{1,50}$/.test(value))))val=value
   else continue
   out['--el-'+device+'-'+(css[key]||key)]=val
  }
 }
 return out as CSSProperties
}
