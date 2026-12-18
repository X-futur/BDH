import {Vector3} from 'three'

const $=id=>document.getElementById(id)
const spans=[7200,3500,1550,720,330,150]
const wcRed='#dc1426'
export async function locator(data){
 const photo=new Image()
 photo.src='data:image/jpeg;base64,'+$('atlasImage').textContent
 await photo.decode()
 $('atlasImage').remove()
 const canvas=$('locator'),panel=$('mapPanel'),ctx=canvas.getContext('2d')
 const base=document.createElement('canvas'),g=base.getContext('2d')
 const facing=new Vector3()
 let level=0,px=0,pz=0,scale=0,active=null,oldMode='',dirty=true
 function zoom(n){
  level=Math.min(spans.length-1,Math.max(0,n))
  $('out').disabled=level===0
  $('in').disabled=level===spans.length-1
  dirty=true
 }
 $('out').onclick=()=>zoom(level-1)
 $('in').onclick=()=>zoom(level+1)
 $('fit').onclick=()=>zoom(0)
 function expand(){
  panel.classList.toggle('large')
  const on=panel.classList.contains('large')
  $('expand').setAttribute('aria-pressed',String(on))
  $('expand').title=on?'收起地图':'展开地图'
  $('expand').innerHTML=$(on?'shrinkIcon':'expandIcon').innerHTML
  dirty=true
 }
 $('expand').onclick=canvas.onclick=expand
 window.addEventListener('keydown',e=>{if(e.key==='Escape'&&panel.classList.contains('large'))expand()})
 zoom(0)
 const x=v=>px+v*scale,y=v=>pz+v*scale
 function line(r,color,width,dash=[]){
  g.beginPath();g.setLineDash(dash)
  for(const p of r.path)g.lineTo(x(p.x),y(p.z))
  g.lineWidth=width;g.strokeStyle=color;g.stroke();g.setLineDash([])
 }
 function disk(x,y,r,fill,stroke,context=g){
  context.fillStyle=fill;context.strokeStyle=stroke;context.lineWidth=1.2;context.beginPath();context.arc(x,y,r,0,Math.PI*2);context.fill();context.stroke()
 }
 function terrain(w,h,eye,mode,route){
  scale=w/spans[level]
  const clamp=(p,a,b)=>Math.min(b,Math.max(a,p))
  const midX=level?eye.x:0
  const midZ=level?eye.z:clamp(530,eye.z-h/(2*scale)+18/scale,eye.z+h/(2*scale)-18/scale)
  px=w/2-midX*scale;pz=h/2-midZ*scale
  g.fillStyle='#214651';g.fillRect(0,0,w,h)
  g.drawImage(photo,x(-3600),y(-3600),7200*scale,7200*scale)
  g.lineCap='round';g.lineJoin='round'
  for(let r of data.trails)line(r,'#f4faf8',Math.max(.9,scale*r.width*.83))
  for(let [i,j,b,d,a] of data.walls){
   g.save();g.translate(x(i),y(-j));g.rotate(-a);g.fillStyle='#704d38';g.strokeStyle='#ffe7bc';g.lineWidth=.6
   g.fillRect(-b*scale/2,-d*scale/2,b*scale,d*scale)
   g.strokeRect(-b*scale/2,-d*scale/2,b*scale,d*scale);g.restore()
  }
  for(let r of data.lifts){
   line(r,'#fbc671',level?1.6:.95,r.osm?[]:[3,3])
   for(let p of [r.path[0],r.path.at(-1)])disk(x(p.x),y(p.z),level?2.5:1.6,'#ffd393','#694321')
  }
  for(let r of data.carpets)line(r,'#095bd4',Math.max(1.5,scale*1.7))
  if(route){
   line(route,'#132e3f',4.7);line(route,'#62f4ed',2.7)
  }
 }
 function names(w,h,eye,scaleWidth){
  const used=[[w-35,0,w,38],[0,h-23,4+scaleWidth,h],[x(eye.x)-13,y(eye.z)-13,x(eye.x)+13,y(eye.z)+13]]
  const size=w<200?10:w<360?11:13
  ctx.font='600 '+size+'px system-ui';ctx.textBaseline='middle'
  function label(name,X,Z,color='#fff',align=1,outline='#0d3037'){
   const a=x(X),b=y(Z),length=ctx.measureText(name).width
   if(a<0||a>w||b<0||b>h)return
   const offsets=[[-length/2,-15*align],[-length/2,16*align],[10,0],[-length-10,0]]
   if(name==='WC')offsets.push([8,-12],[8,12],[-length-8,-12],[-length-8,12],[16,0],[-length-16,0])
   for(const [dx,dy] of offsets){
    const l=Math.max(4,Math.min(w-length-4,a+dx)),t=b+dy
    if(t<9||t>h-9||used.some(([x0,y0,x1,y1])=>l+length+4>x0&&l-4<x1&&t+9>y0&&t-9<y1))continue
    used.push([l,t-8,l+length,t+8])
    if(name==='WC'&&Math.abs(dx+length/2)>length/2+6){
     ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(l+length/2,t)
     ctx.strokeStyle='#fff';ctx.lineWidth=2.8;ctx.stroke()
     ctx.strokeStyle=color;ctx.lineWidth=1.3;ctx.stroke()
    }
    ctx.strokeStyle=outline;ctx.lineWidth=3.6;ctx.lineJoin='round'
    ctx.strokeText(name,l,t);ctx.fillStyle=color;ctx.fillText(name,l,t)
    return
   }
  }
  for(const poi of data.poi){
   const a=x(poi.x),b=y(-poi.y)
   if(a<0||b<0||a>w||b>h)continue
   const wc=poi.kind==='wc'
   if(wc||level>1||w>380){
    disk(a,b,4,wc?wcRed:'#b04516','#fff',ctx)
    label(wc?'WC':poi.name,poi.x,-poi.y,wc?wcRed:'#ffdcac',wc?1:-1,wc?'#fff':'#0d3037')
   }
  }
  label('大顶子山',-790,1919,'#fff')
  label('南楼山',3261,608,'#fff')
  label('雪具中心',0,-165,'#fff')
  label('山湖居',-1170,-945,'#ffdfb5')
  if(level>=2||w>380){
   label('魔毯区',121,-69,'#b8f0ff',-1)
   label('假日酒店',-577,-312,'#ffdfb5')
   label('星空营',-467,-807,'#ffdfb5')
   for(const r of data.carpets)label(r.name,r.path[0].x,r.path[0].z,'#b9f6ff')
   for(const r of data.lifts)label(r.name+'索',r.path[0].x,r.path[0].z,'#ffdc99')
   for(const r of data.trails){
    const q=r.path[Math.floor(.52*r.path.length)]
    label(r.name+' · '+r.level,q.x,q.z,r.ink)
   }
  }
 }
 return function update(cam,mode,route,target){
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!w||!h)return
  const eye=mode==='air'?target:cam.position
  const path=['ski','lift','carpet'].includes(mode)?route:null
  if(canvas.width!==w*2||canvas.height!==h*2){
   canvas.width=base.width=w*2;canvas.height=base.height=h*2
   g.scale(2,2);ctx.scale(2,2);dirty=true
  }
  if(dirty||active!==path||oldMode!==mode||(level>0&&Math.hypot(x(eye.x)-w/2,y(eye.z)-h/2)>.4)||y(eye.z)<14||y(eye.z)>h-14){
   terrain(w,h,eye,mode,path);active=path;oldMode=mode;dirty=false
  }
  ctx.drawImage(base,0,0,w,h)
  const m=[1000,500,200,100,50,20][level]
  const scaleWidth=Math.max(45,m*scale+12)
  names(w,h,eye,scaleWidth)
  cam.getWorldDirection(facing)
  const bearing=Math.atan2(facing.x,-facing.z)
  const a=Math.max(10,Math.min(w-10,x(eye.x))),b=Math.max(10,Math.min(h-10,y(eye.z)))
  ctx.save();ctx.translate(a,b);ctx.rotate(bearing)
  ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,30,-2.13,-1.01);ctx.closePath()
  ctx.fillStyle='#ff96345c';ctx.fill()
  ctx.beginPath();ctx.moveTo(0,-11);ctx.lineTo(7,8);ctx.lineTo(0,5);ctx.lineTo(-7,8);ctx.closePath()
  ctx.shadowColor='#002736';ctx.shadowBlur=4;ctx.strokeStyle='#fff';ctx.lineWidth=2.4;ctx.stroke()
  ctx.fillStyle='#ff592c';ctx.fill();ctx.restore()
  ctx.font='bold 11px system-ui';ctx.textBaseline='middle'
  ctx.fillStyle='#0b2d39cf';ctx.fillRect(w-25,4,21,22);ctx.fillStyle='white';ctx.fillText('N',w-19,15)
  ctx.fillStyle='#102e37cc';ctx.fillRect(4,h-22,scaleWidth,19)
  ctx.fillStyle='#fff';ctx.fillRect(9,h-7,m*scale,1.6);ctx.fillText(m===1000?'1 km':m+' m',9,h-14)
  canvas.dataset.pose=[eye.x,eye.z,bearing,level,a,b].map(n=>n.toFixed(4)).join(',')
 }
}
