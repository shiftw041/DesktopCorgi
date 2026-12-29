"""Motion studies based on the provided print, photos and the four selected Bilibili windows."""
from pole import *
tau=2*pi
def jump(t,a,b):
    q=(t-a)/(b-a)
    return 4*q*(1-q) if 0<q<1 else 0.
def face(r,y,z):return about(rot(r,y,z),C['Head'])
def sway(m,yaw):
    return {k:mul((rot(0,yaw),ZERO),t) for k,t in m.items()}
def aim(m,point,tilt,spin=0):
    m['L']=arm('L',point,[1.,-1.,-.18])
    center=m['L'][2]
    m['Bass']=(rot(*tilt),center+arr([2.78+3*spin,.18+2*spin,8.06+1.1*spin]))
def catch(t):
    # 56.7-59.55. Take weight, brace on the back feet, flex, then release.
    m=basic()
    f=sin(2*pi*t*1.46)
    hold=ease(t,.04,.45)-.26*ease(t,.49,.93)+.15*ease(t,.97,1.45)
    haul=ease(t,1.57,2.37)
    release=ease(t,2.48,2.68)
    settle=ease(t,2.65,2.98)
    j=jump(t,2.34,2.84)
    tilt=3-9*hold-5*haul+6*release+4*settle+1.38*f
    m['Body']=place(rot(tilt,-4+1.85*sin(4*t),-1.4+3.7*release+1.52*hold),C['Body'],[0,15.88-1.26*hold+2.44*j+.33*f,3-1.82*haul+2*release])
    m['Head']=face(-2-6.32*hold-2.4*f-4*haul+2*settle,5+1.5*sin(6*t)+10*release,3*hold-7*release)
    m['LegR']=heel('R',-7*hold,0,-1.14,j,3)
    m['LegL']=heel('L',5*hold,0,1.05,j,-2)
    grip=arr([.52,35+hold*3.43+haul*5.1+1.22*f,22.49-.46*f])
    angle=37-11*hold-12*haul+2*f
    flex=52+hold*12+4*f-42*haul
    ax=rot(angle,0,2)
    up=grip+ax@arr([5.21,4.71,-1.72])
    down=grip+ax@arr([-5.3,-5.18,-1.28])
    m['L']=arm('L',mix(up,arr([24.4,51.45+2.74*j,15.02]),release),[1,-.46,-.1])
    m['R']=arm('R',mix(down,arr([-36.+4*settle,40.47+3*j-13*settle,6.36]),release),[-1,-.64,-.02])
    if t>=2.50:
        m['Bass']=(rot(-15+18*settle,15*settle,22-27*settle),m['L'][2]+arr([3.43,.74,8.18]))
    out=anglepose(m)
    if t<2.50:out.update(cast(m,grip,angle,flex,t))
    return sway(out,143+44*ease(t,2.21,2.76))
def prize(t):
    # 60.2-65.4. The bass is vertical in front of the raised left paw.
    m=basic();p=t*tau/(112/30)
    up=.5-.5*cos(p)
    accent=(1-cos(3*p))*.5
    r=3+1.65*sin(p)
    m['Body']=place(rot(-1.6+.89*sin(2*p),-5.6+4.91*sin(p),r),C['Body'],[.49,16.21+.47*accent,3])
    m['Head']=face(-5.05-4.57*up+2.26*sin(3*p),1+14.12*up-2.14*sin(3*p),5.34+4.11*sin(p+.3))
    m['R']=free('R',(1.82+4.27*sin(2*p-.48),-1.4,4.22),(-7.1,0,2))
    aim(m,[24.1+1.85*cos(p),52.38+2.66*up+1.16*accent,15.24+sin(p+.81)],(-7.2+4.7*sin(p+.39),6.64+13.17*sin(p-.61),-2.52+6.7*sin(p-.87)))
    return anglepose(m)
def spin(t):
    # Three turns in 57 frames. Fish lags behind the wrist, tail flying outward.
    m=basic()
    u=t*tau/(19/30)
    q=u/3
    reach=.5+.5*cos(u+.95)
    m['Body']=place(rot(-10.8+3.27*sin(u),0,5.3*cos(u-.25)+1.15*cos(q)),C['Body'],[.3,16.21+.94*cos(2*u+.7),3.5])
    m['Head']=face(-8.1-5.62*sin(u-.84),-7.3+6.84*cos(u+.74),4.17*sin(u-.61))
    m['R']=free('R',(15*sin(u+.2),10+3*sin(u),-16-23*reach),(-9,-2,6))
    aim(m,[36.55-4.05*reach,40+11.38*reach,4.22+4.28*cos(u-.91)],(-21.1+14.8*sin(u-.54),-31.6+15*sin(u-.37),69.-26.6*reach+9.37*sin(u-.51)+7.67*cos(q)),1)
    for s,k in [(1,'L'),(-1,'R')]:
        lifts=max(0.,s*sin(u+.6))
        m['Leg'+k]=heel(k,-10.25*s*cos(u+.6),s*2.23,-s*1.6,4.7*lifts,4.9*s*cos(u+.6))
    return sway(anglepose(m),-degrees(u)+3.55*sin(2*u)+4.35*sin(q))
def rush(t):
    # Sixteen frames per gait cycle. A fixed screen origin keeps the sprite usable on a desktop.
    m=basic();u=t*tau/(16/30);v=u/5
    pitch=4.5+1.7*cos(2*u+.83)
    bounce=sin(u-.35)**2
    m['Body']=place(rot(pitch,-4.15*cos(u),3.95*sin(u-.37)),C['Body'],[.85*sin(u),15.89+2.55*bounce,2.72])
    m['Head']=face(-8.2-3.74*sin(2*u+.31),4.82*cos(u-.48)+6.48*sin(v),-2.54*sin(u-.92)+3.37)
    m['R']=free('R',(35.6*cos(u-.26),3.5*sin(u),-9.22+2.75*sin(u)),(-24.24+9.36*sin(u-.48),1.7,6))
    aim(m,[25.41+1.72*sin(u),51.05+2.19*cos(u-.18)+1.6*sin(v),14.8+1.86*cos(u+.38)],(-4.4+11.09*cos(u+.86),-12.7+13.13*sin(u-.26),7.55*sin(u-.37)-2.46))
    for k,s in [('L',1),('R',-1)]:
        lift=max(0.,-s*sin(u))
        m['Leg'+k]=heel(k,-24.6*s*cos(u)-5.42*lift,2.46*sin(u),-.63*s+sin(u),5.9*lift+1.11*bounce,8.51*s*cos(u)-.5)
    return sway(anglepose(m),-32.08+27.55*sin(v)-5.31*cos(v))
CLIPS={'01-hook':(catch,92,17),'02-prize':(prize,112,6),'03-spin':(spin,57,18),'04-run':(rush,80,9)}
if __name__=='__main__':
    d=kit()
    for k,(fn,N,pitch) in CLIPS.items():
        imgs=[]
        for i in (list(range(0,19,2)) if fn==spin else np.linspace(0,N-1,10,dtype=int)):
            mesh=posed(d,fn(i/30))
            wide=fn in [catch,spin]
            center=(19,54) if fn==catch else (4 if fn==prize else 0,39)
            scale={catch:1.99,spin:2.02,prize:3.05,rush:2.86}[fn]
            imgs.append(render(mesh,w=272,h=273,scale=scale,center=center,view=(pitch,0,0)))
        sheet(imgs,5,'#f0efee').save('check/'+k+'.png')


