"""The portable GLB has real tapered fibres weighted to the same animated skin."""
from actions import *
from glb import GLB,M
def wedge(st,k,rng):
    d,guides,blend=st
    (v,f,n,c,g),w=d[k]
    tri=v[f]
    area=.5*np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    area*=np.max(np.abs(g[f]),axis=1)<1e-6
    cnt=int(area.sum()*5.65)
    ids=f[rng.choice(len(f),size=cnt,p=area/area.sum())]
    uw=rng.random((cnt,2)).astype('f');sel=uw.sum(1)>1;uw[sel]=1-uw[sel]
    bary=np.c_[uw,1.-uw.sum(1)]
    def sample(attr):return (attr[ids]*bary[:,:,None]).sum(1)
    point=sample(v);normal=norm(sample(n))
    flow=sample(guides[k]);span=np.linalg.norm(flow,axis=1,keepdims=True)
    flow=norm(flow)+arr(rng.normal(0,.16,point.shape))
    tilt=norm(.63*normal+flow-normal*(flow*normal).sum(1,keepdims=True))
    width=norm(np.cross(normal,tilt))*arr(rng.uniform(.04,.099,(cnt,1)))
    root=point-.052*normal
    top=point+tilt*span*arr(rng.uniform(.54,1.4,(cnt,1)))
    positions=np.stack((root+width,root-width,top),1).reshape(-1,3)
    faces=len(v)+np.arange(cnt*3,dtype='i').reshape(-1,3)
    haircolor=sample(c)*arr(rng.normal(.992,.035,(cnt,1)))
    haircolor=(haircolor[:,None,:]*arr([.95,.95,1.086])[None,:,None]).reshape(-1,3)
    mesh=(arr(np.vstack([v,positions])),np.vstack([f,faces]),arr(np.vstack([n,np.repeat(normal,3,axis=0)])),
          arr(sat(np.vstack([c,haircolor]))),np.r_[g,np.zeros(cnt*3,'f')])
    if w is not None:w=np.vstack((w,np.repeat(sample(w),3,axis=0)))
    delta=[arr(np.vstack([q,np.repeat(sample(q),3,axis=0)])) for q in blend] if k=='Head' else None
    print(k,cnt,flush=True)
    return (mesh,w),delta
def fish_targets(st):
    src=st[0]['Bass'][0][0];changes={}
    for i in range(59,79):
        R,p=motion('front',i/30)[0]['Bass']
        ref=evaluate(st,'front',i)[6][0]
        dp=(ref-p)@R-src
        if np.max(abs(dp))>.001:changes[i]=dp
    return changes
def addTargets(out,key,delta,names):
    mesh=out.g['meshes'][out.g['nodes'][out.names[key]]['mesh']]
    mesh['primitives'][0]['targets']=[dict(POSITION=out.push(arr(target*M),'VEC3',34962,extent=True)) for target in delta]
    mesh['weights']=[0.]*len(delta);mesh['extras']={'targetNames':names}
EXPORT=[k for k in FRAMES if k not in ('look','hold','sit','tap')]
def sculpt():
    st=gear()
    rng=np.random.default_rng(566)
    deltas=fish_targets(st)
    d=st[0].copy()
    for k in KEYS:
        d[k],b=wedge(st,k,rng)
        if k=='Head':expr=b
    articulated(d,expr,deltas)
def articulated(d,expr,deltas):
    out=GLB()
    keys=list(C);parent={'ForeL':'ArmL','ForeR':'ArmR'}
    bind=[]
    for k in keys:
        p=parent.get(k,'Body') if k!='Body' else None
        out.node(k,p,translation=(M*(C[k]-(C[p] if p else ZERO))).tolist())
        mat=np.eye(4,dtype='f');mat[:3,3]=-M*C[k]
        bind.append(mat.T)
    out.g['skins']=[{'name':'Nemo • 8 joints','joints':[out.names[k] for k in keys],'skeleton':out.names['Body'],
                     'inverseBindMatrices':out.push(arr(bind),'MAT4')}]
    for k in KEYS:
        m,w=d[k];r=len(m[0])
        J=np.zeros((r,4),np.uint8);W=np.zeros((r,4),'f')
        J[:,0]=keys.index(k);W[:,0]=1
        if w is not None:
            other='Head' if k=='Body' else 'Fore'+k[-1]
            W[:,1]=w[:,0];W[:,0]=1-w[:,0]
            J[W[:,1]>0,1]=keys.index(other)
            idx=W[:,0]==0;J[idx,0]=keys.index(other);J[idx,1]=0;W[idx,0]=1;W[idx,1]=0
        name='Mesh_'+k
        out.node(name,mesh=out.mesh(name,m,J,W),skin=0)
    props=[k for k in d if k not in KEYS]
    for k in props:
        out.node(k,mesh=out.mesh(k,d[k][0],mat='Bass' if k=='Bass' else 'Pole'),scale=[0,0,0])
    out.g['materials'][0]['doubleSided']=False
    addTargets(out,'Mesh_Head',expr,['Blink','Tip_L','Tip_R'])
    addTargets(out,'Bass',deltas.values(),['Break_'+str(i) for i in deltas])
    out.g['animations']=[]
    for key in EXPORT:
        N=FRAMES[key]-1;pitch=7
        action={'name':key,'samplers':[],'channels':[],'extras':{'sourceFrames':N,'fps':30,'previewPitch':pitch}}
        out.g['animations'].append(action)
        ticks=out.push(np.arange(N+1,dtype='f')/30.,'SCALAR',extent=True)
        def track(k,prop,a,interp='LINEAR'):
            index=len(action['samplers'])
            ac=out.push(arr(a),'SCALAR' if prop=='weights' else ('VEC4' if prop=='rotation' else 'VEC3'))
            action['samplers'].append(dict(input=ticks,output=ac,interpolation=interp))
            action['channels'].append(dict(sampler=index,target={'node':out.names[k],'path':prop}))
        acts,expressions=zip(*(motion(key,i/30) for i in range(N+1)))
        track('Mesh_Head','weights',expressions)
        if key in ('front','rear'):
            track('Bass','weights',[[1. if i==j else 0. for j in deltas] for i in range(N+1)])
        for k in keys+props:
            prev=None;visible=[i for i,h in enumerate(acts) if k in h]
            if not visible:continue
            positions=[];quats=[];scales=[];switched=False
            for i,h in enumerate(acts):
                if k in keys:
                    R,t=h[k];p=parent.get(k,'Body') if k!='Body' else None
                    new=move(h[k],C[k])
                    if p is not None:
                        new=h[p][0].T@(new-move(h[p],C[p]))
                        R=h[p][0].T@R
                else:
                    q=h[k] if k in h else acts[min(visible,key=lambda j:abs(i-j))][k]
                    R,new=q
                    sc=np.linalg.norm(R,axis=0);R=R/np.maximum(sc,1e-9)
                    if k not in h:sc=ZERO;switched=True
                    scales.append(sc)
                quat=Rotation.from_matrix(R).as_quat()
                if prev is not None and np.dot(prev,quat)<0:quat=-quat
                positions.append(new*M);quats.append(quat);prev=quat
            track(k,'translation',positions)
            track(k,'rotation',quats)
            if scales:track(k,'scale',scales,'STEP' if switched else 'LINEAR')
    out.write('desktop/Nemo-Plush.glb')

if __name__=='__main__':sculpt()

