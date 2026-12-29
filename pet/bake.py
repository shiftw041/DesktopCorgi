from actions import *
from time import perf_counter
from PIL import Image
BASE=Path('work/pet')
RATE=4.50
EYE=(7,0,0)
def projection(st,k):
    samples=[]
    for i in range(FRAMES[k]):
        ps,expr=motion(k,i/30)
        pts=[]
        for key,(a,w) in st[0].items():
            if key not in ps:continue
            R,t=ps[key];step=40 if key in KEYS else 6
            p=a[0][::step]
            v=p@R.T+t
            if w is not None:
                q,b=ps['Head' if key=='Body' else 'Fore'+key[-1]]
                v+=(p@q.T+b-v)*w[::step]
            if key=='Bass' and k in ('front','rear'):v[:,1]=np.maximum(1.25,v[:,1])
            pts.append(v)
        v=np.vstack(pts)@rot(*EYE).T
        samples.append([*v.min(0)[:2],*v.max(0)[:2]])
    a=np.array(samples)
    low=np.floor(a[:,:2].min(0)/2)*2-6;high=np.ceil(a[:,2:].max(0)/2)*2+6
    return dict(w=int((high[0]-low[0])*RATE),h=int((high[1]-low[1])*RATE),
                scale=RATE,center=((high+low)*.5).tolist(),view=EYE,ss=2)
def start(k,st):
    out=(Path('work/next') if k in ('look','nap','sleep','typing','tap','sit') else BASE)/k;out.mkdir(exist_ok=True)
    N=FRAMES[k];cfg=projection(st,k)
    print(k,N,cfg,flush=True)
    x0=int(round(cfg['w']/2-cfg['center'][0]*RATE))
    y0=int(round(cfg['h']/2+cfg['center'][1]*RATE))
    log={'root':[x0,y0],'scale':RATE,'count':N,'config':cfg}
    (out/'index.json').write_text(json.dumps(log))
    tic=perf_counter();edge=10000
    for i in range(N):
        im=render2(evaluate(st,k,i),**cfg)
        box=im.getbbox()
        margin=min(box[0],box[1],im.width-box[2],im.height-box[3])
        edge=min(edge,margin)
        assert margin>1,(k,i,box)
        im.save(out/('%03d.png'%i),compress_level=1)
        if i%50==0:print(k,i,round(perf_counter()-tic,1),flush=True)
    print('done',k,edge,round(perf_counter()-tic,1),flush=True)
    log['min_clearance']=edge
    (out/'index.json').write_text(json.dumps(log))
if __name__=='__main__':
    st=gear()
    for k in sys.argv[1:]:start(k,st)


