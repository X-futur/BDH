const fs=require('fs'),pack=require('./pack-terrain.cjs')
const {buildSync}=require('esbuild'),icons=require('lucide')
const js=buildSync({entryPoints:['snowboard.js'],bundle:true,write:false,minify:true}).outputFiles[0].text
function tag([name,attrs,kids=[]]){
 return '<'+name+' '+Object.entries(attrs).map(([k,v])=>k+'="'+v+'"').join(' ')+'>'+kids.map(tag).join('')+'</'+name+'>'
}
let html=fs.readFileSync('snowboard.htm','utf8').replace(/ICON_(\w+)/g,(_,k)=>tag(icons[k]))
const embed=(name,path,zip=true)=>{
 let buf=fs.readFileSync(path)
 if(name==='model')buf=require('./rider/join-snow.cjs')(buf)
 return '<script type="application/octet-stream" id="'+name+'">'+(zip?pack(name,buf):buf.toString('base64'))+'</script>'
}
html+=embed('model','Beidahu.glb')+embed('meta','assets/ride.json')+embed('wood','assets/forest.npy')+embed('dem','assets/terrain.npy')+embed('branch','assets/near.glb')
for(let i=0;i<3;i++)html+=embed('tree'+i,'assets/tree'+i+'.png',false)
html+=embed('carpetMesh','assets/Carpets.glb')+embed('carpetPaths','assets/carpets.json')+embed('atlasImage','assets/atlas.jpg',false)
html+=embed('athlete','rider/Mei.glb')
const output=process.argv[2]||'Terrain.html'
fs.writeFileSync(output,html+'<script>'+js+'</script></body></html>')
console.log(output,fs.statSync(output).size)
