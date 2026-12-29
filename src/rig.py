from props import *
from math import sin,cos,atan2,radians,degrees,sqrt
unit=lambda v: norm(arr(v))
ZERO=arr([0.,0.,0.])
I=rot()
def turn(a,b):
    a=unit(a);b=unit(b)
    ax=np.cross(a,b);al=np.linalg.norm(ax)
    if al<1e-6:return I
    return arr(Rotation.from_rotvec(ax*(atan2(al,np.dot(a,b))/al)).as_matrix())
def place(r,pivot,new):
    return r,arr(new)-r@arr(pivot)
def move(tf,p):return tf[0]@arr(p)+tf[1]
def mul(a,b):return (a[0]@b[0],move(a,b[1]))
def shift(x=0,y=0,z=0):return I,arr([x,y,z])
def about(rot,p):return place(rot,p,p)
def trs(tf,ms):
    v,f,n,c,g=ms
    R,t=tf
    return v@R.T+t,f,n@R.T,c,g
C={'Body':arr([0,16,3]),'Head':arr([0,45.65,-.7])}
W={}
for key,s in [('L',1),('R',-1)]:
    C['Arm'+key]=arr([s*12.53,38.8,-.91])
    C['Fore'+key]=arr([s*17.66,27.56,.39])
    C['Leg'+key]=arr([s*10.9,8.32,5.61])
    W[key]=arr([s*20.69,14.71,4.31-s*.28])
def arm(key,hand,pole,ratio=1):
    a=C['Arm'+key];b=C['Fore'+key];c=W[key]
    ax=unit(arr(hand)-a)
    L=np.linalg.norm(arr(hand)-a);l1=np.linalg.norm(b-a);l2=np.linalg.norm(c-b)
    L=np.clip(L,9,l1+l2-.06)
    dist=(l1*l1+L*L-l2*l2)/(2*L)
    offset=unit(arr(pole)-np.dot(arr(pole),ax)*ax)
    el=a+dist*ax+sqrt(max(.0,l1*l1-dist*dist))*offset
    hand=a+ax*L
    # Transport the orientation through the elbow so both extremes share a bend plane.
    mid=turn(c-a,ax)
    top=turn(mid@(b-a),el-a)@mid
    bot=turn(mid@(c-b),hand-el)@mid
    return place(top,a,a),place(bot,b,el),hand
def free(key,alpha=(0,0,0),beta=(0,0,0)):
    a=C['Arm'+key];b=C['Fore'+key]
    U=about(rot(*alpha),a)
    L=mul(U,about(rot(*beta),b))
    return U,L,move(L,W[key])
def basic():
    return {'Body':(I,ZERO),'Head':(I,ZERO),'L':free('L'),'R':free('R'),'LegL':(I,ZERO),'LegR':(I,ZERO)}
def bend(t):
    return float(t*t*(3.-2.*t))
def ease(t,a,b):return bend(min(1,max(0,(t-a)/(b-a))))
def state(m):
    body=m['Body'];out={'Body':body,'Head':mul(body,m['Head'])}
    for k in ['L','R']:
        out['Arm'+k]=mul(body,m[k][0])
        out['Fore'+k]=mul(body,m[k][1])
        out['Leg'+k]=m['Leg'+k]
    return out
def heel(key,tilt=0,roll=0,dx=0,dy=0,dz=0):
    p=C['Leg'+key]
    side=1 if key=='L' else -1
    foot=rot(tilt,side*3,roll)
    probe=arr([side*11.7,0,6.1])
    off=move(about(foot,p),probe)[1]-abs(foot[1,2])*5.46-abs(foot[1,0])*4.76
    return place(foot,p,p+[dx,dy-off-.1,dz])
def signature():
    m=basic()
    m['Body']=place(rot(-.2,-.5,6.3),C['Body'],[0,16.1,3])
    m['Head']=about(rot(-.58,1.8,13.6),C['Head'])
    m['R']=free('R',(-5,-4,8),(-7,-5,.5))
    m['L']=free('L',(87,-8,1),(-54,-14,-24))
    return m
def anglepose(m):
    r=state(m)
    if 'Bass' in m:r['Bass']=mul(m['Body'],m['Bass'])
    return r
def wardrobe():
    d={}
    for k in KEYS:
        model=load(k);w=None
        if k=='Body':w=(ramp(model[0][:,1],29,45.8)*.75)[:,None]
        if k.startswith('Arm'):
            v=model[0]
            w=ramp(v[:,1],33,21.62)[:,None]
        d[k]=(model,w)
    d['Bass']=(fish(),None)
    return d
def posed(scene,tfs):
    result=[]
    for k,(mesh,w) in scene.items():
        if k not in tfs:continue
        m=trs(tfs[k],mesh)
        if w is not None:
            v,f,n,c,g=m
            uu,_,nn,_,_=trs(tfs['Head' if k=='Body' else 'Fore'+k[-1]],mesh)
            m=v+(uu-v)*w,f,norm(n+(nn-n)*w),c,g
        result.append(m)
    return result
def investigate(scene,func,path):
    picks=[(0,0),(-3,-32),(4,65),(0,110),(-7,165),(4,-84)]
    imgs=[]
    for el,az in picks:
        v=posed(scene,anglepose(func()))
        imgs.append(render(v,w=370,h=455,scale=5.12,view=(el,az,0)))
    sheet(imgs,3,'#dedfe2').save(path)
if __name__=='__main__':
    scene=wardrobe()
    investigate(scene,signature,'check/sign.png')
    def lifted():
        m=basic()
        m['L']=arm('L',(26,54,15),(1,-1,-.04))
        m['Head']=about(rot(-10,2,7),C['Head'])
        m['Bass']=(rot(-6,8,-4),m['L'][2]+[1,1,7.85])
        return m
    investigate(scene,lifted,'check/lift.png')




