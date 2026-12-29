"""Separate the exposed shell from contacts in the print, in original mm coordinates."""
from volume import *
def simplify(v,f,n,agg=5):
    if len(f)<=n:return arr(v),np.ascontiguousarray(f,'i')
    v,f=fast.simplify(v.astype('d'),np.array(f,'i'),target_count=n,agg=agg)
    return arr(v),f.astype('i')
def save(part,v,f,it=3):
    n=normals(v,f,it)
    print(part,len(v),len(f),v.min(0).round(3),v.max(0).round(3),np.round(np.mean((n*(v-v.mean(0))).sum(1)),2),flush=True)
    np.savez('work/'+part+'.npz',v=v,f=f,n=n)
def largest(v,f):
    nc,l=connected_components(facets(f,len(v)),directed=False)
    m=l==np.argmax(np.bincount(l));i=np.cumsum(m)-1
    return v[m],i[f[m[f[:,0]]]].astype('i')
def neck(z):
    return 44.28+2.45*ramp(z,9.8,-2.0)
def head():
    # Retain the sculpt's actual polygon soup over the whole face, ears, muzzle, and cranium.
    v,f=getmesh()
    cut=v[:,1]-neck(v[:,2])
    keep=cut>-.22
    pts=v[keep]; fs=(np.cumsum(keep)-1)[f[np.all(keep[f],axis=1)]]
    pts,fs=largest(pts,fs)
    both=np.vstack((fs[:,[0,1]],fs[:,[1,2]],fs[:,[2,0]]))
    edges,ix,counts=np.unique(np.sort(both,axis=1),axis=0,return_index=True,return_counts=True)
    border=both[ix[counts==1]]
    ids,remap=np.unique(border,return_inverse=True)
    print('cut',len(ids),len(border))
    remap=remap.reshape(-1,2)
    new=[pts];fac=[fs]
    for sc,y in [(.97,43.76),(.86,42.44),(.53,41.80)]:
        w=pts[ids].copy()
        w[:,[0,2]]*=sc
        w[:,1]=y+(neck(w[:,2])-44.28)*sc**4
        b=remap+sum(map(len,new))
        fac.extend((np.c_[border[:,1],border[:,0],b[:,0]],np.c_[border[:,1],b[:,0],b[:,1]]))
        new.append(w);border=b
    fac.append(np.c_[border[:,1],border[:,0],np.full(len(border),sum(map(len,new)))])
    new.append(np.array([[0,41.66,0]]))
    v=arr(np.vstack(new));f=np.vstack(fac).astype('i')
    save('Head',v,f,2)
def mc(name,u,org,scale,target=0,sigma=.33):
    u=ndi.gaussian_filter(u,sigma*scale)
    p,f,_,_=marching_cubes(u,level=.5,allow_degenerate=False)
    v=arr(p[:,[1,0,2]]/scale+org);f=f.astype('i')
    v,f=largest(v,f)
    a,b,c=v[f.T]
    if (a*np.cross(b,c)).sum()<0:f=f[:,::-1].copy()
    E=facets(f,len(v))
    for _ in range(3):
        v=.51*v+.49*(E@v)
        v=1.36*v-.36*(E@v)
    if target:v,f=simplify(v,f,target)
    save(name,v,f)
