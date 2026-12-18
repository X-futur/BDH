const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  const page=await b.newPage({viewport:{width:1300,height:760}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  await page.goto(pathToFileURL(process.cwd()+'/Terrain.html').href)
  await page.waitForSelector('body[data-ready]')
  const key=page.keyboard, click=id=>page.click('#'+id)
  const read=()=>page.evaluate(()=>({...document.body.dataset}))
  const wait=(f,v)=>page.waitForFunction(f,v,{timeout:10000})
  const step=()=>page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))))
  await page.selectOption('#route','10')
  await page.locator('input').evaluate(o=>{o.value=890;o.dispatchEvent(new Event('input'))})
  await step()
  await key.down('d')
  await wait(()=>+document.body.dataset.track>3)
  await page.screenshot({path:'rider/manual.jpg',quality:91})
  await key.up('d')
  assert.equal(await page.getAttribute('#pilot','aria-pressed'),'true')
  let d=await read()
  assert.equal(d.velocity,d.cruise)
  // Hold Space with the pause button focused: it must not click that button.
  await page.focus('#play')
  await key.down('Space')
  await wait(()=>+document.body.dataset.jumpHeight>.16)
  const before=await page.evaluate(()=>{
   const d={...document.body.dataset}
   document.querySelector('#play').click()
   return d
  })
  assert.equal(before.action,'Ollie')
  assert.equal(before.camera,'third')
  await step()
  const frozen=await read()
  for(const k of ['camera','eye','phase','track','distance','jumpHeight','rider'])assert.equal(frozen[k],before[k],k)
  await page.screenshot({path:'rider/manual-ollie.jpg',quality:92})
  await click('play')
  await wait(()=>document.body.dataset.action==='Carve'&&+document.body.dataset.jumpHeight===0)
  await key.down('Space')
  await step()
  assert.equal((await read()).action,'Carve')
  await key.up('Space')
  console.log('Ollie pause/resume and held Space PASS')
  await click('follow')
  await wait(()=>document.body.dataset.camera==='first')
  await key.press('Space')
  await wait(()=>+document.body.dataset.jumpHeight>.14)
  assert.equal((await read()).camera,'first')
  await wait(()=>document.body.dataset.action==='Carve')
  await key.down('a')
  await wait(()=>+document.body.dataset.track< -2)
  await key.up('a')
  await click('play');await step()
  d=await read()
  await key.press('d');await step()
  assert.equal((await read()).track,d.track)
  assert.equal((await read()).distance,d.distance)
  await click('play');await click('follow')
  await wait(()=>document.body.dataset.camera==='third')
  await key.down('s')
  await wait(()=>+document.body.dataset.velocity<+document.body.dataset.cruise-.45)
  await key.up('s')
  await key.down('w')
  await wait(()=>document.body.dataset.velocity===document.body.dataset.cruise)
  await key.up('w')
  await click('foot')
  await key.down('d')
  for(const rate of [1,2,4]){
   if(rate>1)await click('rate')
   const samples=await page.evaluate(async()=>{
    const frame=()=>new Promise(r=>requestAnimationFrame(r)),d=document.body.dataset
    let prev=await frame(),start=+d.distance,values=[]
    for(let i=0;i<12;i++){
     const t=await frame()
     values.push([(+d.distance-start)/(+d.velocity*Math.min(.115,(t-prev)/1000)), +d.track, +d.limit])
     prev=t;start=+d.distance
    }
    return values
   })
   console.log('rate',rate,samples.at(-1))
   assert(samples.every(([v,x,m])=>Math.abs(v-rate)<.04&&Math.abs(x)<=m+.001))
  }
  await page.locator('input').evaluate(o=>{o.value=2390;o.dispatchEvent(new Event('input'))})
  const bend=await page.evaluate(async()=>{
   const data=document.body.dataset
   let narrow=Infinity,peak=0,excess=0
   for(let i=0;i<450;i++){
    await new Promise(r=>requestAnimationFrame(r))
    narrow=Math.min(narrow,+data.limit)
    peak=Math.max(peak,+data.track)
    excess=Math.max(excess,Math.abs(+data.track)-Number(data.limit))
    if(+document.querySelector('input').value>2690)break
   }
   return {narrow,peak,excess}
  })
  console.log('D15 bend',bend)
  assert(bend.narrow<1.8&&bend.peak>4&&bend.excess<.002)
  await key.up('d')
  await click('pilot')
  assert.equal(await page.getAttribute('#pilot','aria-pressed'),'false')
  await click('walk')
  assert(!await page.isVisible('#pilot'))
  assert.deepEqual(errors,[])
  console.log('WASD PASS')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
