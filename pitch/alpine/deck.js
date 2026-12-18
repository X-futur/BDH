import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'

function graphic(){
 const c=document.createElement('canvas')
 c.width=2048;c.height=384
 const g=c.getContext('2d')
 g.fillStyle='#173e4b';g.fillRect(0,0,2048,384)
 for(let i=0;i<384;i+=3){
  g.fillStyle=i%2?'#143442':'#295261'
  g.fillRect(0,i,2048,1)
 }
 g.fillStyle='#ef652a';g.fillRect(0,0,299,384);g.fillRect(1780,0,270,384)
 g.fillStyle='#f9dca3'
 for(let i of [326,351,1680,1710])g.fillRect(i,0,9,384)
 g.beginPath();g.moveTo(716,286)
 for(const [x,y] of [[824,179],[893,234],[1012,61],[1103,177],[1162,144],[1328,286]])g.lineTo(x,y)
 g.fill()
 g.fillStyle='#173e4b'
 g.beginPath();g.moveTo(1012,85);g.lineTo(986,232);g.lineTo(1062,182);g.fill()
 g.fillStyle='#f5f5ed';g.font='bold 59px sans-serif'
 g.fillText('BDH',104,214);g.fillText('158',1810,214)
 const texture=new T.CanvasTexture(c);texture.colorSpace=T.SRGBColorSpace;texture.anisotropy=4
 return texture
}
function deck(){
 const positions=[],uv=[],indices=[]
 for(let i=0;i<=120;i++){
  let t=i/60-1,u=Math.abs(t)
  const w=(.126+.029*t*t)*Math.sqrt(Math.max(.001,1-Math.max(0,(u-.83)/.17)**2))
  let h=.092*Math.pow(Math.max(0,(u-.72)/.28),2)+.006*(1-t*t)
  for(let [side,down] of [[-1,0],[1,0],[1,1],[-1,1]]){
   positions.push(.79*t,h-.018*down,side*w)
   uv.push((t+1)/2,.5-side*w/.32)
  }
  if(!i)continue
  for(let j=0;j<4;j++){
   let a=4*i+j,b=4*i+(j+1)%4
   indices.push(a-4,b-4,a,a,b-4,b)
  }
 }
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(positions,3))
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
 g.setIndex(indices);g.computeVertexNormals()
 return new T.Mesh(g,new T.MeshStandardMaterial({map:graphic(),side:T.DoubleSide,roughness:.43}))
}

export function attachRider(frame){
 const stance=new T.Group(),board=new T.Group(),legs=new T.Group()
 frame.add(stance);stance.add(board,legs)
 board.position.set(-.18,-1.39,-.973)
 const sheet=deck();sheet.position.x=.27;board.add(sheet)
 const fabric=0x243b47,boot=0x273037,sole=0x10171d,orange=0xf45f1c
 function part(parent,color,x,y,z,w,h,d,r=.018){
  const m=new T.Mesh(new RoundedBoxGeometry(w,h,d,2,r),new T.MeshStandardMaterial({color,roughness:.58}))
  m.position.set(x,y,z);parent.add(m);return m
 }
 function shoe(parent,x,y,z){
  const g=new T.Group()
  g.position.set(x,y,z);parent.add(g)
  part(g,sole,0,.02,-.025,.135,.039,.319)
  part(g,boot,0,.078,-.026,.14,.116,.312,.043)
  part(g,boot,0,.175,.049,.155,.253,.166,.035)
  for(let j=0;j<5;j++)part(g,0xa2b2af,0,.139+j*.024,-.077+j*.011,.106,.009,.022).rotation.y=(j%2?1:-1)*.19
  part(g,orange,0,.26,.045,.158,.028,.169)
  return g
 }
 for(let j=0;j<2;j++){
  const binding=new T.Group()
  binding.position.set(.54*j,.009,0);binding.rotation.y=j?-.19:.28;board.add(binding)
  part(binding,sole,0,.019,0,.178,.038,.27)
  part(binding,0xb7ccc5,0,.103,.124,.175,.205,.037).rotation.x=.19
  for(let s of [-1,1])part(binding,sole,.082*s,.053,0,.021,.079,.233)
  if(!j)shoe(binding,0,.037,0)
  for(let k of [-.134,-.033]){
   part(binding,orange,0,j?.065:k<-.1?.165:.235,k,.173,.036,.054)
   part(binding,0x202a2f,.063,j?.09:k<-.1?.185:.253,k,.036,.023,.04)
  }
 }
 shoe(legs,.2,-1.26,-.64).rotation.y=-.12
 for(let i of [-1,1]){
  part(legs,fabric,i*.154,-.75,-.205,.194,.186,.487,.065).rotation.x=-.09
  part(legs,fabric,i*.175,-.96,i<0?-.644:-.505,.174,i<0?.605:.51,.18,.052).rotation.x=i<0?.795:.45
 }
 frame.userData.pose=(right,t)=>{
  stance.scale.x=right?-1:1
  sheet.scale.x=stance.scale.x
  board.rotation.set(-.08+.018*Math.sin(1.5*t),.18+.034*Math.sin(t),-.13+.035*Math.sin(1.21*t))
 }
}
