from geom import *
def rgb(hex):
    return np.array(list(bytes.fromhex(hex)),'f')/255.
def paint(key,v,n):
    x,y,z=v.T
    nx,ny,nz=n.T
    a=np.abs(x)
    # Break the edge of the markings along short tufts, without screen-space noise.
    noise=.10*np.sin(x*5+z*2+y*1.77)+.065*np.sin(z*4.7-x*3+y*2.61)+.13*np.sin(x*2.41+y*.8+z*2.7)+.048*np.cos(z*29+x*12+y*16)
    warm=sat(.4*ramp(y,3,40)+.25*ramp(z,-5,19)+.35*ramp(y,47,68))
    c=mix(rgb('db791b'),rgb('ffb934'),warm)
    cream=mix(rgb('f9eac5'),rgb('faf6e6'),sat(.37+.55*ramp(z,0,14)+.12*ramp(y,6,65)))
    g=np.zeros(len(v),'f')
    if key=='Head':
        q=x+.22+.018*(z-13)
        b=abs(q)
        c=mix(rgb('df7616'),rgb('ffb82c'),sat(.29+ramp(y,48,70)*.48+.2*ramp(z,-2,14)))
        # Blaze narrows between the eyes, then broadens over the muzzle.
        blaze=(2.04+.66*ramp(y,64,70)+.66*ramp(y,63,60))*ramp(z,-.98,4.1)
        line=60.92-.275*b-.012*b*b+noise
        white=np.maximum(ramp(b+noise,blaze+.38,blaze-.31)*ramp(z,.1,2.3),ramp(y,line+.52,line-.46))
        white*=ramp(z+noise,-.3,3.66)
        white=np.maximum(white,ramp(y,50.9,48.2)*ramp(z,-3,3))
        c=mix(c,cream,white)
        # Ear liner evaluated on the front of the original concave ear shell.
        mid=12.67-.066*(y-72)
        er=np.sqrt(((a-mid+.13*noise)/(5.23-.09*(y-70)))**2+((y-69)/10.07)**2)
        pinch=ramp(z,5.9,3.7)*ramp(y,76.2,70)+ramp(y,70,76.2)
        inside=ramp(er+noise*.046,1.015,.88)*ramp(nz,.08,.58)*pinch*ramp(y,60,64)
        coral=mix(rgb('f7b48b'),rgb('ffedcf'),sat(.68*ramp(er,.32,.86)+.6*ramp(y,67,78)))
        c=mix(c,coral,inside)
        # The shallow depression directly under the two muzzle lobes.
        lipy=49.02-.467*b+.026*b*b
        mouth=ramp(z,14,17)*ramp(b,7.83,5.8)*np.exp(-((y-lipy)/.19)**2)
        crease=ramp(z,21,22.3)*ramp(y,48.84,49.44)*ramp(y,52.61,51.5)*np.exp(-(q/.133)**2)
        c=mix(c,rgb('945539'),.54*mouth+.22*crease)
        # Nose follows the sloping boundary beneath the raised leather, around the actual nostrils.
        leather=z-23.52+.225*(y-56)+.007*b*b
        mask=ramp(leather,-.46,-.21)*ramp(y,51.4,51.66)*ramp(b,4.87,4.33)
        nose=mix(rgb('312932'),rgb('464048'),ramp(y,53.7,59.4))
        nose=mix(nose,rgb('160f19'),ramp(ny,-.43,-.84)*ramp(b,1.12,1.73)*ramp(y,55.8,54.3))
        c=mix(c,nose,mask)
        g[mask>.45]=.92
        # Irises track the two asymmetric raised ovals.
        eye=np.hypot((b-6.55+.164*(y-62.17))/1.802,(y-62.23)/2.547)
        edge=ramp(eye,1.03,.889)*ramp(z,9,10.65)
        iris=mix(rgb('32212c'),rgb('9c633e'),ramp(y,62.6,60.28))
        pupil=np.sqrt(((b-6.47+.15*(y-62))/1.35)**2+((y-62.6)/1.96)**2)
        iris=mix(iris,rgb('2a1b27'),ramp(pupil,1.10,.8))
        iris=mix(iris,rgb('311c1a'),ramp(eye,.79,.97))
        c=mix(c,iris,edge)
        g[edge>.4]=1.1
        for dx,dy,sz in [(-.36,.83,.368),(.46,.19,.145)]:
            glint=np.hypot((q-np.sign(q)*6.49-dx),(y-62.24-dy)*.88)
            m=ramp(glint,sz+.178,sz-.134)*edge
            c=mix(c,rgb('fffaf7'),m)
            g[m>.54]=1.1
    elif key=='Body':
        width=curve(y,[[0,5],[4,8.9],[6,12.8],[10,15.2],[14,16.08],[20,15.94],[26,14.7],[32,12.91],[37,10.9],[42,7.34],[47,6.5]])[:,0]
        bib=ramp(a+noise,width+.47,width-.62)*ramp(z+noise,3,8.56)*ramp(y+noise,2,4)
        c=mix(c,cream,bib)
        collar=42.03+2.28*ramp(z,10.3,-.88)*ramp(z,-12.4,-.4)
        necktop=44.28+2.45*ramp(z,9.8,-2.0)
        band=ramp(y,collar-.13,collar+.09)*ramp(y,necktop+.82,necktop+.42)
        buckle=(z>8)&(y>40)&(y<44.55)&(abs(x+.23)<.74)
        c=mix(c,mix(rgb('a41316'),rgb('db2821'),ramp(y-collar,-.31,1.75)),band)
        g[band>.4]=.11
        r=np.hypot((x+.29),(y-39.12)*1.09)
        tag=ramp(r,3.89,3.63)*ramp(z,8.5,10.5)
        metal=mix(rgb('de8e2b'),rgb('ffd369'),ramp(r,1.75,2.43))
        metal=mix(metal,rgb('ffdf83'),.75*ramp(r,2.11,1.35))
        c=mix(c,metal,np.maximum(tag,buckle.astype('f')))
        g[(tag>.32)|buckle]=.73
    elif key.startswith('Arm'):
        border=17.7+.133*(a-21)-.13*(z-4)
        white=ramp(y+noise,border+.45,border-.34)
        c=mix(c,cream,white)
    elif key.startswith('Leg'):
        c=mix(c,rgb('f4a02a'),.23*ramp(z,2,12))
        c=mix(c,rgb('ffecca'),ramp(y+noise,2.7,2.02)*ramp(z,6.24,12.7)*.31)
    c+=noise[:,None]*np.array([.013,.024,.033],'f')
    return arr(sat(c)),g
KEYS=['Head','Body','ArmL','ArmR','LegL','LegR']
def load(key):
    with np.load('work/'+key+'.npz') as d:
        v,f,n=d['v'],d['f'],d['n']
    c,g=paint(key,v,n)
    return v,f,n,c,g
if __name__=='__main__':
    model=[load(k) for k in KEYS]
    dll=sys.argv[1] if len(sys.argv)>1 else 'clay'
    imgs=[render(model,w=444,h=642,scale=7.44,view=(4,a,0),ss=2,dll=dll) for a in (0,-35,90,140,180,-65)]
    sheet(imgs,3,'#edeaea').save('check/coat.png')
    render(model,'check/close.png',w=810,h=840,scale=18.8,center=(0,60),view=(1,0,0),ss=2,dll=dll)



