from studio import *
# Shared 30fps rig solve. All new poses grow from the print's neutral bind pose.
def pulse(t,a,b,c,d):return ease(t,a,b)-ease(t,c,d)
def blendtf(a,b,s):
    if s<=0:return a
    if s>=1:return b
    q=Rotation.from_matrix(b[0]@a[0].T).as_rotvec()
    return arr(Rotation.from_rotvec(q*s).as_matrix())@a[0],arr((1-s)*a[1]+s*b[1])
def blendpose(start,end,w):
    # Interpolate actual joint locations, never the large translations around the origin.
    out={}
    for k in C:
        R,_=blendtf(start[k],end[k],w)
        out[k]=place(R,C[k],mix(move(start[k],C[k]),move(end[k],C[k]),w))
    for k in start.keys()|end.keys():
        if k in C:continue
        if k in start and k in end:out[k]=blendtf(start[k],end[k],w)
        elif k in start and w<.99999:out[k]=(start[k][0]*(1-w),start[k][1])
        elif k in end and w>.00001:out[k]=(end[k][0]*w,end[k][1])
    return out
neutral=anglepose(basic())
def gear():
    st=model()
    d=st[0]
    # Small mint travel cup, pale lid, orange silicone ring, angled straw.
    mug=[tube([(0,-8,0),(0,-7.1,0),(0,6.3,0)],[5.13,5.87,6.88],'41adaf',.32,32),
         tube([(0,-7.35,0),(0,-6.61,0)],[5.95,6.01],'a1e8dd',.32,32),
         tube([(0,5.35,0),(0,6.64,0)],7.21,'ef7f4c',.34,32),
         tube([(0,6.52,0),(0,7.48,0),(0,8.11,0)],[7.45,7.28,6.42],'fff3dc',.42,32),
         tube([(0,7.93,0),(0,13.58,0),(-.45,14.12,-.85),(-2,14.38,-5.72)],.82,'50a5aa',.28,14),
         oval((0,.1,6.19),(2.12,2.61,.46),'e9fff3',.24)]
    for x,y in [(-2.34,2.34),(0,3.35),(2.34,2.34)]:mug.append(oval((x,y,6.04),(.73,1.03,.45),'e9fff3',.23,k=14))
    d['Cup']=join(mug),None
    for i in range(9):d['Spray%d'%i]=(oval((0,0,0),[.84,1.38,.86],'89dfef',.6,k=10),None)
    from deskposes import deskgear
    deskgear(d)
    return st
