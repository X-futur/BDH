// Five printable digits per 32-bit word. Skip '<' in script text.
export function decode85(text){
 const pad=text.charCodeAt(0)-48
 if(pad<0||pad>3||text.length%5!==1)throw Error('Invalid embedded asset')
 const bytes=new Uint8Array((text.length-1)/5*4)
 const view=new DataView(bytes.buffer)
 for(let i=1,j=0;i<text.length;j+=4){
  let word=0
  for(let k=0;k<5;k++){
   const ch=text.charCodeAt(i++)
   word=word*85+ch-(ch>60?34:33)
  }
  view.setUint32(j,word)
 }
 return bytes.subarray(0,bytes.length-pad)
}

// The GLB header and images stay intact. Only filter contiguous accessor data.
export function sections(id,bytes,visit){
 if(id==='dem'||id==='wood'){
  visit(128,bytes.length-128,4,id==='dem'?1:6,id==='dem'?2:0)
  return
 }
 if(!['model','branch','athlete','carpetMesh'].includes(id))return
 const jsonSize=new DataView(bytes.buffer,bytes.byteOffset).getUint32(12,true)
 const g=JSON.parse(new TextDecoder().decode(bytes.subarray(20,20+jsonSize)))
 const seen=new Set()
 for(const m of g.meshes)for(const p of m.primitives){
  for(const [key,index] of Object.entries({...p.attributes,indices:p.indices})){
   if(index==null)continue
   const a=g.accessors[index],v=g.bufferViews[a.bufferView]
   const width={5126:4,5125:4,5123:2}[a.componentType]
   const dims={VEC3:3,VEC2:2,SCALAR:1}[a.type]
   if(seen.has(a.bufferView)||v.byteStride||a.byteOffset||v.byteLength!==a.count*width*dims)continue
   seen.add(a.bufferView)
   const offset=28+jsonSize+(v.byteOffset||0)
   let order=key==='indices'?1:key==='NORMAL'?0:2
   if(id==='model'&&key==='POSITION'&&m.name.startsWith('BDH |')&&a.count===901*901)order='dem'
   if(id==='model'&&key==='NORMAL'&&/^(Piste |雪肩)/.test(m.name))order='recompute'
   visit(offset,v.byteLength,width,dims,order)
  }
 }
}

// Work on the integer bit patterns, never round floating-point geometry.
export function restore(id,bytes,dem){
 let scratch=new Uint8Array()
 sections(id,bytes,(offset,size,width,dims,order)=>{
  if(order==='recompute')return
  const Word=width===2?Uint16Array:Uint32Array
  const words=new Word(bytes.buffer,bytes.byteOffset+offset,size/width)
  const fromDEM=order==='dem'
  if(fromDEM)order=2
  if(scratch.length<size)scratch=new Uint8Array(size)
  scratch.set(bytes.subarray(offset,offset+size))
  const count=words.length/dims
  for(let c=0;c<dims;c++){
   if(c===1&&fromDEM){
    const heights=new Uint32Array(dem.buffer,dem.byteOffset,dem.length)
    for(let y=0;y<901;y++)for(let x=0;x<901;x++)
     words[3*(y*901+x)+1]=heights[(900-y)*901+x]
    continue
   }
   let prev=0,diff=0
   for(let i=0,j=c*count*width;i<count;i++,j++){
    let n=scratch[j]|scratch[j+count]<<8
    if(width===4)n|=scratch[j+2*count]<<16|scratch[j+3*count]<<24
    if(order){
     n=(n>>>1)^-(n&1)
     if(order===2)n=diff=diff+n|0
     n=prev=prev+n|0
    }
    words[i*dims+c]=n
   }
  }
 })
 return bytes
}
