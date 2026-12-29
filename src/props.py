"""Prop meshes. All dimensions are millimetres in the print's coordinate system."""
from color import *
pi=np.pi
def join(parts):
    p,n,c,g=[],[],[],[];t=0;fs=[]
    for P,F,N,C,G in parts:
        fs.append(F+t);t+=len(P);p.append(P);n.append(N);c.append(C);g.append(G)
    return arr(np.vstack(p)),np.asarray(np.vstack(fs),'i'),arr(np.vstack(n)),arr(np.vstack(c)),arr(np.concatenate(g))
def item(v,f,col,g=.28,n=None):
    v=arr(v);f=np.asarray(f,'i')
    if n is None:n=normals(v,f,1)
    if type(col)==str:col=rgb(col)
    return v,f,arr(n),arr(np.broadcast_to(col,v.shape)),arr(np.broadcast_to(g,len(v)))
def grid(m,k,rev=False):
    i=np.arange(k*m,dtype='i').reshape(m,k)[:-1];j=np.roll(i,-1,axis=1)
    f=np.vstack([np.c_[i.ravel(),(i+k).ravel(),j.ravel()],np.c_[j.ravel(),(i+k).ravel(),(j+k).ravel()]])
    return f[:,::-1] if rev else f
def oval(p,r,col,g=.26,R=None,k=24):
    a,t=np.meshgrid(np.arange(k)*2*pi/k,np.linspace(-pi/2+.001,pi/2-.001,int(k*.58)))
    xyz=np.stack([np.cos(a)*np.cos(t),np.sin(t),np.sin(a)*np.cos(t)],axis=2).reshape(-1,3)
    u=xyz*r;n=norm(xyz/r)
    if R is not None:u=u@R.T;n=n@R.T
    return item(u+p,grid(len(t),k),col,g,n)
def tube(pts,r,col,g=.28,k=12,caps=True):
    p=arr(pts);L=len(p)
    z=norm(np.gradient(p,axis=0));b=np.eye(3)[np.argmin(abs(z).sum(0))]
    x=norm(np.cross(z,b));y=norm(np.cross(x,z))
    a=(np.arange(k)*2*pi/k)[None,:,None]
    n=(x[:,None,:]*np.cos(a)+y[:,None,:]*np.sin(a))
    rs=np.broadcast_to(r,L)
    v=p[:,None,:]+n*rs[:,None,None]
    f=grid(L,k)
    if caps:
        cc=np.array([[0,i,i+1] for i in range(1,k-1)])
        f=np.vstack([f,cc,cc[:,::-1]+k*(L-1)])
    return item(v.reshape(-1,3),f,col,g,n.reshape(-1,3))
def fin(poly,base,edge,blush=None):
    # A thin, rounded two-sided membrane with a raised rib at each ray.
    p=arr(poly)
    o=p.mean(0) if blush is None else arr(blush)
    d=norm(np.cross(p[1]-p[0],o-p[0]))
    v=np.vstack((p,o+d*.46,o-d*.46));l=len(p)
    f=np.array([[i,(i+1)%l,l] for i in range(l)]+[[(i+1)%l,i,l+1] for i in range(l)])
    c=np.vstack((np.tile(rgb(edge),(l,1)),rgb(base),rgb(base)))
    return item(v,f,c,.19)
