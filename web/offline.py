"""Build the standalone Nemo.html from the GitHub Pages site, using Python 3.9+."""
from pathlib import Path
import base64, json, sys
root=Path('docs')
assets=root/'assets'
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop/Nemo.html')
out.parent.mkdir(exist_ok=True,parents=True)
def read(p):return p.read_text(encoding='utf8')
def encode(p):return base64.b64encode(p.read_bytes()).decode('ascii')
types={'.webp':'image/webp','.svg':'image/svg+xml','.png':'image/png','.webm':'video/webm','.mp4':'video/mp4','.gz':'application/octet-stream'}
page=read(root/'index.html')
for f in ['paw.svg','cover.webp']:
    p=assets/f
    page=page.replace('assets/'+f,'data:'+types[p.suffix]+';base64,'+encode(p))
page=page.replace('href="./"','href="#"').replace('<link rel="stylesheet" href="style.css">','<style>\n'+read(root/'style.css')+'</style>')
page=page.replace('<meta property="og:image" content="https://shiftw041.github.io/DesktopCorgi/assets/Nemo.png">','')
a,b=page.split('<script src="player.js"></script>')
with out.open('w',encoding='utf8',newline='\n') as stream:
    stream.write(a)
    stream.write('<script>\nwindow.nemoMotions='+read(assets/'motions.json')+'\n')
    stream.write("""window.nemoFiles=Object.create(null)
function include(name,type){
 const el=document.getElementById('bin-'+name)
 let url
 Object.defineProperty(window.nemoFiles,name,{get(){
   if(url)return url
   const s=el.textContent,parts=[]
   for(let i=0;i<s.length;i+=65536){
     const raw=atob(s.slice(i,i+65536))
     const a=new Uint8Array(raw.length)
     for(let j=0;j<a.length;j++)a[j]=raw.charCodeAt(j)
     parts.push(a)
   }
   url=URL.createObjectURL(new Blob(parts,{type}))
   el.remove();el.textContent=''
   return url
 }})
}
</script>
""")
    for p in sorted(assets.iterdir()):
        if p.name in ('model.js','motions.json','cover.webp','paw.svg'):continue
        stream.write('<script type="application/octet-stream" id="bin-'+p.name+'">')
        stream.write(encode(p))
        stream.write('</script>\n<script>include('+json.dumps(p.name)+','+json.dumps(types[p.suffix])+')</script>\n')
    for path in [assets/'model.js',root/'player.js']:
        stream.write('<script>\n'+read(path).replace('</script','<\\/script')+'\n</script>\n')
    stream.write(b)
print(out,out.stat().st_size,flush=True)
