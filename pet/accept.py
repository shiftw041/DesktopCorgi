"""Check the exported clip data and the continuous handoff against the live rig."""
from actions import *
from pathlib import Path
from scipy.spatial.transform import Rotation
import struct,zipfile,hashlib
f=Path('desktop/Nemo-Plush.glb').read_bytes()
length=struct.unpack_from('<I',f,12)[0];d=json.loads(f[20:20+length])
def ac(index):
    a=d['accessors'][index];view=d['bufferViews'][a['bufferView']]
    return np.frombuffer(f,offset=28+length+view['byteOffset'],dtype={5126:'<f',5125:'<I',5123:'<H',5121:'B'}[a['componentType']],count=view['byteLength']//{5126:4,5125:4,5123:2,5121:1}[a['componentType']]).reshape(a['count'],-1)
names={n['name']:i for i,n in enumerate(d['nodes'])};parents={child:i for i,n in enumerate(d['nodes']) for child in n.get('children',[])}
def mdata(k):return d['meshes'][d['nodes'][names[k]]['mesh']]['primitives'][0]
st=gear();bass=mdata('Bass');He=mdata('Mesh_Head')
v=ac(bass['attributes']['POSITION'])
deltas=np.array([ac(a['POSITION']) for a in bass['targets']])
assert len(d['animations'])==17 and len(He['targets'])==3
report={}
for clip in d['animations']:
    name=clip['name'];N=FRAMES[name];chan={}
    for target in clip['channels']:
        i=target['target']['node'];k=target['target']['path'];s=clip['samplers'][target['sampler']]
        times=ac(s['input']).ravel();assert np.allclose(times,np.arange(N)/30)
        chan[i,k]=ac(s['output']).reshape(N,-1)
    err=[];hook=[];paw=[];centers=[]
    for t in range(N):
        pose,fx=motion(name,t/30)
        world={}
        assert np.allclose(chan[names['Mesh_Head'],'weights'][t],fx)
        for j,n in enumerate(d['nodes']):
            k=n['name']
            if k.startswith('Mesh_'):continue
            def a(key,default):return chan[j,key][t] if (j,key) in chan else n.get(key,default)
            T=np.eye(4,dtype='f');T[:3,:3]=Rotation.from_quat(a('rotation',[0,0,0,1])).as_matrix()*a('scale',[1]*3)
            T[:3,3]=a('translation',[0]*3)
            if j in parents:T=world[parents[j]]@T
            world[j]=T
            if k not in pose:
                assert np.max(np.abs(T[:3,:3]))<1e-6;continue
            R,b=pose[k]
            assert np.max(abs(T[:3,:3]-R))<.0001
            err.append(np.max(abs(T[:3,3]*1000-(R@C[k]+b if k in C else b))))
        if name in ('front','rear') and 'Bass' in pose:
            T=world[names['Bass']]
            w=chan[names['Bass'],'weights'][t]
            if w.any():vx=v+(deltas*w[:,None,None]).sum(0)
            else:vx=v
            computed=(vx@T[:3,:3].T+T[:3,3])*1000
            ref=evaluate(st,name,t)[6][0] if t<79 else st[0]['Bass'][0][0]@pose['Bass'][0].T+pose['Bass'][1]
            err.append(np.max(abs(computed-ref)))
            if t<=90:
                hook.append(float(np.linalg.norm(move(pose['Bass'],[-2.35,20.35,0])-move(pose['Line07'],[0,1,0]))))
            if t>=86:paw.append(float(np.linalg.norm(pose['Bass'][1]-move(pose['ForeL'],W['L']))))
            centers.append(pose['Bass'][1])
    assert max(err)<.001
    r={'frames':N,'max_transform_and_position_error_mm':float(max(err))}
    if hook:
        assert max(hook)<.001 and max(paw)<10.
        r.update({'line_to_mouth_frames':len(hook),'max_line_error_mm':max(hook),'paw_hold_mm':[min(paw),max(paw)],'largest_fish_step_mm':np.linalg.norm(np.diff(centers,axis=0),axis=1).max().item()})
    report[name]=r
    print(name,N,'%.7f'%max(err),flush=True)
Path('check/pet/motion.json').write_text(json.dumps(report,indent=2))

