"""Print-based new motion set. Small local props use the print's millimetre coordinates."""
from studio import *
from actions import pulse,blendtf,neutral
def slab(p,r,h,tone,curve=.4):
    x,z=r
    corners=np.repeat([[x-curve,z-curve],[-x+curve,z-curve],[-x+curve,-z+curve],[x-curve,-z+curve]],6,0)
    a=(np.arange(4)[:,None]*pi*.5+np.linspace(0,pi*.5,6)).ravel()
    u=np.c_[np.cos(a),np.sin(a)]
    rim=min(.33,curve*.63,h*.29)
    parts=[]
    for dy,recess in [(-h*.5,rim),(-h*.5+rim*.94,0),(h*.5-rim,0),(h*.5-.18*rim,.34*rim),(h*.5,rim),(h*.5,rim+.026)]:
        edge=corners+u*(curve-recess)
        parts.append(np.c_[edge[:,0],np.full(24,dy),edge[:,1]])
    verts=np.vstack(parts)
    fs=grid(len(parts),24)
    cap=np.array([[0,i,i+1] for i in range(1,23)])
    fs=np.vstack([fs,cap,cap[:,::-1]+len(verts)-24])
    return item(verts+p,fs,tone,.2)
def glasses():
    b=[];dark='312939'
    for s in [-1,1]:
        def P(a):
            x=6.81+5.13*cos(a);y=62.53+4.9*sin(a)
            z=16.65-1.45*cos(a)+5.38*max(0.,-sin(a))**2
            return [x*s-.24,y,z]
        b.append(tube([P(a) for a in np.linspace(0,2*pi,69)],.545,dark,.4,10))
        b.append(tube([P(a) for a in np.linspace(1.08,2.04,13)],.559,'785335',.27,9))
        b.append(tube([P(0),[s*14-.24,62.84,11.65],[s*15.82-.24,62.54,6.1],[s*16.96-.24,61.15,2.65]],.41,dark,.33,8))
        b.append(oval(arr(P(0))+[s*.52,0,.17],[.82,.61,.64],'d69432',.58,k=14))
        b.append(tube([[s*8.95-.24,65.25,15.03],[s*9.51-.24,64.61,14.78],[s*9.94-.24,63.86,14.58]],[.04,.205,.065],'fff6e6',-1,7))
    b.append(tube([[-2.03,62.56,16.77],[-1.28,63.31,17.06],[-.23,63.42,17.18],[.92,63.31,17.06],[1.54,62.56,16.77]],.424,dark,.39))
    return join(b)
def deskgear(d):
    d['Specs']=(glasses(),None)
    pads=[oval((0,-.14,5.54),(2.89,.53,2.27),'a04c2c',.18)]
    for x in (-2.78,0,2.78):pads.append(oval((x,-.13,9.1-.16*x*x),(1.01,.55,1.21),'a04c2c',.23,k=16))
    for k in ['PadL','PadR']:d[k]=(join(pads),None)
    shell=[slab((0,0,0),(23.97,8.3),3.1,'364453',1.38),slab((0,-.53,0),(24.12,8.38),.53,'73c6be',1.32)]
    for row in range(4):
        for col in range(12):
            if row==3 and 3<=col<=8:continue
            x=(col-5.5)*3.78;z=(row-1.5)*3.58
            c='f4f1df'
            if row==3 or col in (0,11):c='72bebf'
            if (row,col) in [(0,0),(2,11),(3,10)]:c='ffac44'
            key=slab((x,2.15,z),(1.63,1.46),1.54,c,.42)
            if row==0 and col in (3,8):
                d['Key'+('L' if col==8 else 'R')]=(slab((x,2.15,z),(1.63,1.46),1.54,'fbb456',.42),None)
            else:shell.append(key)
    shell.append(slab((0,2.15,5.37),(10.87,1.46),1.54,'ffbd60',.45))
    shell.append(oval((19.75,.36,8.3),(.57,.45,.22),'8dffdd',-1,k=11))
    d['Keyboard']=join(shell),None
    parts=[]
    for dep,r,c in [(0,.355,'fcfeff'),(.275,.223,'3677b7')]:
        points=[[-.78,.75,dep],[.72,.75,dep],[-.72,-.75,dep],[.78,-.75,dep]]
        parts.append(tube(points,r,c,-1,12))
        parts.extend(oval(p,(r,r,r),c,-1,k=10) for p in points)
    letter=join(parts)
    for i in range(3):d['Z'+str(i)]=letter,None
def snores(tf,time,weight,base):
    for i in range(3):
        u=(time/2.+i/3)%1
        s=(1.94+u*2.78)*weight*ease(u,0,.12)*ease(u,1,.86)
        if s<.001:continue
        offset=arr([19.6*u+1.01*sin(6.28*u),22.4*u,0])
        tf['Z'+str(i)]=(rot(-7,0,-14+22*sin(4.6*u))*s,arr(base)+offset)
