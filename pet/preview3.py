"""Transparent previews for the two new actions and the standing nap."""
import demo
from demo import seq,webp,np,Image,Path
demo.out=Path('work/next/media')
demo.out.mkdir(exist_ok=True,parents=True)
for k in ('nap','sleep','typing'):
    seqs=[p for p,r in seq(k)]
    webp(seqs,k+'.webp',np.diff(np.rint(np.arange(len(seqs)+1)*1000/30)).astype('i').tolist(),90)
    del seqs
sleeper=list(seq('sleep'))
writer=list(seq('typing'))
imgs=[]
for i,(p,(x,y)) in enumerate(sleeper):
    q,(x2,y2)=writer[round(i*(len(writer)-1)/(len(sleeper)-1))]
    im=Image.new('RGBA',(774,452))
    im.alpha_composite(p,(253-x,419-y))
    im.alpha_composite(q,(599-x2,419-y2))
    imgs.append(im.resize((542,317),Image.Resampling.LANCZOS))
webp(imgs,'Nemo-v3.webp',np.diff(np.rint(np.arange(len(imgs)+1)*1000/30)).astype('i').tolist(),88)

