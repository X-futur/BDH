// Reconcile overlapping piste elevations in the copy embedded in Terrain.html.
// Use a sparse 2 m grid keyed by route, not by vertex density (moguls are denser).
module.exports=function joinSnow(buf){
 const len=buf.readUInt32LE(12),g=JSON.parse(buf.subarray(20,20+len))
 const layers=[],grid=new Map(),stride=8192
 const key=(x,z)=>Math.round(x*.5)*stride+Math.round(z*.5)
 let id=0
 for(const node of g.nodes){
  const match=/^Piste (\d+)/.exec(node.name)
  if(!match&&!node.name.startsWith('雪肩'))continue
  if(match)id=Number(match[1])
  const prim=g.meshes[node.mesh].primitives[0]
  const a=g.accessors[prim.attributes.POSITION],v=g.bufferViews[a.bufferView]
  const xyz=new Float32Array(buf.buffer,buf.byteOffset+28+len+v.byteOffset,3*a.count)
  layers.push({id,xyz,a})
  if(!match)continue
  for(let n=0;n<xyz.length;n+=3){
   const k=key(xyz[n],xyz[n+2])
   let samples=grid.get(k)
   if(!samples)grid.set(k,samples=[])
   let entry=samples.find(t=>t.id===id)
   if(!entry)samples.push(entry={id,sum:0,count:0})
   entry.sum+=xyz[n+1];entry.count++
  }
 }
 // A halo blends a crossing into each approach. Keep small-scale relief away
 // from overlaps and let both surfaces converge on the same neighbourhood mean.
 const halo=new Map()
 for(const [k,samples] of grid){
  let y=0
  for(const t of samples)y+=t.sum/t.count
  const mean=y/samples.length
  for(let i=-6;i<=6;i++)for(let j=-6;j<=6;j++){
   const r=i*i+j*j
   if(r>36)continue
   const bin=k+stride*i+j
   let out=halo.get(bin)
   if(!out)halo.set(bin,out={y:0,w:0,id:samples[0].id,dist:Infinity,near:Infinity})
   const w=Math.exp(-r/8)
   out.y+=w*mean;out.w+=w
   if(samples.length>1)out.dist=Math.min(out.dist,r)
   if(out.id===samples[0].id)out.near=Math.min(out.near,r)
   else if(r<out.near){
    out.dist=Math.min(out.dist,out.near);out.near=r;out.id=samples[0].id
   }else out.dist=Math.min(out.dist,r)
  }
 }
 function smooth(k,id,h){
  const cell=halo.get(k)
  if(!cell)return h
  const distance=Math.sqrt(cell.id===id?cell.dist:cell.near)
  const t=Math.min(1,Math.max(0,(6-distance)/4))
  return h+(cell.y/cell.w-h)*t*t*(3-2*t)
 }
 for(const {id,xyz,a} of layers){
  for(let n=0;n<xyz.length;n+=3){
   const x=xyz[n]/2,z=xyz[n+2]/2,u=x-Math.floor(x),v=z-Math.floor(z)
   const k=Math.floor(x)*stride+Math.floor(z),h=xyz[n+1]
   const mix=k=>(1-u)*smooth(k,id,h)+u*smooth(k+stride,id,h)
   xyz[n+1]=(1-v)*mix(k)+v*mix(k+1)
   a.min[1]=Math.min(a.min[1],xyz[n+1]);a.max[1]=Math.max(a.max[1],xyz[n+1])
  }
 }
 const body=Buffer.from(JSON.stringify(g).padEnd(len,' '))
 const size=(body.length+3)&~3
 const out=Buffer.alloc(buf.length+size-len,32)
 buf.copy(out,0,0,20);body.copy(out,20);buf.copy(out,20+size,20+len)
 out.writeUInt32LE(out.length,8);out.writeUInt32LE(size,12)
 return out
}
