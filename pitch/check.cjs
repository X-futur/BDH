const {chromium}=require('playwright-core')
const assert=require('assert'),url=require('url')
;(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
 try {
 for(const mobile of [false,true]){
  const p=await b.newPage({viewport:mobile?{width:390,height:844}:{width:1300,height:760},hasTouch:mobile})
  const name=mobile?'phone':'desktop',errors=[]
  p.on('pageerror',e=>{console.log(e.message);errors.push(e.message)})
  p.on('console',m=>{if(m.type()==='error'||m.type()==='warning')console.log(m.text().slice(0,300))})
  await p.goto(url.pathToFileURL(process.cwd()+'/Ride.html').href,{waitUntil:'domcontentloaded',timeout:60000})
  await p.waitForSelector('body[data-ready]',{timeout:60000})
  const shot=async mode=>{
   await p.waitForSelector('body[data-mode='+mode+']')
   const res=await p.evaluate(()=>{
    const c=document.querySelector('canvas'),g=c.getContext("webgl2"),buf=new Uint8Array(c.width*c.height*4)
    g.readPixels(0,0,c.width,c.height,g.RGBA,g.UNSIGNED_BYTE,buf)
    let colors=new Set()
    for(let i=0;i<buf.length;i+=68)colors.add((buf[i]>>3)*1024+(buf[i+1]>>3)*32+(buf[i+2]>>3))
    return [colors.size,document.body.dataset.eye,document.querySelector('nav').getBoundingClientRect().right<=innerWidth]
   })
   console.log(name,mode,res)
   await p.screenshot({path:name+mode+'.jpg',quality:90,timeout:60000})
   assert(res[0]>22&&res[2])
  }
  await shot('lift')
  await p.click('#jump')
  await p.screenshot({path:name+'below.jpg',quality:90})
  await p.selectOption('#route',{label:'G 索 · 吊厢'})
  await p.waitForFunction(()=>document.querySelector('#category').textContent.includes('吊厢'))
  await p.screenshot({path:name+'cabin.jpg',quality:90})
  await p.click('#air')
  await shot('air')
  for(let mode of ['walk','ski','lift']){
   await p.locator('#'+mode).click({timeout:60000})
   const before=await p.evaluate(()=>document.body.dataset.eye)
   let touch
   if(mode==='walk'&&mobile){
    const c=await p.context().newCDPSession(p)
    const r=await p.locator('#stick').boundingBox()
    touch=type=>c.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:r.x+50,y:r.y+12}]})
    await touch('touchStart')
   }else if(mode==='walk')await p.keyboard.down('w')
   await p.waitForFunction(a=>a!==document.body.dataset.eye,before,{timeout:40000})
   if(touch)await touch('touchEnd')
   else if(mode==='walk')await p.keyboard.up('w')
   await shot(mode)
   if(mode==='ski'){
    await p.selectOption('#route',{label:'D14青云大道'})
    await p.waitForFunction(()=>document.querySelector('#title').textContent==='D14青云大道')
    await p.click('#jump')
    await p.waitForFunction(()=>parseFloat(document.querySelector('input').value)>3300)
    await p.click('#play')
    await p.screenshot({path:name+'peak.jpg',quality:91})
    await p.click('#rate')
    assert.equal(await p.locator('#rate').innerText(),'2×')
    const eye=await p.evaluate(()=>document.body.dataset.eye)
    await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
    assert.equal(await p.evaluate(()=>document.body.dataset.eye),eye)
   }
  }
  assert(!errors.length)
  await p.close()
 }
 console.log('PASS')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
