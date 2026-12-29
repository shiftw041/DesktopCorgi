from source import *
sys.path.insert(0,'work/py')
import fast_simplification as fast
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from scipy.sparse import csr_matrix
from PIL import Image, ImageDraw
import ctypes as ct
def arr(x): return np.ascontiguousarray(x,dtype=np.float32)
def norm(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def rot(x=0,y=0,z=0):
    return Rotation.from_euler('xyz',[x,y,z],degrees=True).as_matrix().astype('f')
def getmesh():
    data=np.load('work/center.npz')
    v=data['v']@rot(0,3.18,-.20).T
    v[:,0]-=.40
    return v,data['f']
def sat(x): return np.clip(x,0,1)
def ramp(x,a,b):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def mix(a,b,w):
    return a+(b-a)*np.asarray(w)[...,None]
def curve(x,tab):
    t=np.asarray(tab)
    return PchipInterpolator(t[:,0],t[:,1:])(np.clip(x,t[0,0],t[-1,0])).astype('f')
def facets(f,n):
    e=csr_matrix((np.ones(f.size,'f'),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(n,n))
    e=e+e.T
    return e.multiply(1/np.maximum(e.sum(axis=1),.1)).tocsr()
def normals(v,f,iters=2):
    a,b,c=v[f.T]
    n=np.cross(b-a,c-a)
    N=np.array([np.bincount(f.ravel(),np.repeat(n[:,i],3),minlength=len(v)) for i in range(3)],'f').T
    N=norm(N)
    if iters>0:
        E=facets(f,len(v))
        for _ in range(iters): N=.36*N+.64*(E@N)
    return norm(N)
def render(ms,name=None,w=460,h=500,scale=5.4,center=(0,40),view=(0,0,0),ss=2,dll='paint'):
    m=[];fs=[];idx=0
    R=rot(*view)
    for v,f,n,c,g in ms:
        m.append(np.column_stack((v@R.T,n@R.T,c,g)))
        fs.append(f+idx);idx+=len(v)
    v=arr(np.vstack(m));f=np.ascontiguousarray(np.vstack(fs),dtype='i')
    rgba=np.zeros((h*ss,w*ss,4),np.uint8)
    p=ct.CDLL(str(Path('work',dll+'.dll').resolve())).paint
    p.restype=None;p.argtypes=[ct.c_int,ct.c_int,ct.c_float,ct.c_float,ct.c_float,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p]
    p(w*ss,h*ss,scale*ss,(w*.5-center[0]*scale)*ss,(h*.5+center[1]*scale)*ss,v.ctypes.data,len(v),f.ctypes.data,len(f),rgba.ctypes.data)
    im=Image.fromarray(rgba)
    if ss>1:im=im.resize((w,h),Image.Resampling.LANCZOS)
    if name:im.save(name)
    return im
def sheet(ims,cols=3,bg=None,pad=0):
    w,h=ims[0].size;im=Image.new('RGBA',((w+pad)*cols,(h+pad)*((len(ims)+cols-1)//cols)),bg or (0,0,0,0))
    for i,v in enumerate(ims):im.alpha_composite(v,(i%cols*(w+pad),i//cols*(h+pad)))
    return im
if __name__=='__main__':
    v,f=getmesh()
    n=normals(v,f,1); E=facets(f,len(v))
    a=E@n
    curv=((n* (v-E@v)).sum(1)/np.maximum((E@(v*v)-2*v*(E@v)+v*v).sum(1),1e-5))
    c=np.full_like(v,.75)
    c[:,1:]-=sat((curv-.13)*1.7)[:,None]*.5
    c[:,:2]-=sat((-curv-.065)*2.6)[:,None]*.6
    g=np.full(len(v),.05)
    def see(r,off,H,name,scale):
        im=render([(v,f,n,c,g)],w=860,h=H,scale=scale,center=off,view=r,ss=2,dll='clay')
        dr=ImageDraw.Draw(im,'RGBA')
        for t in range(-40,90,2):
            x=430+(t-off[0])*scale
            y=H//2-(t-off[1])*scale
            dr.line((x,0,x,H),fill=(0,0,0,46))
            dr.text((x,2),str(t),'#3ac5af')
            dr.line((0,y,860,y),fill=(0,0,0,46))
            dr.text((1,y),str(t),'#3ac5af')
        sheet([im],1,'#ede9e5').save('check/'+name+'.png')
    see((0,0,0),(0,57),940,'face',21)
    see((0,90,0),(4,57),940,'side',19)
    see((0,0,0),(0,24),693,'body',14)

