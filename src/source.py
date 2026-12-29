"""Read the user-supplied STL in place and inspect its topology."""
import os,sys,zipfile,struct,zlib
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P=Path('nemo.zip')
if __name__=='__main__':
 with zipfile.ZipFile(Path(sys.argv[1]) if len(sys.argv)>1 else P) as z:
    info,=[i for i in z.infolist() if i.filename.lower().endswith('.stl')]
    raw=z.read(info)
    cnt=struct.unpack_from('<I',raw,80)[0]
    assert 84+50*cnt==len(raw) and (zlib.crc32(raw)&0xffffffff)==info.CRC
    tr=np.frombuffer(raw,offset=84,count=cnt,dtype=[('n','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')])
    print('triangles',cnt,'attr',len(np.unique(tr['attr'])),tr['attr'][:12], 'crc32',hex(info.CRC))
    pts=tr['v'].reshape(-1,3)
    print('box',pts.min(0),pts.max(0),np.ptp(pts,axis=0))
    v,inv=np.unique(pts,axis=0,return_inverse=True)
    f=inv.reshape(-1,3).astype('i')
    print('unique',len(v),'valid',np.isfinite(v).all())
    graph=coo_matrix((np.ones(f.size,dtype='b'),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(len(v),len(v))).tocsr()
    nc,labels=connected_components(graph,directed=False)
    print('mesh components',nc)
    for i in np.argsort(-np.bincount(labels))[:40]:
        p=v[labels==i];print(i,len(p),p.min(0).round(3),p.max(0).round(3))
    print('bounds by axis')
    for j in range(3):
        print('axis',j)
        for val in np.linspace(v[:,j].min(),v[:,j].max(),11):
            pick=v[abs(v[:,j]-val)<np.ptp(v[:,j])*.01]
            if len(pick):print(round(val,2),len(pick),pick.min(0).round(2),pick.max(0).round(2))
    np.savez('work/source.npz',v=v,f=f,labels=labels)

