import {cloudSea} from './clouds.js'
let weatherMode=0,weather
import {annotate,clock} from './board-data.mjs'
let rightFoot=false,boardTime=0
import {locator} from './board-map.js'
let updateMap
const belts=new Set()
import {vehicle,indexAt,value,dashboard} from './chair.js'
let seat=null,vel=6,hudT=-1
const seats={}
import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
const $=q=>document.querySelector(q),{sin,cos,PI,hypot,min,max}=Math,{clamp}=T.MathUtils
const scene=new T.Scene(),cam=new T.PerspectiveCamera(58,1,.18,28000)
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
const canvas=renderer.domElement
document.body.prepend(canvas)
const orbit=new OrbitControls(cam,canvas)
orbit.maxPolarAngle=1.43;orbit.maxDistance=13000;orbit.minDistance=9
const sun=new T.DirectionalLight(0xfff0d9,2.07)
scene.add(sun,sun.target,new T.HemisphereLight(0xe8f3ff,0xa9bcd5,1.34))
renderer.shadowMap.enabled=true;renderer.shadowMap.autoUpdate=false
renderer.shadowMap.type=T.PCFShadowMap;sun.castShadow=true
sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.09;sun.shadow.bias=-.00006
const sky=new T.Mesh(new T.SphereGeometry(23000,32,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 d; void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:'varying vec3 d; void main(){vec3 v=normalize(d);float a=clamp(v.y*1.4,0.,1.);vec3 c=mix(vec3(.86,.917,.969),vec3(.086,.38,.725),sqrt(a));float m=max(dot(v,normalize(vec3(-.68,.61,.45))),0.);gl_FragColor=vec4(c+vec3(1.,.91,.77)*(.36*pow(m,28.)+pow(m,2400.)),1.);}'
}))
scene.add(sky)
async function get(id){
 const el=$('#'+id),s=el.textContent;el.remove()
 let bytes=new Uint8Array(s.length*.75),size=0
 for(let i=0;i<s.length;i+=1048576){
  const p=atob(s.slice(i,i+1048576))
  for(let j=0;j<p.length;j++)bytes[size++]=p.charCodeAt(j)
 }
 const stream=new Blob([bytes.subarray(0,size)]).stream().pipeThrough(new DecompressionStream('gzip'))
 return new Response(stream).arrayBuffer()
}
function controls(){
 const list=$('#directory')
 function showList(open){
  list.hidden=!open;$('#mapPanel').classList.toggle('list',open)
  $('#services').setAttribute('aria-expanded',String(open))
 }
 $('#services').onclick=()=>showList(list.hidden)
 $('#weather').onclick=()=>{
  weatherMode=(weatherMode+1)%3
  $('#weather span').textContent=['自动','开启','关闭'][weatherMode]
  $('#weather').classList.toggle('on',weatherMode===1)
 }
 window.addEventListener('keydown',e=>{if(e.key==='Escape')showList(false)})
 for(const s of data.poi){
  const [x,y,yaw]=s.view
  const tag=(s.kind==='wc'?'WC · ':'')+s.name
  const slot=spots.push([tag,x,-y,yaw,.047])-1
  const b=document.createElement('button')
  b.innerHTML=$('#'+s.kind+'Icon').innerHTML+'<span>'+tag+'<small>'+s.desc+'</small></span>'
  b.onclick=()=>{showList(false);switchTo('walk',slot)}
  list.appendChild(b)
 }
 document.addEventListener('visibilitychange',()=>{last=performance.now()})
 $('#look').onclick=()=>{tilt=-.875;angle=rightFoot?-.065:.065}
 $('#side').onclick=()=>{
  rightFoot=!rightFoot
  $('#side').lastChild.textContent=rightFoot?'右脚在前':'左脚在前'
  if(tilt<-.7)angle=rightFoot?-.065:.065
 }
 $('#jump').onclick=()=>{
  if(mode==='carpet'){tilt=-.88;angle=0}
  else if(mode==='lift'){tilt=route.chair?-.46:-.32;angle=route.chair?(rightFoot?-.93:.93):.32}
  else {dist=value(route.arc,indexAt(route.s,route.peak+50))/route.arc.at(-1);vel=6;pause(false)}
  hudT=-1
 }
 $('#center').onclick=()=>angle=tilt=0
 for(let k in opts)$('#'+k).onclick=()=>switchTo(k)
 $('#route').onchange=e=>switchTo(mode,Number(e.target.value))
 $('input').oninput=e=>dist=+e.target.value/10000
 $('#play').onclick=()=>{if(dist>=1)dist=0;pause(!paused)}
 $('#again').onclick=()=>{dist=.005;angle=tilt=0;pause(false)}
 $('#rate').onclick=e=>{speed=speed===4?1:speed*2;e.target.textContent=speed+'×'}
 $('#full').hidden=!document.fullscreenEnabled
 $('#full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
 window.onresize=resize
 window.onkeydown=e=>{keys.add(e.code);if(e.code==='Space'&&!e.repeat&&e.target===document.body)pause(!paused)}
 window.onkeyup=e=>keys.delete(e.code)
 window.onblur=()=>keys.clear()
 let origin=null
 canvas.addEventListener('pointerdown',e=>{if(mode!=='air'){canvas.setPointerCapture(e.pointerId);origin=e}})
 canvas.addEventListener('pointermove',e=>{
  if(origin&&origin.pointerId===e.pointerId){
   angle-=(e.clientX-origin.clientX)*.004;tilt=clamp(tilt-(e.clientY-origin.clientY)*.004,-1.25,1.25);origin=e
  }
 })
 canvas.addEventListener('lostpointercapture',()=>origin=null)
 const pad=$('#stick')
 function move(e){
  const r=pad.getBoundingClientRect(),x=e.clientX-r.x-50,y=e.clientY-r.y-50,s=max(30,hypot(x,y))
  joystick=[x/s,y/s];$('#tip').style.transform='translate('+x/s*30+'px,'+y/s*30+'px)'
 }
 pad.onpointerdown=e=>{pad.setPointerCapture(e.pointerId);move(e)}
 pad.onpointermove=e=>{if(pad.hasPointerCapture(e.pointerId))move(e)}
 pad.onlostpointercapture=()=>{joystick=[0,0];$('#tip').style.transform=''}
}
async function init(){
 data=annotate(JSON.parse(new TextDecoder().decode(await get('meta'))))
 const idOf=name=>{const k=data.trails.findIndex(r=>r.name===name);if(k<0)throw Error(name);return k}
 opts.ski=['H10追风大道','星光大道','D14青云大道','H18南楼大道','H6岗梁道','阳光大道','D9','D25','D12','D13闪电道','D15逍遥大道','D10','D4','D16','D27','凌云大道'].map(idOf)
 spots[3][1]=idOf('D14青云大道')
 const primary=new Set(opts.ski)
 opts.ski.push(...data.trails.map((_,i)=>i).filter(i=>!primary.has(i)))
 data.byName={}
 for(let r of data.lifts){r.path=r.span.map(vec);data.byName[r.name]=r}
 for(let r of data.trails)r.path=r.points.map(vec)
 data.carpets=JSON.parse(new TextDecoder().decode(await get('carpetPaths')))
 for(const r of data.carpets)r.path=r.points.map(vec)
 weather=cloudSea(scene)
 updateMap=await locator(data)
 const carpetModel=(await new GLTFLoader().parseAsync(await get('carpetMesh'),'')).scene
 carpetModel.traverse(o=>{
  if(!o.isMesh)return
  o.castShadow=o.receiveShadow=true
  if(o.material.name.startsWith('MovingBelt'))belts.add(o.material.map)
 })
 scene.add(carpetModel)
 z=new Float32Array(await get('dem'),128)
 await trees(await get('wood'))
 const forest=(await new GLTFLoader().parseAsync(await get('branch'),'')).scene
 for(let k of primary){
  const r=data.trails[k]
  for(let j=7;j<r.path.length-3;j+=9){
   const q=r.path[j],v=r.path[j+2].clone().sub(q);v.y=0;v.normalize()
   for(let s of [-1,1]){
    const d=s*(r.width*.5+3.1+2*sin(j)),o=forest.children[(j*7+k+s+3)%3].clone()
    const x=q.x+v.z*d,y=q.z-v.x*d
    if(data.poi.some(p=>hypot(x-p.x,y+p.y)<32))continue
    o.position.set(x,height(x,y)-.29,y)
    o.rotation.y=j;o.scale.setScalar(.94+.23*cos(j*31+s))
    o.traverse(m=>{if(m.isMesh)m.castShadow=true});detail.push(o);scene.add(o)
   }
  }
 }
 const {scene:model}=await new GLTFLoader().parseAsync(await get('model'),'')
 scene.add(model)
 const groups=new Map()
 model.traverse(o=>{
  if(o.userData.line)cars.push(o)
  if(!o.isMesh)return
  o.castShadow=!/BDH|Changbai|Piste/.test(o.name)
  o.receiveShadow=true
  if(o.material.map)o.material.map.anisotropy=4
  if(o.name.startsWith('Changbai'))o.material.color.set(0x657688)
  if(o.name.startsWith('Piste')){o.material.polygonOffset=true;o.material.polygonOffsetFactor=-1.1;o.material.polygonOffsetUnits=-2}
 })
 for(let car of cars)car.traverse(m=>{
  if(!m.isMesh)return
  if(!groups.has(m.geometry))groups.set(m.geometry,[])
  groups.get(m.geometry).push(car)
 })
 for(const [geo,list] of groups){
  let mesh
  list[0].traverse(m=>{if(m.geometry===geo)mesh=m})
  let inst=new T.InstancedMesh(geo,mesh.material,list.length)
  inst.frustumCulled=false;inst.castShadow=true;scene.add(inst)
  for(let i=0;i<list.length;i++){
   let o=list[i];o.removeFromParent();(o.batch??=[]).push([inst,i])
  }
 }
 controls();switchTo('lift');loop(performance.now());$('#wait').remove();document.body.dataset.ready=1
}
init().catch(e=>{console.error(e);$('#wait span').textContent=e.message})
const key=k=>Number(keys.has(k))
function loop(t){
 const elapsed=document.hidden?0:Math.max(0,(t-last)/1000),dt=min(.115,elapsed);last=t
 const p=cam.position
 if(mode==='walk'){
  angle+=dt*1.7*(key('ArrowLeft')-key('ArrowRight'))
  let f=key('KeyW')+key('ArrowUp')-key('KeyS')-key('ArrowDown')-joystick[1],r=key('KeyD')-key('KeyA')+joystick[0]
  const v=dt*(key('ShiftLeft')?13:4.6)/max(1,hypot(f,r))
  const dx=(cos(angle)*r-sin(angle)*f)*v,dz=(-cos(angle)*f-sin(angle)*r)*v
  if(!blocked(p.x+dx,p.z))p.x+=dx
  if(!blocked(p.x,p.z+dz))p.z+=dz
  p.y=height(p.x,p.z)+1.74
  cam.rotation.set(tilt,angle,0,'YXZ')
 }else if(mode!=='air'){
  const lift=mode==='lift',line=route.path,arc=lift?route.distance:route.arc
  const L=arc.at(-1)
  if(!paused){
   if(!lift&&mode!=='carpet'){
    const grade=value(route.pitch,indexAt(arc,L*dist))/100
    const brake=key('KeyS')||key('ArrowDown')?5:0
    vel=clamp(vel+speed*dt*(9.81*grade/hypot(1,grade)-.58-.012*vel*vel-brake),3,22)
   }
   dist=min(1,dist+speed*(lift?elapsed:dt)*(lift||mode==='carpet'?route.rate:vel)/L)
  }
  if(dist===1&&!paused)pause(true)
  const index=indexAt(arc,L*dist),f=index/(line.length-1)
  p.copy(toWorld(line,f))
  const d=toWorld(line,f+14/L).sub(toWorld(line,f-12/L))
  if(lift){
   p.x+=2.4*cos(route.bearing);p.z-=2.4*sin(route.bearing);p.y-=lift&&route.chair?1.79:2.09
  }else if(mode==='carpet')p.y+=1.62
  else p.y+=1.89
  let a=Math.atan2(-d.x,-d.z),b=Math.atan2(d.y,hypot(d.x,d.z))
  if(lift){
   seat.position.copy(p);seat.rotation.y=a
   if(route.chair){
    const lean=.235*clamp((-tilt-.50)/.34,0,1)
    p.x-=sin(a)*lean;p.z-=cos(a)*lean
   }
   if(!paused)boardTime+=elapsed*speed
   seat.userData.pose?.(rightFoot,boardTime)
   $('#ref').textContent=route.basis+' · 余 '+clock((1-dist)*L/route.rate)+'（1×）'
   document.body.dataset.meters=(dist*L).toFixed(3)
   document.body.dataset.simTime=t
  }
  cam.rotation.set(tilt+(lift?-.135:mode==='carpet'?b-.15:b),a+angle,0,'YXZ')
  if(mode==='carpet'){
   $('#category').textContent=route.area+' · 魔毯上行'
   $('#readout').innerHTML=Math.round(dist*100)+'% <small>模拟 '+route.rate+' m/s</small>'
   $('#landmark').textContent=dist===1?'到站出口':'剩余 '+Math.ceil(L*(1-dist))+' 米 · 估位'
  }else dashboard(data,route,index,p,lift,vel)
  $('input').value=dist*10000;$('#alt').textContent=Math.round(p.y)+' m'
 }
 const air=mode==='air'
 const summit=mode==='ski'&&/^(H6岗梁道|H18南楼大道)/.test(route.name)
 weather(t,p.y,weatherMode===1||weatherMode===0&&summit)
 updateMap(cam,mode,route,orbit.target)
 for(const tex of belts)tex.offset.y=mode==='carpet'?(dist*route.arc.at(-1)/1.8)%1:(motion*.65/1.8)%1
 if(!paused)motion+=elapsed*(mode==='lift'?speed:1)
 for(const car of cars){
  const {line,phase,dir}=car.userData,l=data.byName[line]
  const L=l.distance.at(-1)
  const onBoard=mode==='lift'&&l===route
  const offset=onBoard?dist-.03:motion*l.rate/L
  const w=(phase+offset*dir+200)%1
  car.position.copy(toWorld(l.path,indexAt(l.distance,w*L)/(l.path.length-1)))
  car.position.x+=dir*2.4*cos(l.bearing);car.position.z-=dir*2.4*sin(l.bearing)
  car.visible=car.position.distanceToSquared(p)>(onBoard&&dir===1?145:13)
  car.scale.setScalar(car.visible?1:0);car.updateMatrix()
  for(const [inst,i] of car.batch){inst.setMatrixAt(i,car.matrix);if(i===0)inst.instanceMatrix.needsUpdate=true}
 }
 if(lamp.distanceToSquared(p)>28**2){
  lamp.copy(p)
  sun.position.copy(p).add(new T.Vector3(-330,480,365));sun.target.position.copy(p)
  Object.assign(sun.shadow.camera,{left:-108,right:108,bottom:-108,top:108,near:1,far:1300})
  sun.shadow.camera.updateProjectionMatrix();renderer.shadowMap.needsUpdate=true
  for(let m of plants)m.visible=m.boundingSphere.center.distanceToSquared(p)<(air?10500:1440)**2
  for(let m of detail)m.visible=m.position.distanceToSquared(p)<85**2
  scene.fog=new T.FogExp2(0xd4e4f3,air?.000052:.00053)
  renderer.shadowMap.enabled=!air
 }
 sky.position.copy(p)
 renderer.render(scene,cam)
 document.body.dataset.eye=p.toArray().map(x=>x.toFixed(2)).join(',')
 requestAnimationFrame(loop)
}
const tmp=new T.Object3D()
async function trees(buf){
 const a=new Float32Array(buf,buf.byteLength-(buf.byteLength-128))
 const chunks=new Map()
 for(let i=0;i<a.length;i+=6){
  const k=(Math.floor(a[i]/350)+20)*1000+(Math.floor(a[i+1]/350)+20)*10+a[i+4]
  if(!chunks.has(k))chunks.set(k,[])
  chunks.get(k).push(i)
 }
 for(let k=0;k<3;k++){
  let tx=await new T.TextureLoader().loadAsync('data:image/png;base64,'+$('#tree'+k).textContent)
  tx.colorSpace=T.SRGBColorSpace
  const mat=new T.MeshBasicMaterial({map:tx,transparent:false,alphaTest:.31,side:T.DoubleSide})
  const geo=new T.PlaneGeometry(1,1)
  for(let [key,ids] of chunks){
   if(key%10!==k)continue
   let m=new T.InstancedMesh(geo,mat,ids.length*2)
   let n=0
   for(let i of ids){
    const size=a[i+3]*(k===1?1.31:1.1)
    tmp.position.set(a[i],a[i+2]+.46*size,-a[i+1])
    tmp.scale.setScalar(size)
    for(let j=0;j<2;j++){
     tmp.rotation.y=a[i+5]+j*PI/2;tmp.updateMatrix()
     m.setMatrixAt(n++,tmp.matrix)
    }
   }
   m.computeBoundingSphere();plants.push(m);scene.add(m)
  }
 }
}
const spots=[['雪具中心',10,-70,0,.055],['G 索下站',-54,-64,.58,.10],['南楼山 · 雾凇',0,96],['青云大道',26,49],['追风大道',1,111],['星光大道',12,32],['假日酒店',-532,-230,.8,.25],['山湖居',-1190,-852,1.7,.16],['魔毯区 · M3 入口',73,-107,-2.1,-.03],['魔毯区 · M5 入口',-23,-28,3.00,-.055]]
const opts={walk:spots,carpet:[2,0,1,3,4,5],air:[],ski:[],lift:[2,1,10,8,9,3,4,11,12,13,14,7,0,6,5]}
const toWorld=(r,t)=>{
 let a=clamp(t,0,1)*(r.length-1),i=min(r.length-2,Math.floor(a))
 return r[i].clone().lerp(r[i+1],a-i)
}
function resize(){
 cam.aspect=innerWidth/innerHeight
 cam.fov=mode==='air'?(cam.aspect<.8?76:55):cam.aspect<.8?82:66
 cam.near=mode==='air'?2.5:.17;cam.updateProjectionMatrix()
 renderer.setPixelRatio(min(1.32,devicePixelRatio))
 renderer.setSize(innerWidth,innerHeight)
}
let yaw0=0,duration=0,motion=0
function pause(flag){
 paused=flag
 $('#play').innerHTML=$(flag?'#paused':'#playing').innerHTML
}
function switchTo(id,slot=0){
 if(seat)seat.visible=false
 seat=null;vel=6;hudT=-1
 $('#instrument').hidden=!['lift','ski','carpet'].includes(id)
 $('#jump').textContent=id==='carpet'?'俯看带面':id==='lift'?'俯看索下':'最陡百米'
 mode=id;document.body.dataset.mode=id
 angle=tilt=dist=0;lamp.x=1e6;pause(false)
 const names=opts[id]
 const poi=id==='walk'?data.poi[slot-(spots.length-data.poi.length)]:null
 $('#poiNote').hidden=!poi
 $('#poiNote').textContent=poi?.desc??''
 const label=n=>id==='carpet'?data.carpets[n].name+' 魔毯 · '+data.carpets[n].area:id==='walk'?n[0]:id==='ski'?data.trails[n].name:data.lifts[n].name+' 索 · '+(data.lifts[n].chair?'吊椅':'吊厢')+(data.lifts[n].osm&&n!==5?'':' · '+data.lifts[n].status)
 for(let k in opts)$('#'+k).classList.toggle('on',k===id)
 $('#title').textContent=id==='air'?'双峰全景':label(names[slot])
 $('#places').hidden=id==='air';$('footer').hidden=id==='air'||id==='walk'
 const option=n=>{
  if(id==='ski'){
   const r=data.trails[n]
   return r.symbol+' '+r.level+' · '+r.name+(r.osm.length?'':'（示意）')
  }
  if(id==='lift'){
   const r=data.lifts[n]
   return label(n)+' · '+r.rate+' m/s · '+r.basis
  }
  return label(n)
 }
 $('#route').replaceChildren(...names.map((n,i)=>new Option(option(n),i,false,i===slot)))
 $('#evidence').hidden=id!=='lift';$('#evidence').open=false
 $('#stance').hidden=id!=='lift'||!data.lifts[names[slot]].chair
 $('#grade').hidden=id!=='ski'
 if(id==='ski'){
  const r=data.trails[names[slot]]
  $('#grade').textContent=r.symbol+' '+r.level
  $('#grade').style.background=r.levelColor
 }
 last=performance.now()
 orbit.enabled=id==='air'
 resize()
 if(orbit.enabled){
  const f=clamp((cam.aspect<.8?.604:1.22)/cam.aspect,.72,1.66)
  orbit.target.set(320,754,380);orbit.maxDistance=22000
  cam.position.set(-2510,2840,-5150).multiplyScalar(f).add(orbit.target);orbit.update()
 }else if(id==='walk'){
  let [_,x,y,a,b]=names[slot]
  if(b===undefined){
   const r=data.trails[x].path,p=r[y],d=r[y+5].clone().sub(p)
   x=p.x;y=p.z;a=Math.atan2(-d.x,-d.z);b=Math.atan2(d.y,hypot(d.x,d.z))+.065
  }
  cam.position.set(x,height(x,y)+1.74,y);angle=a;tilt=b
 }else{
  route=(id==='carpet'?data.carpets:id==='ski'?data.trails:data.lifts)[names[slot]]
  if(id==='lift'){
   seat=seats[slot]??=vehicle(route.chair,route.seats)
   scene.add(seat);seat.visible=true
  }
  dist=id==='lift'?0:id==='ski'?.003:.023
  if(id==='lift'){
   $('#explain').textContent=route.note
   $('#citation').href=route.url
   if(route.chair)tilt=-.29
  }
 }
}
function blocked(x,y){
 if(max(Math.abs(x),Math.abs(y))>3490)return true
 return data.walls.some(([i,j,w,d,a])=>Math.abs((x-i)*cos(a)-(y+j)*sin(a))<w/2+.45&&Math.abs((x-i)*sin(a)+(y+j)*cos(a))<d/2+.45)
}
const vec=([x,y,z])=>new T.Vector3(x,z,-y)
let data,z,mode='air',angle=0,tilt=0,route,dist=0,speed=1,paused=false,joystick=[0,0],keys=new Set(),last=0
const plants=[],cars=[],detail=[],lamp=new T.Vector3(1e5,0,0)
function height(x,y){
 const ix=450+x/8,iy=450+y/8,i=Math.floor(ix),j=Math.floor(iy),p=j*901+i,u=ix-i,v=iy-j
 return (1-v)*(z[p]*(1-u)+z[p+1]*u)+v*(z[p+901]*(1-u)+z[p+902]*u)
}
