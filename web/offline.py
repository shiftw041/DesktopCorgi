"""Build the single-file page and a directly openable ZIP. Run from the repo root."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from base64 import b64encode
import json, sys
site=Path('docs')
assets=site/'assets'
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('desktop/Nemo.html')
out.parent.mkdir(exist_ok=True,parents=True)
read=lambda p:p.read_text(encoding='utf8')
motions=json.loads(read(assets/'motions.json'))
poses=motions['names']+['stand']
files=['Nemo.mp4','Nemo.webp','Nemo-views.webp','ref0.webp','ref1.webp','idle.webp','pet-look.webp','pet-tap.webp','pet-hold.webp','wings.webp','cover.webp','paw.svg']
files += [k+'.webp' for k in poses]+['views/'+k+'.webp' for k in poses]
types={'.mp4':'video/mp4','.webp':'image/webp','.svg':'image/svg+xml'}
page=read(site/'index.html').replace('?v=webpet2','')
page=page.replace('href="./"','href="#home"').replace('<meta property="og:image" content="https://shiftw041.github.io/DesktopCorgi/assets/Nemo.png">','')
page=page.replace('<link rel="stylesheet" href="style.css">','<style>\n'+read(site/'style.css')+'</style>')
player=read(site/'player.js').replace('</script','<\\/script')
pre,post=page.split('<script src="player.js"></script>')
with ZipFile(out.with_name('DesktopCorgi-offline.zip'),'w',compression=ZIP_DEFLATED,compresslevel=3) as z:
    z.writestr('Nemo.html',pre+'<script>\n'+player+'\n</script>'+post)
    for name in files:z.write(assets/name,'assets/'+name)
# Inline only the lightweight pet. No GLB, external requests or 3D runtime.
def data(p):return b64encode(p.read_bytes()).decode('ascii')
for k in ['paw.svg','idle.webp']:
    pre=pre.replace('assets/'+k,'data:'+types[(assets/k).suffix]+';base64,'+data(assets/k))
with out.open('w',encoding='utf8',newline='\n') as dest:
    dest.write(pre)
    dest.write("""<script>
window.nemoFiles=Object.create(null)
function register(name,type){
  let url
  Object.defineProperty(window.nemoFiles,name,{get(){
    if(url)return url
    const el=document.getElementById('file-'+name),s=el.textContent,parts=[]
    for(let i=0;i<s.length;i+=65536){
      const text=atob(s.slice(i,i+65536)),buf=new Uint8Array(text.length)
      for(let j=0;j<buf.length;j++)buf[j]=text.charCodeAt(j)
      parts.push(buf)
    }
    url=URL.createObjectURL(new Blob(parts,{type}))
    el.textContent='';el.remove()
    return url
  }})
}
window.nemoFiles['idle.webp']=document.getElementById('cover').src
</script>
""")
    for name in files:
        if name in ('paw.svg','idle.webp'):continue
        p=assets/name
        dest.write('<script type="application/octet-stream" id="file-'+name+'">'+data(p)+'</script>\n')
        dest.write('<script>register('+json.dumps(name)+','+json.dumps(types[p.suffix])+')</script>\n')
    dest.write('<script>\n'+player+'\n</script>'+post)
print('Built',out,out.stat().st_size,out.with_name('DesktopCorgi-offline.zip').stat().st_size,flush=True)
