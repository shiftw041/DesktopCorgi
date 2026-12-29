"""Pre-render the web pet from the desktop poses. Run in the project root after the desktop mesh build."""
import sys,os,math,json,time
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,'pet')
from actions import *
from butterfly import moth
from PIL import Image
root=Path('docs/assets')
cfg=json.loads((root/'motions.json').read_text(encoding='utf8'))
folder=root/'views'
folder.mkdir(exist_ok=True)
def save(im,path,quality):
    im.save(path,format='WEBP',quality=quality,method=4)
    print(path.name,path.stat().st_size,flush=True)
def test(im,i):
    x,y,r,b=im.getbbox()
    assert min(x,y,im.width-r,im.height-b)>1, (i,im.getbbox())
def angles(k,st):
    i=cfg['poster'][cfg['names'].index(k)] if k!='stand' else 0
    ms=evaluate(st,k if k!='stand' else 'lift',i)
    # Use one consistent orbit and framing for an entire revolution.
    cloud=np.vstack([m[0] for m in ms])
    lo=cloud.min(axis=0);hi=cloud.max(axis=0)
    r=(lo+hi)*.5
    cloud=cloud-r
    radius=np.hypot(cloud[:,0],cloud[:,2])
    vertical=np.abs(cloud[:,1])*.99255+radius*.122
    a=384; factor=(a-20)*.5/max(np.max(radius),np.max(vertical))
    atlas=Image.new('RGB',(a*6,a*6),'white')
    for n in range(36):
        u=rot(0,n*10,0)
        pieces=[((p-r)@u.T,f,nor@u.T,c,g,guide@u.T) for p,f,nor,c,g,guide in ms]
        frame=render2(pieces,w=a,h=a,scale=factor,center=(0,0),view=(7,0,0),ss=2)
        test(frame,(k,n))
        atlas.paste(frame,((n%6)*a,(n//6)*a),frame)
    save(atlas,folder/(k+'.webp'),81)
def living(st):
    fly=[moth(i,72) for i in range(14)]
    fly[0].save(root/'wings.webp',save_all=True,append_images=fly[1:],loop=0,duration=55,quality=88)
    for k,ns,cols in [('hold',[7],1),('tap',list(range(18)),6),('look',[i*31+j for i in [0,3,6,9,12] for j in [0,2,4,6,9,11,13,15,17,19,21,24,26,28,30]],15)]:
        w,h=272,336
        atlas=Image.new('RGBA',(w*cols,h*(len(ns)//cols)))
        for j,i in enumerate(ns):
            im=render2(evaluate(st,k,i),w=w,h=h,scale=3.73,center=(0,39),view=(7,0,0),ss=2)
            test(im,(k,i));atlas.paste(im,((j%cols)*w,(j//cols)*h))
            if k=='look' and i==201:save(im,root/'idle.webp',91)
        save(atlas,root/('pet-'+k+'.webp'),84)
def main():
    job=sys.argv[1:]
    t=time.time()
    st=gear()
    if not job or 'living' in job:living(st)
    for k in cfg['names']+['stand']:
        if not job or k in job:angles(k,st)
    print('Finished',job,round(time.time()-t,1))
if __name__=='__main__':main()

