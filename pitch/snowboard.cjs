const fs=require('fs'),z=require('zlib')
const {buildSync}=require('esbuild'),icons=require('lucide')
const js=buildSync({entryPoints:['snowboard.js'],bundle:true,write:false,minify:true}).outputFiles[0].text
function tag([name,attrs,kids=[]]){
 return '<'+name+' '+Object.entries(attrs).map(([k,v])=>k+'="'+v+'"').join(' ')+'>'+kids.map(tag).join('')+'</'+name+'>'
}
let html=fs.readFileSync('snowboard.htm','utf8').replace(/ICON_(\w+)/g,(_,k)=>tag(icons[k]))
const embed=(name,path,zip=true)=>{
 let buf=fs.readFileSync(path)
 return '<script type="application/octet-stream" id="'+name+'">'+(zip?z.gzipSync(buf,{level:5}):buf).toString('base64')+'</script>'
}
html+=embed('model','Beidahu.glb')+embed('meta','assets/tour.json')+embed('wood','assets/forest.npy')+embed('dem','assets/terrain.npy')+embed('branch','assets/near.glb')
for(let i=0;i<3;i++)html+=embed('tree'+i,'assets/tree'+i+'.png',false)
html+=embed('carpetMesh','assets/Carpets.glb')+embed('carpetPaths','assets/carpets.json')+embed('atlasImage','assets/atlas.jpg',false)
fs.writeFileSync('Snowboard.html',html+'<script>'+js+'</script></body></html>')
console.log('tour',html.length)