def snooze(t):
    # Before contact rotate around the planted foot. The lower paw leads the fall.
    settle=ease(t,1.04,1.47)
    impact=jump(t,1.06,1.39)
    recover=ease(t,5.51,6.55)
    sleepy=ease(t,.03,.49)*(1-recover)
    lean=pulse(t,.06,.36,.36,.71)
    side=ease(t,.44,1.14)*(1-recover)
    s=settle*(1-recover)
    breath=sin((t-1.48)*pi)*s
    m=basic()
    m['Head']=face(6.24*sleepy-4.8*s+2.07*breath,-6.7*side,9.1*sleepy-3*impact+1.27*breath)
    m['R']=free('R',(-42*sleepy,2*side,11*side),(-72*side,18*side,-27*side))
    m['L']=free('L',(-15*sleepy,-18*side,-12*side),(-13*side,-5*side,-17*s))
    for k,dir in [('R',-1),('L',1)]:
        m['Leg'+k]=heel(k,(-38 if dir<0 else -19)*side,8*dir*side,dir*side,1.8*side,4*side)
    tf=anglepose(m)
    roll=86*side-8.2*lean-5.5*impact+.55*breath
    rotator=rot(2.83*sleepy,-6.7*side,roll)
    pivot=place(rotator,C['Body'],[22.84*side,16+3.44*side,2.84])
    tf={k:mul(pivot,f) for k,f in tf.items()}
    # Contact bounds from actual print geometry are applied in the pose pass below.
    q=.87*sleepy
    snores(tf,t-1.29,pulse(t,1.28,1.66,5.16,5.49),[-30.62,48.2,15.1])
    return tf,[pulse(t,.27,.52,5.35,5.57),q+.1*s,q+.12*impact]
SAMPLES={}
def contact(tf):
    if not SAMPLES:
        for k in KEYS:
            with np.load('work/'+k+'.npz') as q:v=q['v'][::11]
            if k.startswith('Arm'):
                SAMPLES[k]=v[v[:,1]>27.4];SAMPLES['Fore'+k[-1]]=v[v[:,1]<=27.4]
            else:SAMPLES[k]=v
    return min((v@tf[k][0][1]+tf[k][1][1]).min() for k,v in SAMPLES.items())
def sleep(t):
    tf,fx=snooze(t)
    y0=contact(tf)
    for k in C:
        a,b=tf[k];tf[k]=a,b+arr([0,-y0+.09,0])
    return tf,fx
def typing(t,interactive=False,sit=False):
    # An 18-frame two-paw loop can start on either side. Both half-cycles meet the same resting pose.
    tw=t if interactive else max(0,t-.68)
    w=ease(t,.01,.62) if not interactive else 1.
    if not interactive and not sit:w*=ease(t,4.84,4.21)
    activity=0. if sit else (1. if interactive else pulse(t,.7,.88,3.76,4.23))
    phase=tw/.30
    left=sin((phase%1)*pi)**2*activity if int(phase)%2==0 else 0.
    right=sin((phase%1)*pi)**2*activity if int(phase)%2==1 else 0.
    sway=left-right;thump=left+right
    blinkweight=0 if interactive or sit else max(pulse(t,1.31,1.4,1.46,1.55),pulse(t,3.47,3.58,3.64,3.76))
    m=basic()
    m['Body']=place(rot(-11.31+1.72*thump,1.6*sway,-1.8*sway),C['Body'],[.36*sway,14.81-.54*thump,1.73])
    # Leave the muzzle above the paws and turn down to inspect the keys.
    m['Head']=face(16+.9*thump,2.6*sway+2.2*sin(tw*4.73)*activity*(not interactive),-3.7*sway)
    for k,sign in [('L',1),('R',-1)]:
        p=left if k=='L' else right
        m['Leg'+k]=place(rot(-63,sign*14,sign*7),C['Leg'+k],[sign*17.35,8.95,13.5])
        target=arr([sign*(9.72-.67*p),27.7-6.21*p,24.35+.33*p])
        R,b=m['Body']
        m[k]=arm(k,R.T@(target-b),[sign,-.45,-.4])
    out=anglepose(m)
    for k in C:
        R,_=blendtf(neutral[k],out[k],w)
        out[k]=place(R,C[k],mix(C[k],move(out[k],C[k]),w))
    if w>1.e-5:
        for k,sign in [('L',1),('R',-1)]:
            out['Pad'+k]=mul(out['Leg'+k],place(I*w,[0,0,6],[11.66*sign,.08,6]))
        out['Specs']=mul(out['Head'],place(I*max(.00001,w),[0,62,14],[0,62+9*(1-w),14+4*(1-w)]))
        board=rot(23,0,0)*w
        center=arr([0,12.57-8*(1-w),21.87])
        out['Keyboard']=board,center
        for k,amount in [('L',left),('R',right)]:
            out['Key'+k]=board,center+board@arr([0,-.86*amount,0])
    return out,[blinkweight,.16*w+.28*left,.16*w+.28*right]



