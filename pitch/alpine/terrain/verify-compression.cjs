// Run with two standalone HTML paths, using the same Chrome renderer for both.
const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const {createHash}=require('node:crypto')
async function capture(browser,file,viewport){
 const page=await browser.newPage({viewport,offline:true,hasTouch:viewport.width<500})
 const errors=[]
 page.on('pageerror',e=>errors.push(String(e)))
 await page.addInitScript(()=>{
  let seed=305419896,t=1000,queue=[]
  Math.random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  performance.now=()=>t
  window.requestAnimationFrame=cb=>queue.push(cb)
  window.step=()=>{
   t+=40
   const callbacks=queue.splice(0)
   for(const cb of callbacks)cb(t)
  }
 })
 await page.goto(pathToFileURL(file).href,{timeout:60000})
 await page.waitForFunction(()=>document.body.dataset.ready,null,{polling:100,timeout:60000})
 const shots={}
 for(const scene of ['D12','follow','field','lift','carpet','walk','air']){
  await page.evaluate(scene=>{
   if(scene!=='D12')document.getElementById(scene).click()
   window.step()
   window.step()
  },scene)
  const png=await page.screenshot({timeout:15000})
  shots[scene]=createHash('sha256').update(png).digest('hex')
 }
 await page.close()
 assert.deepEqual(errors,[])
 assert.equal(new Set(Object.values(shots)).size,7)
 return shots
}
;(async()=>{
 const [original,compressed]=process.argv.slice(2)
 assert(original&&compressed&&original!==compressed)
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
 try{
  for(const viewport of [{width:1300,height:760},{width:390,height:844}]){
   const baseline=await capture(browser,original,viewport)
   const result=await capture(browser,compressed,viewport)
   assert.deepEqual(result,baseline)
   console.log(viewport,'identical PNGs:',Object.keys(result))
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
