import * as T from 'three'
const {PI,abs,min,max,sin,cos,atan2,hypot,exp}=Math
const {clamp,lerp}=T.MathUtils
const tau=2*PI, up=new T.Vector3(0,1,0)
const vec=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)

// Static snow meshes share the scene's world coordinates. Index compact runs of
// triangles once, then inspect only triangles near the point, across all pistes.
function sampler(scene){
 const grid=new Map(),size=8,key=(i,j)=>i*8192+j
 const tile=x=>Math.floor(x/size)
 let base
 scene.traverse(o=>{
  if(!o.isMesh||!(/^(Piste|雪肩|BDH)/.test(o.name)))return
  const g=o.geometry,p=g.attributes.position,idx=g.index
  const mesh={p,idx}
  if(o.name.startsWith('BDH')){base=mesh;return}
  // GLB triangles are emitted in strip order. Small blocks avoid duplicating
  // millions of vertex coordinates in a JS map.
  for(let i=0;i<idx.count;i+=48){
   const end=min(idx.count,i+48)
   let x0=Infinity,z0=Infinity,x1=-Infinity,z1=-Infinity
   for(let n=i;n<end;n++){
    const v=idx.getX(n),x=p.getX(v),z=p.getZ(v)
    x0=min(x0,x);z0=min(z0,z);x1=max(x1,x);z1=max(z1,z)
   }
   const box={mesh,i,end,x0,z0,x1,z1}
   for(let a=tile(x0);a<=tile(x1);a++)for(let b=tile(z0);b<=tile(z1);b++){
    const k=key(a,b)
    if(!grid.has(k))grid.set(k,[])
    grid.get(k).push(box)
   }
  }
 })
 function highest({p,idx},start,end,x,z,y){
  for(let i=start;i<end;i+=3){
   const a=idx.getX(i),b=idx.getX(i+1),c=idx.getX(i+2)
   const px=p.getX(a),pz=p.getZ(a),u=p.getX(b)-px,v=p.getZ(b)-pz,w=p.getX(c)-px,h=p.getZ(c)-pz
   const det=u*h-v*w
   if(abs(det)<1e-10)continue
   const l=((x-px)*h-(z-pz)*w)/det,r=((z-pz)*u-(x-px)*v)/det
   if(l>=-.0001&&r>=-.0001&&l+r<=1.0001)y=max(y,p.getY(a)*(1-l-r)+l*p.getY(b)+r*p.getY(c))
  }
  return y
 }
 return (x,z,ref)=>{
  let y=-Infinity
  const entries=grid.get(key(tile(x),tile(z)))
  if(entries)for(const b of entries){
   if(x<b.x0||x>b.x1||z<b.z0||z>b.z1)continue
   y=highest(b.mesh,b.i,b.end,x,z,y)
  }
  // The terrain is a regular 901 x 901 grid, two faces per 8 m cell.
  if(base&&abs(x)<3600&&abs(z)<3600){
   const i=6*(Math.floor(450-z/8)*900+Math.floor(450+x/8))
   y=highest(base,i,i+6,x,z,y)
  }
  return Number.isFinite(y)?y:ref
 }
}