def reel(t,back=False):
    # Reel in, lead the bass by the mouth, release the supporting paw, meet
    # at the wrist, disengage the hook, telescope the rod into the grip.
    m=basic()
    pull=ease(t,.44,1.17)
    strike=ease(t,1.47,2.22)
    recoil=jump(t,2.1,2.94)
    grab=ease(t,1.91,2.83)
    raiseup=ease(t,2.68,3.53)
    home=ease(t,3.18,4.28)
    rest=ease(t,4.16,4.8)
    strain=sin(11*t)*(1-strike)
    m['Body']=place(rot(4-8*pull-9*strike+11*home+2*strain,10-8*strike-5*home, -3+4*strike+2*home),C['Body'],[0,16.1-1.66*pull+2.6*recoil+1.82*home,3-2*strike+2*home])
    m['Head']=face(4-2*pull-7*strike-5*home+strain,12+2*pull+5*strike-15*home,-7+5*strike+8.4*home)
    for k,s in [('L',1),('R',-1)]:
        m['Leg'+k]=heel(k,6*s*pull*(1-home),0,.9*s*(1-home),.22*recoil,-1.55*s*(1-home))
    right=arr([-2.6+4.72*strike,26.6+3*pull+5.4*strike+.67*strain,21.2-1.3*strike])
    swing=ease(t,2.36,2.86)
    right=mix(right,arr([-29.8,33.1,14.61]),swing)
    right=mix(right,arr([-20.3,15.1,5.93]),home)
    m['R']=arm('R',right,[-1,-.52,-.14])
    start=move(m['Body'],m['R'][2])
    angle=26+2.36*strain-10*strike
    roll=-52+7*pull+3*strike+47*swing+26*home
    ax=rot(angle,0,roll)
    grip=m['R'][2]+ax@arr([2.4,4.56,2.46])
    left=grip+ax@arr([3.95,5.77,-1.77])
    reach=arr([29.62-4*raiseup,46.3+6.28*raiseup,15.6+.68*raiseup])
    m['L']=arm('L',mix(left,reach,grab),[1,-.62,-.3])
    out=anglepose(m)
    # Settle precisely into the first frame of the trophy hold.
    final=prize(0)
    if rest:out=blendpose(out,{k:final[k] for k in C},rest)
    entry=ease(t,0,.48)
    if entry<1:out=blendpose(neutral,out,entry)
    bank=arr([65.6,1.3,47.])
    origin=bank+arr([.6*sin(6*t),.31*sin(8*t),.3*sin(3*t)])*(1-strike)
    lift=ease(t,1.95,2.85)
    if t>=1.95:
        # Full-sized fish emerges through a clipped surface. Momentum carries it through a damped swing.
        R=m['Body'][0]@rot(-5+9*sin(13*(t-2.78))*math.exp(-max(t-2.78,0)*5),-2+7*raiseup,-4+12*sin(10*(t-2.76))*math.exp(-max(t-2.76,0)*3.9))
        R=blendtf((I,ZERO),(R,ZERO),ease(t,2.07,2.58))[0]
        catchPos=move(m['Body'],m['L'][2]+arr([2.78,.18,8.06]))
        pos=mix(origin+arr([2.35,-20.35,0]),catchPos,lift)
        pos+=arr([9.5,21.3,-2.4])*sin(pi*lift)
        # During the flight the wrist target stops influencing the fish once fully settled.
        out['Bass']=blendtf((R,pos),final['Bass'],rest)
        mouth=move(out['Bass'],[-2.35,20.35,0])
    else:mouth=origin
    depart=ease(t,3.01,3.36)
    rod=entry*(1-ease(t,3.36,4.13))
    if rod>.00001:
        head=mul(m['Body'],(ax,grip))
        out['Grip']=head[0]*rod,head[1]
        bottom=move(out['Grip'],[0,13.72,0])
        for i in range(18):
            u=(i+.5)/18
            flex=54+9*pull-69*strike+4*strain+4*recoil
            ray=rot(angle+14*u,0,roll-flex*u**1.41)
            end=bottom+m['Body'][0]@ray@arr([0,3.63*rod,0])
            out['Cane%02d'%i]=span(bottom,end)
            bottom=end
        if depart<.99999:
            dest=mix(bottom,mouth,entry*(1-depart))
            def knot(q):
                return mix(bottom,dest,q)+arr([2.3,-4*(1-strike)-.85,0])*(q*(1-q)*4*entry*(1-depart))
            for i in range(8):out['Line%02d'%i]=span(knot(i/8),knot((i+1)/8))
            out['Float']=rot(-8+4*sin(6*t),0,6*cos(7*t))*entry*(1-depart),knot(.926-.13*strike)
    for i in range(2):
        sc=entry*(1-ease(t,2.21+.06*i,2.89+.18*i))*(.76+.44*i+.098*sin(8*t-i*1.2)+ease(t,1.98,2.43)*.72)
        if sc>.001:out['Wave%d'%i]=(I*sc,bank-arr([0,1.19,0]))
    for i in range(9):
        fract=(t-2.04-.014*(i%4))/(.48+.096*(i%3))
        if 0<fract<1:
            j=tau*i/9+.12
            q=jump(fract,0,1)
            xyz=bank+arr([(5+13*fract)*sin(j),q*(6+4.9*(i%3)),(5+12*fract)*cos(j)])
            out['Spray%d'%i]=rot(24*cos(j),0,-42*sin(j))*q**.58,xyz
    if back:
        # Rear view remains on the opposite shoulder until the catch, then follows the turn.
        yaw=(202-11*strike-191*ease(t,3.68,4.8))*ease(t,0,.51)
        out=sway(out,yaw)
    return out



def blink(t,start):
    return pulse(t,start,start+.08,start+.121,start+.218)
def squint(t,*starts):
    return max([blink(t,k) for k in starts]+[0])
def carry(t,k):
    fn,dur=(spin,57/30) if k=='spin' else (rush,80/30)
    hold=prize(0)
    if t<.3:return blendpose(hold,fn(0),ease(t,0,.3))
    if t<dur+.3:return fn(t-.3)
    return blendpose(fn(dur),hold,ease(t,dur+.3,dur+.6))
