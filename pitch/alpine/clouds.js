import * as T from 'three'

// World-space, wind-driven layers. The scene depth buffer hides cloud behind the ridges.
export function cloudSea(scene){
 const group=new T.Group()
 const wind={value:0},fade={value:0}
 const vertexShader=`
 uniform float wind,level;
 varying vec3 vWorld;
 varying float peak;
 float hash(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
 float noise(vec2 p){
  vec2 a=floor(p),b=fract(p); b=b*b*(3.-2.*b);
  return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);
 }
 void main(){
  vec3 p=position;
  vec2 uv=(p.xz+vec2(wind*1.8,wind*.8))/360.+level*.113;
  peak=noise(uv)*.57+noise(uv*2.25)*.26+noise(uv*4.7)*.17;
  p.y+=peak*144.-72.;
  vWorld=p;
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
 }`
 const fragmentShader=`
 uniform float wind,level,fade;
 varying vec3 vWorld;
 varying float peak;
 float hash(vec2 p){
  vec3 q=fract(p.xyx*vec3(.1031,.103,.0973)); q+=dot(q,q.yzx+33.33);
  return fract((q.x+q.y)*q.z);
 }
 float n(vec2 p){
  vec2 a=floor(p),b=fract(p); b=b*b*(3.-2.*b);
  return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);
 }
 void main(){
  float d=distance(cameraPosition,vWorld);
  if(d<95.)discard;
  vec2 st=(vWorld.xz+vec2(wind*1.8,wind*.8))/215.+level*.24;
  float f=n(st)*.44+n(st*2.17)*.28+n(st*5.19)*.17+n(st*13.3)*.08+n(st*34.)*.03;
  float l=clamp(.62*peak+.56*f+.07*level-.24,0.,1.);
  vec3 c=mix(vec3(.54,.68,.83),vec3(1.,.99,.974),smoothstep(.14,.82,l));
  float opacity=level<.5?.95:smoothstep(.23,.83,f*.76+peak*.4)*.72;
  opacity*=fade*smoothstep(95.,370.,d)*(1.-smoothstep(5700.,8800.,d));
  gl_FragColor=vec4(mix(c,vec3(.84,.90,.97),smoothstep(2100.,8000.,d)),opacity);
 }`
 for(let i=0;i<4;i++){
  const geometry=new T.PlaneGeometry(17800,17800,280,280)
  geometry.rotateX(-Math.PI/2);geometry.translate(0,837+i*30,0)
  const m=new T.ShaderMaterial({vertexShader,fragmentShader,transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:{wind,fade,level:{value:i}}})
  m.forceSinglePass=true
  const p=new T.Mesh(geometry,m);p.renderOrder=30+i;p.frustumCulled=false;group.add(p)
 }
 scene.add(group)
 return function update(t,height,show){
  wind.value=t*.001
  fade.value=show?T.MathUtils.smoothstep(height,838,997):0
  group.visible=fade.value>.001
  document.body.dataset.cloud=group.visible?'on':'off'
 }
}