export function follow(scene,gltf,pistes){
 const root=new T.Group(),actor=gltf.scene
 scene.add(root);root.add(actor)
 root.visible=false
 actor.rotation.y=PI/2
 actor.traverse(o=>{if(o.isMesh){o.frustumCulled=false;o.receiveShadow=true}})
 const mixer=new T.AnimationMixer(actor)
 const actions=Object.fromEntries(gltf.animations.map(c=>[c.name,mixer.clipAction(c)]))
 const deck=actor.getObjectByName('Deck')
 if(!deck||!actions.Carve)throw Error('滑手骨骼或动作缺失')
 const fx=snowFX(scene,pistes)
 const ground=sampler(scene)
 let path,previous,phase=0,track=0,heading=0,lean=0,tailY=0,blend=1,blendFrom=0,oldHeading=0
 let fresh=true,driving=false,turn=0
 let pop=null
 function ollie(){
  // Ignore repeated presses until the board is back on the snow.
  if(pop!==null||((previous==='Ollie'||previous==='Spin360')&&phase>.29&&phase<.68))return
  pop=.10
 }
 function hide(){
  root.visible=false;fx.hide()
  document.body.dataset.camera='first'
 }
 function reset(){
  hide()
  pop=null
  fresh=true
  driving=false;track=heading=turn=0
 }
 function frame({cam,route,anchor,yaw,pitch,half,angle,tilt,dt,velocity,style,right,show,manual,steer,straight}){
  if(path!==route){
   path=route;fresh=true
  }
  if(fresh){
   phase=0;previous=null;mixer.stopAllAction()
   if(!driving)track=heading=0
   tailY=anchor.y;lean=0;fx.hide()
  }
  if(driving!==manual){
   driving=manual;turn=0
   if(!manual){blend=0;blendFrom=track;oldHeading=heading}
  }
  if(!manual)pop=null
  if(pop!==null){
   pop+=dt/1.55
   if(pop>=.86)pop=null
   else style='Ollie'
  }
  if(style!==previous){
   const current=actions[style]
   current.reset().play()
   if(previous)current.crossFadeFrom(actions[previous],.28,false)
   previous=style;blend=fresh?1:0
   blendFrom=track;oldHeading=heading;phase=0
  }
  const side=right?-1:1
  const [radius,period]={
   Carve:[4.65,4],Edge:[2.45,4.67],Short:[.61,1.75],
   Butter:[.36,3.83],Ollie:[0,2.04],Spin360:[0,2.21]
  }[style]
  const turning=radius>.4
  const tempo=turning?clamp(velocity/8,.67,1.38):1
  const limit=max(0,half-1.05)
  if(manual&&dt>0){
   const response=1-exp(-dt*(straight?15:steer?8:10))
   turn=lerp(turn,steer*(straight?.52:1),response)
   if(abs(turn)<.005)turn=0
   const remaining=max(0,limit-Math.sign(turn)*track)
   const lateral=turn*min(velocity*.56,8)*min(1,remaining/.85)
   track=clamp(track+lateral*dt,-limit,limit)
   heading=-atan2(lateral,velocity)
  }
  // In a turn the rider loads the edge on the inside of the requested arc.
  phase=pop??(manual&&turning?(1+Math.asin(clamp(turn*side,-1,1))/tau)%1:(phase+dt*tempo/period)%1)
  const action=actions[style]
  // Blender keys start on frame one.
  action.time=1/24+phase*(action.getClip().duration-1/24)
  action.paused=true
  mixer.update(dt)
  const margin=max(0,half*.64-.55)
  const amplitude=min(route.moguls?1.12:radius,margin,velocity*period/(tau*tempo)*.84)
  blend=min(1,blend+dt/.46)
  const f=blend*blend*(3-2*blend)
  if(!manual){
   track=clamp(lerp(blendFrom,-side*amplitude*sin(tau*phase),f),-limit,limit)
   heading=lerp(oldHeading,atan2(side*amplitude*cos(tau*phase)*tau*tempo/period,velocity),f)
  }
  const fwd=vec(-sin(yaw),0,-cos(yaw)),across=vec(cos(yaw),0,-sin(yaw))
  const at=anchor.clone().addScaledVector(across,track)
  at.y=ground(at.x,at.z,anchor.y)
  const jump=style==='Spin360'||style==='Ollie'
  const air=jump?max(0,1-((phase-.482)/.182)**2)*(style==='Ollie'?.332:.455)*f:0
  Object.assign(document.body.dataset,{track:track.toFixed(3),limit:limit.toFixed(3),rider:at.toArray().join(','),velocity:velocity.toFixed(4),
   action:style,phase:phase.toFixed(3),jumpHeight:air.toFixed(3)})
  if(!show){
   cam.position.copy(at)
   cam.position.y+=1.72+air
   cam.rotation.y+=heading*.58
   tailY=at.y;lean=pitch;fresh=false
   return
  }
  const sample=(d,l)=>ground(at.x+d*fwd.x+l*across.x,at.z+d*fwd.z+l*across.z,at.y+d*Math.tan(pitch))
  const slope=clamp((sample(.59,0)-sample(-.59,0))/1.18,-1.27,.72)
  const bank=clamp((sample(0,.36)-sample(0,-.36))/.72,-.6,.6)
  const normal=up.clone().addScaledVector(fwd,-slope).addScaledVector(across,-bank).normalize()
  const nose=fwd.clone().applyAxisAngle(up,heading)
  nose.y=slope*cos(heading)-bank*sin(heading)
  nose.normalize()
  const basis=new T.Matrix4().makeBasis(nose.clone().cross(normal).normalize(),normal,nose.negate())
  root.quaternion.setFromRotationMatrix(basis)
  root.position.copy(at);root.visible=true;actor.scale.z=side
  deck.updateWorldMatrix(true,false)
  // Test two rails against real snow; preserve deliberate lift in a jump.
  const origin=deck.getWorldPosition(vec())
  const axis=vec().setFromMatrixColumn(deck.matrixWorld,1).normalize()
  const w=vec().setFromMatrixColumn(deck.matrixWorld,0).normalize()
  // The longitudinal axis of a Blender bone is +Y in bone space.
  let adjust=-Infinity
  const point=vec()
  for(const d of [-.67,-.57,-.35,0,.35,.57,.67]){
   for(const edge of [-1,1]){
    point.copy(origin).addScaledVector(axis,d).addScaledVector(w,edge*(.121+.024*(d/.62)**2))
    const rock=.057*(max(0,abs(d)-.545)/.215)**2.25
    adjust=max(adjust,ground(point.x,point.z,at.y)-point.y-rock)
   }
  }
  root.position.y+=adjust+air+.009
  const center=origin.clone();center.y+=adjust
  fx.update(center,normal,axis,dt,air,style,velocity,phase,ground)

  // Keep the orbit independent of the animated board. Filter terrain heave,
  // with extra ground clearance when the camera orbits onto the uphill side.
  const aim=at.clone()
  tailY=fresh?at.y:lerp(tailY,at.y,1-exp(-dt*14))
  lean=fresh?pitch:lerp(lean,pitch,1-exp(-dt*4))
  aim.y=lerp(at.y,tailY,.34)+.8+air*.55
  const narrow=cam.aspect<.85
  const a=yaw+angle+side*.29+heading*.22
  const panel=narrow&&!document.body.classList.contains('panels-hidden')
  const distance=panel?3.95:narrow?3.34:3.38
  const h=clamp(.19-lean*cos(a-yaw)-tilt,-.2,1.18)
  cam.position.set(sin(a)*cos(h),sin(h),cos(a)*cos(h)).multiplyScalar(distance).add(aim)
  const b=cam.position
  b.y=max(b.y,ground(b.x,b.z,at.y)+.64)
  aim.y+=panel?.59:narrow?.02:.12
  for(let i=1;i<10;i++){
   const t=i/10
   const y=ground(lerp(aim.x,b.x,t),lerp(aim.z,b.z,t),-Infinity)
   b.y=max(b.y,aim.y+(y+.19-aim.y)/t)
  }
  cam.lookAt(aim)
  fresh=false
  document.body.dataset.camera='third'
 }
 return {hide,reset,frame,ground,ollie}
}