def fish():
    b=[]
    sec=[[-19.54,.02,.04,.74],[-18.96,1.95,1.07,.8],[-16.5,2.7,1.65,.72],[-13.0,4.2,2.75,.55],[-9,6.1,4.29,.25],[-5,8.07,5.2,.05],[-.25,9.35,5.92,-.39],[3.75,9.45,6,-.32],[9.05,8.18,5.25,-.63],[13.82,5.81,3.86,-1.24],[17.9,3.53,2.27,-1.75],[19.7,1.9,1.32,-2.3],[20.35,.02,.06,-2.35]]
    K=68;M=85
    y=np.linspace(-19.54,20.35,M)
    rx,rz,cx=curve(y,sec).T
    a,y=np.meshgrid(np.arange(K)*2*pi/K,y)
    xx=np.cos(a); zz=np.sin(a)
    p=np.stack([xx*rx[:,None]+cx[:,None],y,zz*rz[:,None]],axis=2).reshape(-1,3)
    v=y;w=xx
    c=mix(rgb('a5ed4f'),rgb('27733f'),ramp(w,-.5,.97))
    c=mix(c,rgb('ffe685'),ramp(w,-.63,-.99)*.7)
    c=mix(c,rgb('30924e'),ramp(-v,7,17)*.72)
    stripe=np.zeros_like(y)
    for j,h in enumerate([7.3,1.2,-4.16,-9.49,-14.35]):
        stripe+=ramp(abs(v-h+.86*np.sin(w*4+j)-.35*w),1.87-.13*j,.85-.1*j)*ramp(w,-.15+.30*(j%2),.57)
    c=mix(c,rgb('216645'),.76*sat(stripe))
    c=mix(c,rgb('a6ed5a'),ramp(v,5,17)*.25)
    scale=np.sin(5*v+np.sin(17*a)*.98)*np.cos(17*a)
    c+=scale[:,:,None]*.027
    b.append(item(p,grid(M,K),c.reshape(-1,3),.27))
    b.append(fin([(-2.35,-15.8,0),(-7.05,-24.7,.16),(-6.84,-25.2,.16),(-.1,-23.12,0),(6.5,-25.45,-.2),(6.94,-24.54,-.14),(3.16,-15.6,0)],'66c357','185d47',(0,-19.9,.05)))
    for side in [1,-1]:
        def S(a):return np.array(a)*[1,1,side]
        for i in [-5,-2,2,5]:
            b.append(tube(S([(.1,-17,.63),(i*.62,-21,.45),(i,-23.51-.19*abs(i),.15)]),[.13,.116,.02],'3b9144',.23,6))
        b.append(fin(S([(-3.56,3.82,5.24),(-4.51,-2.49,7.85),(-2.7,-5.31,8.4),(.6,-3.21,7.62),(-.1,4,5.74)]),'9fe353','368846'))
        b.append(tube(S([(-7.69,7.53,2.22),(-6.51,6.38,4.31),(-4.55,5.65,5.24),(-2.18,5.48,5.96),(.44,6.22,5.94),(1.79,7.86,5.31)]),[.02,.134,.182,.21,.154,.02],'367e37',.16,8))
        b.append(tube(S([(-7.5,7.25,2.44),(-6.41,6.04,4.36),(-4.51,5.28,5.39),(-2.18,5.09,6.02),(.42,5.96,5.99)]),[.012,.134,.20,.18,.01],'d1f373',.31,7))
        cen=S([-.06,13.74,3.81])
        b.append(oval(cen,(1.66,1.96,.67),'435a23',.25))
        b.append(oval(cen+S([0,.08,.24]),(1.44,1.65,.62),'e4dc4c',.35))
        b.append(oval(cen+S([-.12,.21,.46]),(1.01,1.31,.67),'182221',1.))
        b.append(oval(cen+S([-.44,.74,1.125]),(.20,.24,.1),'fbffd7',-.3,k=10))
        b.append(tube(S([(-4.51,18.75,1.16),(-3.32,18.28,2.09),(-1.88,17.74,2.39),(-.84,17.24,2.5)]),[.07,.19,.15,.04],'4a8137',.18,7))
    b.append(fin([(5.62,11,0),(11.52,7,.12),(11.42,5.32,.05),(13.07,3.43,0),(12.43,.93,0),(13.39,-1.25,0),(11.93,-3.46,0),(11.89,-5.31,0),(6.52,-8.96,0)],'569f46','1e623d',(9,1.2,0)))
    b.append(fin([(6,-7,0),(9.19,-10.09,0),(7.68,-13.96,0),(3.36,-13.3,0)],'499851','155a3b'))
    b.append(fin([(-7,-6,0),(-9.11,-10,0),(-6.35,-12,0),(-4.12,-11,0)],'69ac3a','377747'))
    return join(b)
if __name__=='__main__':
    m=fish()
    sheet([render([m],w=270,h=430,scale=8.61,center=(0,-2),view=(0,t,8)) for t in (0,50,145)],3,'#f6f3ec').save('check/fish.png')

