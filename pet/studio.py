"""Surface-attached grooming and expression targets for the user-supplied print."""
import sys
sys.path.append('src')
from acts import *
import json,math
from pathlib import Path
def groom(k,v,n,g):
    x,y,z=v.T
    a=abs(x)
    # Combed in bind space, including the slight flare on the outer cheeks.
    if k=='Head':
        ear=ramp(y,63,71)*ramp(a,5,10)
        whisker=ramp(z,1,12)*ramp(y,63,54)
        fall=np.stack([.8*np.tanh(x/7)*(.32+whisker*1.45),-.94+.68*whisker+1.79*ear,-.54*whisker-.63*ramp(y,63,72)],1)
        L=.67+.26*ramp(a,10,16)+.13*ramp(y,62,54)
        L*=1-.53*ramp(z,13,22)
        L*=1-.41*ear
        eye=np.hypot((abs(x+.24)-6.5)/2.1,(y-62.25)/2.8)
        L*=1-.65*ramp(eye,1.7,.9)*ramp(z,8,11)
    else:
        fall=np.stack([.11*np.sin(1.1*x+z*.36),-1+0*x,.14*np.sin(z*.8+y*.25)],axis=1)
        L=.79+(.24 if k=='Body' else .05)*ramp(z,-2,12)
        if k=='Body':L=L*(1-.53*ramp(y,31,43))
        if k.startswith('Leg'):L=L*.69*ramp(y,0,2.3)
    tuft=.085*np.sin(2.91*x+1.37*z+.44*y)+.075*np.sin(x*4.23+z*2.19-1.62*y)
    fall[:,0]+=tuft
    return arr(norm(fall)*(L*(1+tuft*.38)*(g==0))[:,None])
def targets(v):
    x,y,z=v.T
    b=abs(x+.21)
    e=np.hypot((b-6.57+.17*(y-62.21))/2.10,(y-62.23)/2.78)
    mask=ramp(e,2.22,.91)*ramp(z,8.2,10.4)
    bend=.31-.192*(b-6.57)**2
    close=np.c_[0*x,(bend+62.20-y)*.887*mask,(-.74-.288*(bend+62.2-y))*mask]
    o=[arr(close)]
    for s in (1,-1):
        selection=ramp(x*s,4,10)*ramp(y,61,75)*ramp(z,7,4)
        p=v-arr([11*s,63,0])
        o.append(arr((p@rot(13,0,-19*s).T-p)*selection[:,None]))
    return o
def model():
    d=kit();guides={}
    for k in KEYS:
        (v,f,n,c,g),w=d[k]
        guides[k]=groom(k,v,n,g)
    return d,guides,targets(d['Head'][0][0])
def deform(studio,tfs,expr):
    d,guides,morph=studio
    out=[]
    for k,(mesh,w) in d.items():
        if k not in tfs:continue
        v,f,n,c,g=mesh
        if k=='Head':
            for j,value in enumerate(expr):
                if abs(value)>1e-5:v=v+morph[j]*value
        R,t=tfs[k]
        p=v@R.T+t;nn=n@R.T
        comb=guides[k]@R.T if k in guides else np.zeros_like(v)
        if w is not None:
            R,t=tfs['Head' if k=='Body' else 'Fore'+k[-1]]
            p+=(v@R.T+t-p)*w
            nn=norm(nn+(n@R.T-nn)*w)
            comb+=(guides[k]@R.T-comb)*w
        out.append((p,f,nn,c,g,comb))
    return out
def render2(ms,w,h,scale,center,view=(0,0,0),ss=2):
    m=[];fs=[];idx=0
    R=rot(*view)
    for v,f,n,c,g,guide in ms:
        m.append(np.column_stack((v@R.T,n@R.T,c,g,guide@R.T)))
        fs.append(f+idx);idx+=len(v)
    v=arr(np.vstack(m));f=np.ascontiguousarray(np.vstack(fs),dtype='i')
    rgba=np.zeros((h*ss,w*ss,4),np.uint8)
    p=ct.CDLL(str(Path('work/plush.dll').resolve())).paint
    p.restype=None;p.argtypes=[ct.c_int,ct.c_int,ct.c_float,ct.c_float,ct.c_float,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p]
    p(w*ss,h*ss,scale*ss,(w*.5-center[0]*scale)*ss,(h*.5+center[1]*scale)*ss,v.ctypes.data,len(v),f.ctypes.data,len(f),rgba.ctypes.data)
    im=Image.fromarray(rgba)
    return im.resize((w,h),Image.Resampling.LANCZOS) if ss>1 else im
def draw(st,tf,expression=(0,0,0),w=420,h=500,scale=5.7,center=(0,40),view=(2,0,0),ss=2):
    return render2(deform(st,tf,expression),w,h,scale,center,view,ss)
if __name__=='__main__':
    st=model()
    pose=anglepose(signature());regular=anglepose(basic())
    sheet([draw(st,t,x) for t,x in [(pose,[0,0,0]),(regular,[0,0,0]),(regular,[1,.6,.3])]],3,'#f7f7f6').save('check/pet/faces.png')
    draw(st,pose,w=820,h=952,scale=10.5,ss=3).save('desktop/Nemo.png')