function snowFX(scene,pistes){
 const contact=new T.Vector4(0,-1000,0,0),along=new T.Vector2()
 for(const mat of new Set([...pistes.values()].map(p=>p.material))){
  mat.onBeforeCompile=shader=>{
   Object.assign(shader.uniforms,{riderContact:{value:contact},riderDir:{value:along}})
   shader.vertexShader='varying vec3 onPiste;\n'+shader.vertexShader.replace('#include <worldpos_vertex>',
    '#include <worldpos_vertex>\n onPiste=(modelMatrix*vec4(transformed,1.)).xyz;')
   shader.fragmentShader='varying vec3 onPiste; uniform vec4 riderContact;uniform vec2 riderDir;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 vSnow=onPiste-riderContact.xyz;
    if(abs(vSnow.y)<1.7 && dot(vSnow.xz,vSnow.xz)<6.0) {
     float uSnow=dot(vSnow.xz,riderDir);
     float wSnow=dot(vSnow.xz,vec2(-riderDir.y,riderDir.x));
     float trackAO=exp(-uSnow*uSnow*3.9-wSnow*wSnow*27.);
     vec2 offsetSnow=vSnow.xz-vec2(.26,-.29);
     float skierAO=exp(-dot(offsetSnow,offsetSnow)*2.95);
     outgoingLight*=1.-vec3(.55,.49,.38)*(.89*trackAO+.66*skierAO)*riderContact.w;
    }
    #include <opaque_fragment>`)
  }
 }
 const layer=new T.Group()
 scene.add(layer)
 const count=320,positions=new Float32Array(count*3),speeds=positions.slice(),life=new Float32Array(count)
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.BufferAttribute(positions,3))
 const c=document.createElement('canvas')
 c.width=c.height=96
 const ctx=c.getContext('2d'),g=ctx.createRadialGradient(48,48,0,48,48,48)
 g.addColorStop(0,'#ffffffed');g.addColorStop(.22,'#ffffff9e');g.addColorStop(1,'#ffffff00')
 ctx.fillStyle=g;ctx.fillRect(0,0,96,96)
 const points=new T.Points(geo,new T.PointsMaterial({map:new T.CanvasTexture(c),size:.115,color:0xffffff,opacity:.64,transparent:true,depthWrite:false}))
 points.frustumCulled=false;layer.add(points)
 let next=0,wasAir=false
 const random=Math.random
 function hide(){layer.visible=false;contact.w=0;life.fill(0);wasAir=false}
 function update(at,normal,axis,dt,air,style,velocity,phase,sample){
  layer.visible=true
  const lateral=normal.clone().cross(axis).normalize()
  along.set(axis.x,axis.z).normalize()
  contact.set(at.x,at.y,at.z,.91-air)
  const landing=wasAir&&air<.03;wasAir=air>=.03
  const load=sin(phase*tau)
  const intensity=style==='Short'?1:style==='Carve'?.44:.14
  const total=air>.03?0:landing?92:Math.round(dt*intensity*min(1120,141*velocity)*(.22+abs(load)))
  for(let n=0;n<total;n++){
   const i=next++%count
   const spray=(random()-.12)*(1+intensity*2)*(load>0?-1:1)
   const p=at.clone().addScaledVector(axis,-.54+random()*.58)
   p.y=sample(p.x,p.z,p.y)+random()*.08
   p.toArray(positions,i*3)
   lateral.clone().multiplyScalar(spray).addScaledVector(up,.48+random()*(1+intensity)).addScaledVector(axis,random()*velocity*.47).toArray(speeds,i*3)
   life[i]=.18+random()*.38
  }
  for(let i=0;i<count;i++){
   const j=i*3
   if((life[i]-=dt)<0){positions[j+1]=-1e5;continue}
   speeds[j+1]-=dt*9.8
   for(let n=j;n<j+3;n++)positions[n]+=dt*speeds[n]
  }
  geo.attributes.position.needsUpdate=true
 }
 return {update,hide}
}
