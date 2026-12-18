const {sections,restore,decode85}=require('./terrain-codec.mjs')
const fs=require('node:fs'),z=require('node:zlib')

function encode85(buf){
 const pad=(4-buf.length%4)%4
 const source=Buffer.concat([buf,Buffer.alloc(pad)])
 const out=Buffer.alloc(1+source.length/4*5)
 out[0]=48+pad
 for(let i=0,j=1;i<source.length;i+=4,j+=5){
  let word=source.readUInt32BE(i)
  for(let k=4;k>=0;k--){
   const digit=word%85
   out[j+k]=digit+(digit>=27?34:33)
   word=Math.floor(word/85)
  }
 }
 return out.toString('ascii')
}

module.exports=function pack(id,input){
 const bytes=Buffer.from(input)
 sections(id,input,(offset,size,width,dims,order)=>{
  if(order==='recompute'){
   // snowboard.js always calls computeVertexNormals() before the first frame.
   input.fill(0,offset,offset+size)
   bytes.fill(0,offset,offset+size)
   return
  }
  const Word=width===2?Uint16Array:Uint32Array
  const words=new Word(input.buffer,input.byteOffset+offset,size/width)
  const count=words.length/dims
  const fromDEM=order==='dem'
  if(fromDEM)order=2
  for(let c=0;c<dims;c++){
   let prev=0,lastDelta=0
   const start=offset+c*count*width
   if(c===1&&fromDEM){
    bytes.fill(0,start,start+count*width)
    continue
   }
   for(let i=0;i<count;i++){
    const word=words[i*dims+c]
    let n=word
    if(order){
     const delta=word-prev|0
     n=order===2?delta-lastDelta|0:delta
     if(width===2)n=n<<16>>16
     n=(n<<1)^(n>>31)
     lastDelta=delta
     prev=word
    }
    for(let b=0;b<width;b++)bytes[start+i+b*count]=n>>>(b*8)
   }
  }
 })
 const zipped=z.gzipSync(bytes,{level:9})
 const dem=id==='model'?new Uint32Array(fs.readFileSync('assets/terrain.npy').buffer,128):null
 const encoded=encode85(zipped)
 const restored=restore(id,z.gunzipSync(decode85(encoded)),dem)
 if(!restored.equals(input))throw Error('Lossless check failed: '+id)
 console.log(id,input.length,zipped.length)
 return encoded
}
