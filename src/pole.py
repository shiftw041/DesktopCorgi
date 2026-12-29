"""Flexible fishing pole. The orange blank and line are posed in 3D, even in the exported animation."""
from rig import *
def fishing_gear():
    # longitudinal display sections use transforms mapping y=0..1 to adjacent endpoints
    p={'Grip':join([tube([(0,-12,0),(0,-11.55,0),(0,9,0),(0,12.3,0)],[1.65,2.17,2.13,1.64],'524138',.22),
            tube([(0,-13,0),(0,-11.4,0)],[1.43,2.31],'d1be96',.68),
            tube([(0,-10.8,0),(0,-9.9,0)],2.22,'ebae58',.43),
            tube([(0,10.96,0),(0,14,0)],[1.94,1.74],'384b55',.44),
            tube([(0,13.29,0),(0,14,0)],1.83,'ffeaaa',.49),
            tube([(0,-3,0),(0,-3,3.67)],1.21,'374e58'),
            tube([(-2.56,-3,4.11),(2.56,-3,4.11)],3.33,'394953',.54,20),
            tube([(-1.7,-3,4.11),(1.7,-3,4.11)],3.42,'d5dfc5',.52,20),
            tube([(2.56,-3,4.11),(3.41,-3,4.11)],1.83,'ce8233',.35),
            tube([(3.4,-3,4.11),(3.46,-6.87,3.8),(5.25,-6.87,3.8)],.54,'334250',.52)]),
       'Float':join([tube([(0,-4.6,0),(0,6,0)],.38,'dd562b'),oval((0,0,0),(2.57,3.43,2.57),'fe4827',.4),
              tube([(0,-.69,0),(0,.71,0)],[2.55,2.55],'fff4d8',.35,22),oval((0,-3.8,0),(.93,1.3,.93),'304654')])}
    for i in range(18):
        r=1.8-.061*i
        pieces=[tube([(0,-.03,0),(0,1.04,0)],[r,r-.061],'f3a341',.31)]
        if i in (4,10,16):
            pieces+=[tube([(0,.26,0),(0,.86,0)],r+.14,'3c5157',.46),
                     tube([(0,.54,0),(0,.67,0)],r+.18,'fee7b8',.49)]
        p['Cane%02d'%i]=join(pieces)
    for i in range(8):p['Line%02d'%i]=tube([(0,-.001,0),(0,1.001,0)],.225,'eddba6',.27,7)
    for i in range(2):
        a=np.linspace(0,2*pi,72)
        p['Wave%d'%i]=tube(np.stack([np.cos(a)*10,np.zeros_like(a),np.sin(a)*10],axis=1),.36 if i==0 else .24,'7fdbea' if i==0 else 'afe8ef',-.3,7)
    return {k:(m,None) for k,m in p.items()}
def span(a,b):
    R=turn([0,1,0],b-a)
    return R@np.diag(arr([1.,np.linalg.norm(b-a),1.])),a
def cast(m,grip,angle,flex,t):
    body=m['Body'];ax=rot(angle,0,2)
    start=mul(body,(ax,arr(grip)))
    tf={'Grip':start}
    bottom=move(start,[0,13.72,0])
    for i in range(18):
        w=(i+.5)/18
        R=rot(angle+flex*w**1.38,0,2+sin(4*t)*w*6)
        end=bottom+body[0]@R@arr([0,3.63,0])
        tf['Cane%02d'%i]=span(bottom,end)
        bottom=end
    dest=arr([2.8*sin(7*t),.97,108+3*sin(5*t)])
    slack=5+3*cos(5*t)
    def strand(r):
        return (1-r)*bottom+r*dest+arr([-2,-slack,.13])*r*(1-r)*4
    for i in range(8):
        tf['Line%02d'%i]=span(strand(i/8),strand((i+1)/8))
    tf['Float']=(rot(-9+9*sin(9*t),0,8*cos(11*t)),strand(.973))
    for i in range(2):
        s=.75+.39*i+.18*sin(8*t-i*1.6)
        tf['Wave%d'%i]=(I*s,arr([.4,.4,108.8]))
    return tf
def kit():
    o=wardrobe();o.update(fishing_gear())
    return o


