"""Pose the same skinned model used in the desktop app for Codex's 9 state rows."""
from pathlib import Path
import sys,json
if not Path('work/plush.dll').is_file() or not Path('work/Head.npz').is_file():
    raise SystemExit('Run in the project root with the desktop model prepared. See codex-pet/BUILD.md.')
if any(k not in list('012345678') for k in sys.argv[1:]):
    raise SystemExit('Optional arguments are zero-based row numbers (0 to 8).')
sys.path.insert(0,'pet')
from actions import *
from deskposes import typing
from PIL import Image
out=Path('codex-pet/nemo')
out.mkdir(exist_ok=True,parents=True)
qa=Path('check/companion')
qa.mkdir(exist_ok=True,parents=True)
st=gear()
cnt=[6,8,8,4,5,8,6,6,6]
rows='idle running-right running-left waving jumping failed waiting running review'.split()
times=[[280,110,110,140,140,320],[120]*7+[220],[120]*7+[220],[140]*3+[280],[140]*4+[280],[140]*7+[240],[150]*5+[260],[120]*5+[220],[150]*5+[280]]
def pose(n,i):
    a=2*pi*i/cnt[n];v=sin(a);w=cos(a)
    m=basic()
    if n==0:
        m['Body']=place(rot(.65*w,1.7*v,-.9*v),C['Body'],[0,16+.49*v,3])
        m['Head']=face(1.4*w,4*v,1.7*v)
        return anglepose(m),[[0,.16,1,.12,0,0][i],.13+.16*w,.16+.16*v]
    if n in (1,2):
        t=(i*2+4)/30
        u=t*tau/(16/30);z=u/5
        yaw=-32.08+27.55*sin(z)-5.31*cos(z)
        return sway(rush(t),-yaw+48),[0,.38*(1-w),.42*(1-w)]
    if n==3:
        return motion('hello',[.54,.693,.85,1.003][i])
    if n==4:
        return motion('jump',[.145,.268,.465,.645,.832][i])
    if n==5:
        k=[.03,.3,.75,1,.93,.82,.65,.19][i]
        m['Body']=place(rot(6*k,0,1*k),C['Body'],[0,16-1.65*k,3])
        m['Head']=face(21*k,-5*k,-6*k)
        for side,sign in [('L',1),('R',-1)]:m[side]=free(side,(-10*k,0,-sign*8*k),(-20*k,0,-sign*13*k))
        return anglepose(m),[min(1,1.25*k),k*.99,k*.95]
    if n==6:
        return motion('peek',[.10,.31,.61,.98,1.49,2.18][i])
    if n==7:
        return typing([0,.094,.159,.289,.397,.454][i],True)
    if n==8:
        m['Body']=about(rot(3.1,3.5*v,-1.15*w),C['Body'])
        m['Head']=face(7+2*w,-13*w,4.8*v)
        m['L']=arm('L',[14.4,40.8+1.2*v,20.96],[1,-.68,-.15])
        m['R']=free('R',(-2,0,-14),(-7,-1,25))
        tf=anglepose(m)
        tf['Specs']=mul(tf['Head'],place(I,[0,62,14],[0,62,14]))
        return tf,[.4 if i==4 else 0,.24+.18*v,.22-.19*v]
sheet=Image.new('RGBA',(1536,1872))
for n,total in enumerate(cnt):
    ims=[]
    for i in range(total):
        name=qa/f'{n}-{i}.png'
        if n==2:
            # Match the left-running row to the right-running row pixel for pixel.
            im=Image.open(qa/f'1-{i}.png').convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        elif sys.argv[1:] and name.exists() and str(n) not in sys.argv[1:]:im=Image.open(name).convert('RGBA')
        else:
            tf,fx=pose(n,i)
            im=render2(deform(st,tf,fx),w=520,h=520,scale=4.6,center=(0,42),view=(6,0,0),ss=2)
            x0,y0,x1,y1=im.getbbox()
            assert x0>0 and y0>0 and x1<520 and y1<520,(n,i,(x0,y0,x1,y1))
        im.save(name);ims.append(im)
    boxes=np.array([im.getbbox() for im in ims])
    l,t=boxes[:,:2].min(0);r,b=boxes[:,2:].max(0)
    fac=min(2.13/4.6,172/(r-l),181/(b-t))
    print(n,rows[n],round(fac,3),(l,t,r,b),flush=True)
    frames=[]
    for i,im in enumerate(ims):
        dest=Image.new('RGBA',(192,208))
        sprite=im.crop((l,t,r,b)).resize((round((r-l)*fac),round((b-t)*fac)),Image.Resampling.LANCZOS)
        dest.alpha_composite(sprite,((192-sprite.width)//2,194-sprite.height))
        sheet.paste(dest,(192*i,208*n))
        frames.append(dest)
    frames[0].save(qa/(rows[n]+'.webp'),quality=92,save_all=True,append_images=frames[1:],loop=0,duration=times[n])
sheet.save(out/'spritesheet.webp',lossless=True,method=5)
manifest=dict(id='nemo',displayName='尼莫',description='带着传奇鱼来陪你写代码的小柯基，开工就戴上眼镜敲键盘。',spritesheetPath='spritesheet.webp')
(out/'pet.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sheet.resize((864,1053),Image.Resampling.LANCZOS).save(qa/'atlas.png')
print(sum(cnt), (out/'spritesheet.webp').stat().st_size)

# Keep the branch preview in sync with the exact pixels Codex loads.
sheet=Image.open(out/'spritesheet.webp').convert('RGBA')
preview=[]
for k in range(24):
    panel=Image.new('RGBA',(4*192,208))
    for x,row in enumerate([1,3,7,8]):
        i=k%cnt[row]
        panel.paste(sheet.crop((192*i,208*row,192*(i+1),208*(row+1))),(x*192,0))
    preview.append(panel.resize((576,156),Image.Resampling.LANCZOS))
preview[0].save(out.parent/'preview.webp',format='WEBP',save_all=True,append_images=preview[1:],duration=145,loop=0,quality=91)
