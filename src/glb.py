"""GLB 2.0 writer: centimetre-independent units, explicit inverse bind matrices and testable tracks."""
from acts import *
from scipy.spatial import cKDTree
import json,struct
M=.001
class GLB:
    def __init__(self,original=False):
        self.b=bytearray()
        self.g={'asset':{'version':'2.0','generator':'NemoMotion',
           'extras':{'sourceSTL':'obj_1_尼莫原版0-1无刻线-粗.stl','stlCRC32':'45901b38','originalFaces':637626,
                     'variant':'Original connectivity, aligned and vertex-painted' if original else 'Articulated print study, 30 fps',
                     'units':'metres'}},'scene':0,'scenes':[{'name':'Nemo','nodes':[]}],'nodes':[],'meshes':[],
                     'materials':[],'buffers':[{}],'bufferViews':[],'accessors':[]}
        self.names={};self.mats={}
    def push(self,a,view,target=None,normalize=False,extent=False):
        a=np.ascontiguousarray(a)
        assert np.isfinite(a).all()
        size={'MAT4':16,'VEC4':4,'VEC3':3,'SCALAR':1}[view]
        while len(self.b)%4:self.b.append(0)
        n=len(self.g['bufferViews']);j=len(self.g['accessors'])
        section={'buffer':0,'byteOffset':len(self.b),'byteLength':a.nbytes}
        if target:section['target']=target
        self.b.extend(a.tobytes());self.g['bufferViews'].append(section)
        a=a.reshape(-1,size)
        ac={'bufferView':n,'type':view,'componentType':{'f':5126,'B':5121,'H':5123,'I':5125,'L':5125}[a.dtype.char],'count':len(a)}
        if normalize:ac['normalized']=True
        if extent:ac.update({'min':a.min(0).tolist(),'max':a.max(0).tolist()})
        self.g['accessors'].append(ac)
        return j
    def mesh(self,k,m,j=None,w=None,mat='Coat'):
        v,f,n,c,g=m
        if mat not in self.mats:
            self.mats[mat]=len(self.g['materials'])
            self.g['materials'].append(dict(name=mat,pbrMetallicRoughness={'roughnessFactor':{'Coat':.84,'Bass':.52,'Pole':.6}[mat],'metallicFactor':0},doubleSided=mat!='Coat'))
        ns=norm(n);ns[np.linalg.norm(ns,axis=1)<.5]=[0,1,0]
        col=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
        attrs={'POSITION':self.push(arr(v*M),'VEC3',34962,extent=True),'NORMAL':self.push(arr(ns),'VEC3',34962),
               'COLOR_0':self.push(np.rint(65535*sat(np.c_[col,np.ones(len(col))])).astype('uint16'),'VEC4',34962,normalize=True)}
        if j is not None:
            attrs['JOINTS_0']=self.push(j,'VEC4',34962)
            attrs['WEIGHTS_0']=self.push(w,'VEC4',34962)
        indices=self.push(f.ravel().astype('uint32' if len(v)>=65535 else 'uint16'),'SCALAR',34963)
        mesh=len(self.g['meshes'])
        self.g['meshes'].append({'name':k,'primitives':[dict(attributes=attrs,indices=indices,material=self.mats[mat])]})
        return mesh
    def node(self,name,parent=None,**opts):
        i=len(self.g['nodes']);self.names[name]=i
        self.g['nodes'].append(dict(name=name,**opts))
        if parent is None:self.g['scenes'][0]['nodes'].append(i)
        else:self.g['nodes'][self.names[parent]].setdefault('children',[]).append(i)
        return i
    def write(self,file):
        while len(self.b)%4:self.b.append(0)
        self.g['buffers'][0]['byteLength']=len(self.b)
        j=json.dumps(self.g,ensure_ascii=False,separators=(',',':')).encode('utf8')
        j+=b' '*(-len(j)%4)
        with open(file,'wb') as f:
            f.write(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(self.b)+28,len(j),b'JSON'))
            f.write(j);f.write(struct.pack('<I4s',len(self.b),b'BIN\0'));f.write(self.b)
        print(file,Path(file).stat().st_size,flush=True)
def static(d):
    v,f=getmesh();n=normals(v,f,2)
    # Label the aligned, original vertices by membership in the closest animated part.
    dist=np.zeros((len(v),len(KEYS)),'f')
    for i,k in enumerate(KEYS):
        a=d[k][0][0]
        dist[:,i]=cKDTree(a).query(v)[0]
    dist[:,0]=np.where(v[:,1]>47,-1,dist[:,0])
    labels=np.argmin(dist,axis=1)
    c=np.empty_like(v);g=np.zeros(len(v),'f')
    for i,k in enumerate(KEYS):
        b=labels==i;c[b],g[b]=paint(k,v[b],n[b])
    out=GLB(True)
    out.node('Nemo · STL',mesh=out.mesh('Original print',(v,f,n,c,g)))
    out.write('out/Nemo-Print.glb')
    sheet([render([(v,f,n,c,g)],w=345,h=468,view=(3,az,0),scale=5.37) for az in (0,-40,155)]).save('check/print.png')
def articulated(d):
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
    out.g['animations']=[]
    for key,(func,N,pitch) in CLIPS.items():
        action={'name':key,'samplers':[],'channels':[],'extras':{'sourceFrames':N,'fps':30,'previewPitch':pitch}}
        out.g['animations'].append(action)
        ticks=out.push(np.arange(N+1,dtype='f')/30.,'SCALAR',extent=True)
        def track(k,prop,a,interp='LINEAR'):
            index=len(action['samplers'])
            ac=out.push(arr(a),'VEC4' if prop=='rotation' else 'VEC3')
            action['samplers'].append(dict(input=ticks,output=ac,interpolation=interp))
            action['channels'].append(dict(sampler=index,target={'node':out.names[k],'path':prop}))
        acts=[func(i/30) for i in range(N+1)]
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
                    q=acts[min(max(i,visible[0]),visible[-1])][k]
                    R,new=q
                    sc=np.linalg.norm(R,axis=0);R=R/sc
                    if k not in h:sc=ZERO;switched=True
                    scales.append(sc)
                quat=Rotation.from_matrix(R).as_quat()
                if prev is not None and np.dot(prev,quat)<0:quat=-quat
                positions.append(new*M);quats.append(quat);prev=quat
            track(k,'translation',positions)
            track(k,'rotation',quats)
            if scales:track(k,'scale',scales,'STEP' if switched else 'LINEAR')
    out.write('out/Nemo-Motion.glb')
if __name__=='__main__':
    d=kit()
    articulated(d);static(d)