def transfer(t,take=False):
    x=1.-t if take else t
    m=basic()
    w=ease(x,.03,.56)
    m['Body']=about(rot(6*w,11*w,2.7*w),C['Body'])
    m['Head']=face(3.1*w,6*w,-6*w)
    m['L']=arm('L',[23,43,20],[1,-1,0])
    p=anglepose(m)
    p['Bass']=rot(1,18,-27),move(m['Body'],m['L'][2]+arr([2.3,.35,9.25]))
    p=blendpose(prize(0),p,w)
    if x>.38:
        v=ease(x,.38,.77)
        r,pos=p['Bass']
        p['Bass']=r*(1-v*.9999),pos+arr([11,9,19])*v
    return blendpose(p,neutral,ease(x,.54,1))
def motion(k,t):
    if k in ('front','rear'):
        return reel(t,k=='rear'),[squint(t,.66,1.78,3.54),.38*jump(t,1.85,2.4),.6*jump(t,2.15,2.58)]
    if k in ('spin','run'):return carry(t,k),[squint(t,.57,1.78),.37*(.5-.5*cos(16*t)),.39*(.5-.5*cos(16*t-.3))]
    if k=='prize':return prize(t),[squint(t,.89,2.82),.4*jump(t,1.71,2.1),.43*jump(t,1.96,2.48)]
    if k in ('offer','lift'):return transfer(t,k=='lift'),[blink(t,.34),0.,0.]
    if k in ('sleep','typing','tap','sit','nap'):
        from deskposes import typing,sleep,snores
        if k=='sleep':return sleep(t)
        if k=='nap':
            tf,fx=activity(k,t);snores(tf,t,pulse(t,.48,.8,3.31,3.57),[13,64,12]);return tf,fx
        return typing(t,interactive=k=='tap',sit=k=='sit')
    return activity(k,t)
FRAMES={'front':145,'rear':145,'prize':112,'spin':76,'run':99,'lift':31,'offer':31}
def emerge(k,t):
    if k not in ('front','rear') or t>2.6 or t<1.95:return 0.
    a,b=reel(t)['Bass']
    return float(max(0,min(1,(1.25-b[1]+25.45)/45.8)))
def evaluate(st,k,i):
    t=i/30;tf,exp=motion(k,t)
    meshes=deform(st,tf,exp)
    if k in ('front','rear') and 'Bass' in tf and t<2.6:
        v=meshes[6][0];under=v[:,1]<1.25
        p=move(tf["Bass"],[-2.35,20.35,0]);u=ramp(p[1]-1.25,0,23)
        v[under,0]=p[0]+(v[under,0]-p[0])*u;v[under,2]=p[2]+(v[under,2]-p[2])*u
        v[under,1]=1.25
    return meshes


