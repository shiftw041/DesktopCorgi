from source import *
from scipy.spatial.transform import Rotation
from scipy import ndimage as ndi
from PIL import Image,ImageDraw
def rot(a):
    return Rotation.from_euler('xyz',a,degrees=True).as_matrix().astype('f')
def framed(v,a=(0,0,0)):
    return v@rot(a).T
def frame(a=0,b=0,c=0):
    d=np.load('work/source.npz');v=d['v'];f=d['f']
    v=np.array((v[:,0]-128,v[:,2],130-v[:,1])).T
    v=framed(v,(a,b,c))
    v[:,1]-=v[:,1].min()
    return v,f
def look(v,scale=5,origin=(0,36,0),angles=(0,0,0),side=460,grid=None,dot=2):
    x,y,z=(framed(v-origin,angles)).T
    x=(side*.5+x*scale).round().astype('i')
    y=(side*.5-y*scale).round().astype('i')
    D=np.full((side,side),-120.,'f')
    i=(x>=0)&(x<side)&(y>=0)&(y<side);np.maximum.at(D,(y[i],x[i]),z[i])
    out=ndi.maximum_filter(D,dot);out=ndi.gaussian_filter(out,1)
    raw=ndi.minimum_filter(out,3);a,b=np.gradient(out)
    fig=185+(out*.75)+72*(-.6*a+.48*b)/np.maximum(1,np.sqrt(a*a+b*b+.8))
    fig[out<-66]=249
    im=Image.fromarray(np.clip(fig,0,255).astype('uint8')).convert('RGB');dr=ImageDraw.Draw(im,'RGBA')
    if grid:
        for k in range(-120,121,grid):
            r=round(side*.5+(k-origin[0])*scale)
            dr.line((r,0,r,side),fill=(0,60,190,62))
            dr.text((r+1,side-18),str(k),fill=(20,60,180))
            t=round(side*.5-(k-origin[1])*scale)
            dr.line((0,t,side,t),fill=(0,60,190,62))
            dr.text((1,t-12),str(k),fill=(20,60,180))
    return im
if __name__=='__main__':
    scat=Image.new('RGB',(460*3,460*2))
    for row,theta in enumerate([0,30]):
        v,f=frame(theta)
        print(theta,v.min(0),v.max(0))
        for i,r in enumerate([0,90,180]):
            scat.paste(look(v,5,(0,36,0),(0,r,0),grid=10,dot=4),(i*460,row*460))
    scat.save('check/axis.png')

