import * as T from 'three'
const {cos,sin,PI,atan2,hypot}=Math
export function vehicle(chair,n){
 const frame=new T.Group()
 function box(x,y,z,w,h,d,color,ang=0,alpha=1){
  let m=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color,roughness:.45,transparent:alpha<1,opacity:alpha,depthWrite:alpha===1}))
  m.position.set(x,y,z);m.rotation.x=ang;frame.add(m)
 }
 const metal=0x2b3742,edge=0x687780,trim=0xc3352b,W=.295*n
 if(chair){
  box(0,-.395,-.58,W*2,.054,.055,metal)
  box(0,-.383,-.57,W*1.98,.012,.062,edge)
  box(0,-.89,0,2*W,.12,.6,0x931e22)
  for(let s of [-1,1]){
   box(W*s,.03,-.25,.05,1.09,.05,metal,.74)
   box(W*s,.04,.28,.06,1.98,.064,metal)
   box(.15*s,-.73,-.25,.193,.19,.61,0x1a324b)
   box(.15*s,-1.042,-.55,.164,.62,.172,0x1f303a,.32)
   box(.15*s,-1.255,-.67,.16,.227,.32,0xc44721)
   box(.15*s,-1.36,-.76,.134,.045,1.74,0xd86829)
   box(.15*s,-1.319,-1.694,.134,.04,.142,0xff8628,.48)
   box(.15*s,-1.332,-1.355,.135,.01,.15,0x1c313d)
  }
  for(let j=0;j<n;j++)box((j-(n-1)/2)*.59,-.45,.29,.56,.94,.13,metal)
  box(.355,-.9,-.704,.036,1.03,.041,edge,.21)
  box(.1,-1.407,-.80,.69,.037,.06,metal)
 }else{
  const w=n===6?.96:1.12
  box(0,.64,0,2*w,.15,1.9,metal)
  box(0,-1.29,0,2*w,.13,1.9,metal)
  for(let s of [-1,1]){
   box(s*(w-.03),0,0,.06,2.22,1.8,0x7da8be,0,.125)
   box(0,-.97,s*.89,w*2,.71,.11,metal)
   box(0,-.595,s*.87,2*w,.059,.12,edge)
   box(0,.52,s*.88,2*w,.13,.12,metal)
   box(0,-.03,s*.887,w*2,1.15,.012,0x9bc4d7,0,.1)
   box(0,-.42,s*.763,w*2,.028,.03,edge)
   for(let k of [-1,1])box(k*(w-.1),-.19,s*.856,.104,1.65,.11,metal)
   box(s*w*.86,-.73,0,.32,.21,1.67,0xb42e2d)
   box(s*w*.975,-.30,0,.085,.73,1.6,0x212e39)
   box(s*w*.65,-.04,-.855,.03,1.22,.052,metal)
  }
 }
 return frame
}
export function indexAt(a,d){
 let l=0,r=a.length-1
 if(d<=0)return 0
 if(d>=a[r])return r
 while(r>l+1){let m=(l+r)>>1;if(a[m]<=d)l=m;else r=m}
 return l+(d-a[l])/(a[r]-a[l])
}
export function value(a,i){
 const j=Math.floor(i)
 return a[j]+((a[j+1]??a[j])-a[j])*(i-j)
}
export function dashboard(data,route,index,eye,isLift,velocity){
 const $=x=>document.getElementById(x)
 const ctx=$('smallmap').getContext('2d'),W=528,H=284
 ctx.clearRect(0,0,W,H)
 const line=route.path,t=index/(line.length-1)
 function label(text,x,y,color='#d1e2e5'){
  ctx.fillStyle=color;ctx.font='500 21px system-ui';ctx.fillText(text,x,y)
 }
 if(isLift){
  const v=route.views[Math.round(200*t)]
  $('category').textContent=route.seats+' 人'+(route.chair?'敞开吊椅':'封闭吊厢')+' · '+route.status
  $('readout').innerHTML=Math.round(100*t)+'% <small>模拟 '+route.rate+' m/s</small>'
  $('landmark').innerHTML='下方　'+v[0]+'<br>上行左侧　'+(v[1]||'林地 / 空地')+'<br>上行右侧　'+(v[2]||'林地 / 空地')
  const {x,z}=eye,d=line.at(-1).clone().sub(line[0]);d.y=0;d.normalize()
  const project=p=>[264+((p.x-x)*(-d.z)+(p.z-z)*d.x)*.75,167-((p.x-x)*d.x+(p.z-z)*d.z)*.75]
  for(const [lines,color,width] of [[data.trails,'#bbd6de',0],[data.lifts,'#72999b',2],[[route],'#ffd381',5]]){
   for(let r of lines){
    ctx.beginPath()
    for(let q of r.path)ctx.lineTo(...project(q))
    ctx.strokeStyle=color;ctx.lineWidth=width||Math.max(3,r.width*.50);ctx.stroke()
   }
  }
  ctx.beginPath();ctx.arc(264,167,10,0,2*PI);ctx.fillStyle='#f67846';ctx.fill()
  ctx.strokeStyle='#fff';ctx.lineWidth=3;ctx.stroke()
  ctx.fillStyle='#153845';ctx.fillRect(0,0,154,42)
  label('↑ 上行方向',15,28)
 }else{
  const s=value(route.s,index),g=value(route.pitch,index),a=atan2(g,100)*180/PI
  $('category').textContent='估算纵坡 · 水平 100 米窗口'
  $('readout').innerHTML=a.toFixed(1)+'° <small>'+g.toFixed(1)+'%　'+Math.round(velocity*3.6)+' km/h</small>'
  $('landmark').innerHTML='水平里程　'+Math.round(s)+' / '+Math.round(route.s.at(-1))+' m<br>最陡百米　'+route.peak+'–'+(route.peak+100)+' m'
  const X=i=>22+484*route.s[i]/route.s.at(-1)
  const Y=i=>241-179*route.pitch[i]/70
  for(let i=1;i<line.length;i++){
   ctx.strokeStyle=route.pitch[i]>40?'#ff916e':route.pitch[i]>25?'#ffd37c':'#85dcc5'
   ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(X(i-1),Y(i-1));ctx.lineTo(X(i),Y(i));ctx.stroke()
  }
  ctx.fillStyle='#ffffff42';ctx.fillRect(22,241,484,2)
  ctx.fillStyle='white';ctx.fillRect(22+484*s/route.s.at(-1),56,3,190)
  label('纵坡变化  %',22,37);label('模拟速度',407,37)
 }
}