def activity(k,t):
    m=basic()
    if k=='look':
        i=int(round(t*30));az=(i%31-15)/3;el=(i//31-6)/3
        m['Body']=about(rot(el*1.87,az*2.19,-az*.81),C['Body'])
        m['Head']=face(7.12*el,6.34*az,1.42*az)
        m['L']=free('L',(-abs(az),0,max(0,az)*2.06))
        m['R']=free('R',(-abs(az),0,min(0,az)*2.06))
        return anglepose(m),[0,max(0,az*.076),max(0,-az*.076)]
    if k=='peek':
        u=t/2.5
        w=pulse(u,0,.26,.71,1)
        p=signature()
        p['Head']=face(-.58+3.44*sin(tau*u),1.8+6.84*cos(tau*u),13.6+1.7*sin(tau*u))
        return blendpose(neutral,anglepose(p),w),[blink(t,1.08),.84*jump(t,.73,1.05),.63*jump(t,1.4,1.71)]
    if k=='hello':
        w=pulse(t,.06,.55,1.54,2)
        phase=(t-.55)*tau*1.7
        m['Body']=about(rot(-4*w,5*w,5*w),C['Body'])
        m['Head']=face(-4+1.4*sin(7*t),-4,5.14+4.5*cos(6*t))
        m['L']=arm('L',[27.51+6.49*cos(phase),52.3+3.6*sin(phase),12.64-2.8*cos(phase)],[1,-1,-1])
        m['R']=free('R',(1,0,-3),(-7,-2,9))
        return blendpose(neutral,anglepose(m),w),[blink(t,.97),.45*jump(t,.64,.92),.56*jump(t,.51,.79)]
    if k=='nap':
        w=pulse(t,.04,.76,3.31,4)
        dip=2.8*sin((t-.7)*4.65)+3.63*jump(t,2.5,2.91)
        m['Body']=place(rot(5.82,0,1.7),C['Body'],[0,14.3+.47*cos(4.65*t),3])
        m['Head']=face(10+dip,-6,9+3.65*cos(4.64*t))
        m['L']=free('L',(-16,2,-4),(-16,-12,-15))
        m['R']=free('R',(-16,-2,4),(-16,12,15))
        return blendpose(neutral,anglepose(m),w),[pulse(t,.25,.54,3.52,3.75),.85*w,.74*w]
    if k=='stretch':
        w=pulse(t,.15,.97,2.28,3.06)
        dip=jump(t,.01,.51)
        swing=sin(4.2*t)
        m['Body']=place(rot(-9*w+6*dip,6*swing*w,6.64*swing*w),C['Body'],[0,16-1.86*dip+1.66*w,3])
        m['Head']=face(-8*w+3*dip,5*w,3*swing*w)
        for key,s in [('L',1),('R',-1)]:
            m[key]=free(key,(-4*w,7*s*w,s*(108+6*s*swing)*w),(-14*w,0,s*(11+3*s*swing)*w))
            m['Leg'+key]=heel(key,-9*w,0,0,0,-1*w)
        return blendpose(neutral,anglepose(m),pulse(t,0,.12,3.02,3.2)),[pulse(t,.77,1.02,2.17,2.36),.41*w,.43*w]
    if k=='water':
        w=pulse(t,0,.48,2.97,3.5)
        sip=pulse(t,.54,1.16,2.39,2.9)
        bob=.5-.5*cos(t*13)
        m['Body']=about(rot(1.6-sip*7,1.2,-.8),C['Body'])
        m['Head']=face(4.1-sip*(6.9+2.28*bob),-3.45,2-.86*sip)
        nose=move(m['Head'],[-.12,49.5,20.27])
        r=rot(-.5-3*sip,0,1.5-.64*bob)
        mug=mix(arr([3.3,27.4,25.7]),nose-r@arr([-2,14.38,-5.72]),sip)
        for side,s in [('L',1),('R',-1)]:
            m[side]=arm(side,mug+arr([10.98*s,1.7,-3.42]),[s,-.7,-.1])
        tf=anglepose(m)
        tf['Cup']=mul(m['Body'],(r,mug))
        return blendpose(neutral,tf,w),[pulse(t,1.28,1.45,2.16,2.29),.63*jump(t,1.31,1.81),.32*sip]
    if k in ('pawL','pawR','jump'):
        s=1 if k=='pawL' else -1 if k=='pawR' else 0
        w=pulse(t,.11,.39,.52,.93)
        play=jump(t,.17,.75)
        dip=jump(t,0,.25)+.6*jump(t,.72,1.04)
        m['Body']=place(rot(-6*play+4*dip,17*s*w,-s*7.5*play),C['Body'],[6*s*play,16+(6.33 if s else 12.21)*play-2.3*dip,3])
        m['Head']=face(-4*w,6*s*w,-6*w)
        for key,sign in [('L',1),('R',-1)]:
            toward=(s==sign or s==0)
            m[key]=free(key,(-43*w if toward else 14*w,0,sign*w*(46 if toward else 13)),(-14*w,0,sign*w*4))
            m['Leg'+key]=heel(key,-16*play*sign,sign*5*play,6*s*play,play*((4.37 if s else 10)+sign),3.21*sign*w)
        return blendpose(neutral,anglepose(m),pulse(t,0,.09,1.,1.1)),[blink(t,.76),.7*play,.62*play]
    if k=='hold':
        w=sin(tau*t/.99)
        m['Body']=about(rot(1.2,5*w,4*w),C['Body'])
        m['Head']=face(3.5,-3*w,-3*w)
        for key,s in [('L',1),('R',-1)]:
            m[key]=free(key,(12*w,0,8*s+11*w))
            m['Leg'+key]=heel(key,-11*w*s,0,0,1.5+s*w,-2.35*s*w)
        return anglepose(m),[0,.29,.31]
    raise ValueError(k)
FRAMES.update(hello=61,peek=76,stretch=97,water=106,nap=121,pawL=34,pawR=34,jump=34,hold=30,look=403,sleep=199,typing=147,sit=20,tap=18)