def split():
    v,f=getmesh()
    # Boundary samples read from horizontal sections of the uploaded STL.
    arm=np.array([[5,20,5.4,.01,.01],[6.84,20.2,5,.45,.5],[7.6,20.14,4.9,3.0,4.4],
       [9,20.3,4.98,4.86,6.7],[11,20.5,4.85,5.9,7.68],[14,20.98,4.47,6.84,8.38],
       [17,21.12,3.53,7.09,8.46],[20,20.64,2.56,7.12,8.0],[23,20,1.69,6.68,7.61],
       [26,19.22,.94,6.28,7.04],[29,18.12,.26,6.13,6.67],[32,17.14,-.25,5.92,6.09],
       [35,15.78,-.78,5.79,5.91],[38,14.05,-1.1,5.60,5.86],[40,12.99,-1.05,5.64,6.04],
       [41,12.8,-1.12,5.10,5.9],[42,12.50,-1.13,4.63,5.4],[43,12.25,-1.25,3.56,4.2],
       [44,12.1,-1.3,1.67,2.2],[44.34,12.0,-1.3,.01,.01]])
    for side,key in [(1,'L'),(-1,'R')]:
        s=4.8;org=(5.021 if side==1 else -29.041,5.021,-11)
        X,Y,Z,u=volume(v,f,org,(29.08 if side==1 else -5,46,16),s)
        x,y,z=X[None,:,None]*side,Y[:,None,None],Z[None,None,:]
        cx,cz,rx,rz=np.moveaxis(curve(y,arm),-1,0)
        cz-=.33*side*ramp(y,26,13)
        # Only use the cross-section prior towards the inside of the paw.
        dx=x-cx; dz=z-cz
        rho=np.hypot((dx/rx),(dz/rz))
        lim=(1-rho)*rx+(.1+1.5*ramp(dx,-1,3))
        extra=ramp(y,8,12)*ramp(y,44.3,42)*ramp(dx,1,-2)*ramp(lim,.59,1.02)
        u=np.maximum(u*ramp(lim,-.22,.22),extra)
        mc('Arm'+key,u,org,s,33000)
        org=(2.1 if side==1 else -20.53,-.9,-4.5);s=5
        X,Y,Z,u=volume(v,f,org,(20.5 if side==1 else -2.2,14,16),s)
        x,y,z=X[None,:,None]*side,Y[:,None,None],Z[None,None,:]
        cx,cz,rx,rz=np.moveaxis(curve(y,[[0,11.9,6.41,6.15,7.19],[3,11.9,6.1,6.8,7.46],[5,11.8,5.98,7.04,7.6],[7,11.6,5.88,7.37,7.31],[8.8,11.1,5.77,7.1,6.74],[10.3,10.8,5.67,6.1,5.77],[12,10.6,5.54,3.82,3.4],[12.77,10.3,5.43,.1,.1]]),-1,0)
        lim=(1-np.hypot((x-cx)/rx,(z-cz)/rz))*rx
        u*=ramp(lim,-.23,.23)
        mc('Leg'+key,u,org,s,16400)
    org=(-21.51,.05,-17);s=4.8
    X,Y,Z,u=volume(v,f,org,(21.5,49,24),s)
    x,y,z=X[None,:,None],Y[:,None,None],Z[None,None,:]
    rx,cz,rz=np.moveaxis(curve(y,[[1.35,.07,5.1,.07],[2,4.6,4.9,5.43],[3,7.92,4.7,8.3],[5,12.72,4.65,11.72],[7,15.7,4.39,13.96],[9,17.6,4.3,15.2],[12,18.47,4.2,16.4],[16,18.76,4,17.05],[20,18.6,3.9,16.95],[24,17.84,3.57,16.34],[28,16.7,2.84,15.43],[32,15.49,2.13,14.37],[35,14.5,1.7,13.76],[38,13.54,1.15,12.81],[40,12.65,.21,12.15],[42,11.88,-.44,11.62],[43.5,11.95,-1.35,12.11],[46,12.3,-1.29,12.83],[47,10,-1,10],[48,5,-1,5],[48.5,.1,-1,.1]]),-1,0)
    # Replace only contacts. Preserve the print's front, collar hardware, abdomen and back.
    limit=(1-np.sqrt((x/rx)**2+((z-cz)/rz)**2))*rx
    w=ramp(abs(x)/rx,.62,.96)*ramp(y,45,42.4)
    w=np.maximum(w,ramp(y,13.4,4.6)*ramp(abs(x),2.1,11))
    u=ndi.gaussian_filter(u,s*.6)
    u=u*(1-w)+w*ramp(limit,-1.1,1.1)
    u*=ramp(y-neck(z),.64,.1)
    u=np.maximum(u,ramp(limit,1.25,1.85)*ramp(y,42,44))
    mc('Body',u,org,s,116000,.26)
if __name__=='__main__':head();split()

