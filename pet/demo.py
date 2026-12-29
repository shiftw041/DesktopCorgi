from actions import FRAMES
from pathlib import Path
from PIL import Image
import json,numpy as np
base=Path('work/pet')
out=Path('desktop/media')
def seq(k):
    src=Path('work/next') if k in ('look','sleep','nap','typing','sit','tap') else base
    meta=json.loads((src/k/'index.json').read_text())
    assert meta['min_clearance']>1
    for i in range(meta['count']):
        with Image.open(src/k/('%03d.png'%i)) as im:
            yield im.convert('RGBA'),meta['root']
def webp(images,p,dur,quality=85):
    images[0].save(out/p,save_all=True,append_images=images[1:],quality=quality,method=3,loop=0,duration=dur,kmin=7,kmax=14)
    with Image.open(out/p) as im:
        print(p,len(images),im.n_frames,im.size,flush=True)
        edge=100000
        for i in range(im.n_frames):
            im.seek(i);x,y,r,b=im.convert('RGBA').getbbox()
            edge=min(edge,x,y,im.width-r,im.height-b)
        assert edge>0
def run():
    for k in ['front','rear','water','stretch','hello','peek','nap','typing','sleep','spin','run']:
        imgs=[p for p,r in seq(k)]
        webp(imgs,k+'.webp',np.diff(np.rint(np.arange(len(imgs)+1)*1000/30)).astype('i').tolist(),89)
    imgs=[];dt=[]
    for k in ('front','prize','spin','offer','peek','water','stretch','hello'):
        N=FRAMES[k]
        for i,(im,root) in enumerate(seq(k)):
            if k=='prize' and i>=40:break
            fast=k in ['spin','front']
            if not fast and i%2:continue
            canvas=Image.new('RGBA',(822,660))
            canvas.paste(im,(339-root[0],594-root[1]))
            imgs.append(canvas.resize((412,330),Image.Resampling.LANCZOS))
            dt.append((33 if fast else 67) if i!=N-1 else 66)
    webp(imgs,'Nemo-new.webp',dt,82)
if __name__=='__main__':run()
