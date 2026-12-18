// Run from terrain/: node rider/contact.cjs [trail index] [metres]
const fs=require('fs'),path=require('path'),assert=require('node:assert/strict')
const {buildSync}=require('esbuild')
const lib=buildSync({stdin:{contents:`
 export * as T from 'three'
 export {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
 export {follow} from './rider/follow.js'
 `,resolveDir:process.cwd()},bundle:true,platform:'node',write:false}).outputFiles[0].text
const api={}
new Function('module',lib)(api)
const {T,GLTFLoader,follow}=api.exports
global.document={body:{dataset:{},classList:{contains:()=>false}},createElement:()=>({getContext:()=>({
 createRadialGradient:()=>({addColorStop(){}}),fillRect(){}
})})}
const routes=require('../assets/ride.json').trails
const buf=require('./join-snow.cjs')(fs.readFileSync('Beidahu.glb'))
const len=buf.readUInt32LE(12),json=JSON.parse(buf.subarray(20,20+len))
function attr(k){
 const a=json.accessors[k],v=json.bufferViews[a.bufferView],n=a.type==='VEC3'?3:1
 const C={5126:Float32Array,5125:Uint32Array,5123:Uint16Array}[a.componentType]
 return new T.BufferAttribute(new C(buf.buffer,buf.byteOffset+28+len+(v.byteOffset||0)+(a.byteOffset||0),a.count*n),n)
}
const pistes=new Map(),surfaces=[]
for(const node of json.nodes){
 const m=/^Piste (\d+)/.exec(node.name)
 if(!m&&!node.name.startsWith('雪肩')&&!node.name.startsWith('BDH |'))continue
 const p=json.meshes[node.mesh].primitives[0]
 const g=new T.BufferGeometry().setAttribute('position',attr(p.attributes.POSITION)).setIndex(attr(p.indices))
 const o=new T.Mesh(g);o.name=node.name;surfaces.push(o)
 if(m)pistes.set(routes[m[1]-1],o)
}
// Independent ray test: bucket faces by their centroid and bounding radius in XZ.
const cells=new Map(),cell=x=>Math.floor(x/5)
for(const o of surfaces){
 const {index,attributes:{position:p}}=o.geometry
 if(o.name.startsWith('BDH'))continue
 for(let i=0;i<index.count;i+=3){
  const a=index.getX(i),b=index.getX(i+1),c=index.getX(i+2)
  const x=p.getX(a),y=p.getX(b),z=p.getX(c),u=p.getZ(a),v=p.getZ(b),w=p.getZ(c)
  for(let m=cell(Math.min(x,y,z));m<=cell(Math.max(x,y,z));m++)
   for(let n=cell(Math.min(u,v,w));n<=cell(Math.max(u,v,w));n++){
    const k=m*4096+n
    if(!cells.has(k))cells.set(k,[])
    cells.get(k).push(o,i)
   }
 }
}
const ray=new T.Ray(new T.Vector3(),new T.Vector3(0,-1,0)),hit=new T.Vector3()
const A=new T.Vector3(),B=A.clone(),C=A.clone()
let name
let active
function surface(p){
 let y=-Infinity
 ray.origin.set(p.x,5000,p.z)
 function face(o,i){
  const {index,attributes:{position:q}}=o.geometry
  A.fromBufferAttribute(q,index.getX(i))
  B.fromBufferAttribute(q,index.getX(i+1))
  C.fromBufferAttribute(q,index.getX(i+2))
  if(ray.intersectTriangle(A,B,C,false,hit)&&hit.y>y){y=hit.y;name=o.name}
 }
 const near=cells.get(cell(p.x)*4096+cell(p.z))||[]
 for(let j=0;j<near.length;j+=2)face(near[j],near[j+1])
 const k=6*(Math.floor(450-p.z/8)*900+Math.floor(450+p.x/8))
 face(surfaces[0],k);face(surfaces[0],k+3)
 return y
}

;(async()=>{
 const gltf=await new GLTFLoader().parseAsync(Uint8Array.from(fs.readFileSync('rider/Mei.glb')).buffer,'')
 const scene=new T.Scene(),cam=new T.PerspectiveCamera(66,1.7,.17,28000)
 scene.add(...surfaces)
 const rider=follow(scene,gltf,pistes)
 const board=[]
 gltf.scene.traverse(o=>{if(o.isSkinnedMesh&&o.parent.name.includes('Twin'))board.push(o)})
 assert(board.length)
 let total=0,clipped=0,underground=0,occluded=0,worst=0,witness={},types={}
 for(const [id,route] of routes.entries()){
  if(process.argv[2]&&id!==+process.argv[2])continue
  active=pistes.get(route)
  const line=route.points.map(([x,z,y])=>new T.Vector3(x,y,-z))
  const pos=s=>{
   if(s<=0)return line[0].clone()
   let i=route.s.findIndex(x=>x>=s)
   if(i<0)return line.at(-1).clone()
   return line[i-1].clone().lerp(line[i],(s-route.s[i-1])/(route.s[i]-route.s[i-1]))
  }
  rider.reset()
  for(let s=+(process.argv[3]||5);s<route.surfaceLength-1;s+=process.argv[3]?1e6:route.moguls?3:29){
   const anchor=pos(s),d=pos(s+14).sub(pos(s-12)),k=Math.round(s/route.surfaceLength*(route.ground.length-1))
   anchor.y=route.ground[k]
   const dt=process.argv[4]?+process.argv[4]:.1
   rider.frame({cam,route,anchor,yaw:Math.atan2(-d.x,-d.z),pitch:Math.atan2(d.y,Math.hypot(d.x,d.z)),half:route.half[k],angle:0,tilt:0,dt,velocity:8,style:'Carve',right:false,show:true,manual:false})
   scene.updateMatrixWorld(true)
   total++
   const aim=new T.Vector3(...document.body.dataset.rider.split(',').map(Number))
   aim.y+=.8
   for(let n=1;n<10;n++){
    const q=cam.position.clone().lerp(aim,n/10)
    if(q.y<surface(q)){occluded++;break}
   }
   if(cam.position.y<surface(cam.position)+.17){
    underground++
   }
   let depth=0,source
   const p=new T.Vector3()
   for(const o of board)for(let i=0;i<o.geometry.attributes.position.count;i+=23){
    o.getVertexPosition(i,p).applyMatrix4(o.matrixWorld)
    const diff=surface(p)-p.y
    if(diff>depth){depth=diff;source=name}
   }
   if(depth>.02){
    clipped++
    const type=source===active.name?'self':source.split(' ')[0]
    types[type]=(types[type]||0)+1
   }
   if(depth>worst){worst=depth;witness={id,s,route:route.name,source}}
  }
 }
 console.log({total,clipped,underground,occluded,types,worst,witness})
 assert(total&&!clipped&&!underground&&!occluded,'snow intersection')
})()
