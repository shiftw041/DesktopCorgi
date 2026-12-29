from geom import *
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
def volume(v,f,lo,hi,s=5):
    x,y,z=[np.arange(int(np.ceil((b-a)*s))+1,dtype='f')/s+a for a,b in zip(lo,hi)]
    u=np.zeros((len(y),len(x),len(z)),dtype='f')
    p=ct.CDLL(str(Path('work/split.dll').resolve())).scan
    v=arr(v);f=np.ascontiguousarray(f,'i')
    p.restype=None;p.argtypes=[ct.c_int]*3+[ct.c_float]*4+[ct.c_void_p,ct.c_int]*2+[ct.c_void_p]
    p(len(x),len(y),len(z),s,*lo,v.ctypes.data,len(v),f.ctypes.data,len(f),u.ctypes.data)
    return x,y,z,u
if __name__=='__main__':
    v,f=getmesh()
    x,y,z,d=volume(v,f,(-29.031,-1.011,-18),(29,81,28),4)
    np.savez('work/scan.npz',x=x,y=y,z=z,d=d)
    for h in [7,8,10,12,14,16,20,23,26,29,32,35,38,40,42,43,44]:
        j=np.argmin(abs(y-h))
        P=d[j]>0.5
        xz=np.stack((x[np.where(P)[0]],z[np.where(P)[1]]),axis=1)
        print(h,end=' ')
        for side in [1,-1]:
            l=side*xz[:,0]
            a=xz[l>l.max()-6]
            print(l.max().round(2),a[:,1].min(),a[:,1].max(),end=' / ')
        print()
    k=np.argmin(abs(y-63))
    for i in [0,1,2,3,4,5,6,7,8,9]:
        print(i,[z[np.where(d[k,np.argmin(abs(x-t))]>.5)[0][-1]] for t in [i,-i]])
    print('volume',d.sum()/64)

