const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const model=require('node:fs').readFileSync(__dirname+'/Mei.glb')
const glb=JSON.parse(model.subarray(20,20+model.readUInt32LE(12)))
// Both drawcord tips must be in the hood mesh, never transformed by a wrist.
const mittens=glb.meshes.find(m=>m.name.includes('Mittens'))
const hood=glb.meshes.find(m=>m.name.includes('Hood'))
const tips=hood.primitives.find(p=>glb.materials[p.material].name.includes('champagne'))
const bounds=glb.accessors[tips.attributes.POSITION]
assert(mittens.primitives.every(p=>glb.accessors[p.attributes.POSITION].max[1]<1),
 'Floating geometry above the mittens')
assert(bounds.min[0]<-.07&&bounds.max[0]>.07,'Missing left or right hood drawcord')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
 try{
 for(const mobile of [false,true]){
  const width=mobile?390:1440
  const page=await browser.newPage({viewport:{width,height:mobile?844:900},hasTouch:mobile})
  const errors=[]
  page.on('pageerror',e=>errors.push(String(e)))
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,640))})
  await page.goto(pathToFileURL(process.cwd()+'/Terrain.html').href)
  const wait=async camera=>page.waitForSelector('body[data-camera="'+camera+'"]',{timeout:30000})
  await wait('third')
  const click=async id=>page.locator('#'+id).click()
  await page.screenshot({path:'rider/'+width+'-start.jpg',quality:92})
  assert.equal(await page.getAttribute('#pilot','aria-pressed'),'true')
  await click('play')
  const frozen=await page.getAttribute('body','data-eye')
  await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
  assert.equal(await page.getAttribute('body','data-camera'),'third')
  assert.equal(await page.getAttribute('body','data-eye'),frozen)
  await click('play')
  await click('pilot')
  const seek=async t=>page.locator('input').evaluate((o,t)=>{o.value=t;o.dispatchEvent(new Event('input'))},t)
  await click('play');await wait('first')
  await seek(3320);await wait('first')
  await click('play');await wait('third')
  await click('follow');await wait('first')
  await click('follow');await wait('third')
  for(const mode of ['carpet','lift','walk','air']){
   await click(mode);await wait('first')
   assert(!await page.isVisible('#rideTools'))
  }
  await click('ski')
  await wait('third')
  if(mobile)await click('foot')
  await page.selectOption('#route','3')
  await seek(4620)
  const cases=[['Carve',.25],['Edge',.78],['Short',.72],['Butter',.29],['Ollie',.49],['Spin360',.47]]
  for(const [style,t] of cases){
   await page.selectOption('#trick',style)
   await page.waitForFunction(([style,t])=>{
    const d=document.body.dataset
    return d.action===style&&Math.abs(+d.phase-t)<.042 && (t<.44||t>.5||+d.jumpHeight>.19)
   },[style,t],{timeout:13000})
   const pixels=await page.evaluate(()=>{
    const c=document.querySelector('canvas')
    const g=c.getContext('webgl2'),a=new Uint8Array(c.width*c.height*4)
    g.readPixels(0,0,c.width,c.height,g.RGBA,g.UNSIGNED_BYTE,a)
    let n=0
    for(let i=0;i<a.length;i+=4)if(a[i+2]>a[i]+40&&a[i]>a[i+1]+12)n++
    return n
   })
   await page.screenshot({path:'rider/'+width+'-'+style+'.jpg',quality:95})
   console.log(width,style,pixels)
   assert(pixels>60,'rider pixels '+pixels)
  }
  const crossing=require('../assets/ride.json').trails.find(r=>r.name==='D30之字线')
  const slot=await page.locator('#route option').filter({hasText:crossing.name}).getAttribute('value')
  await page.selectOption('#route',slot)
  await page.selectOption('#trick','Carve')
  const k=crossing.s.findIndex(s=>s>=817)
  const arc=crossing.arc[k-1]+(crossing.arc[k]-crossing.arc[k-1])*(817-crossing.s[k-1])/(crossing.s[k]-crossing.s[k-1])
  await seek(Math.floor(10000*(arc-2)/crossing.arc.at(-1)))
  await page.waitForFunction(d=>Math.abs(+document.body.dataset.distance-d)<1,arc)
  await page.screenshot({path:'rider/'+width+'-crossing.jpg',quality:94})
  await seek(10000);await wait('first')
  await click('again');await wait('third')
  assert.deepEqual(errors,[])
  await page.close()
 }
 console.log('Rider PASS')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
