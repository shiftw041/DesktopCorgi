from look import *
def read():
    v,f=frame(30)
    for _ in range(3):
        t=v[v[:,1]<.77]; t=t[(abs(t[:,0])<16)&(abs(t[:,0])>8)&(abs(t[:,2]-22)<4)]
        slope=np.linalg.lstsq(np.c_[t[:,0],t[:,2],np.ones(len(t))],t[:,1],rcond=None)[0]
        v=framed(v,(np.rad2deg(slope[1]),0,-np.rad2deg(slope[0])))
        v[:,1]-=v[:,1].min()
    v[:,2]-=16
    return v,f
def panel(v,axis,where,width=440,height=340,cols=3,sc=7,at=(0,0),tick=5,name='slices',margin=.27):
    out=Image.new('RGB',(width*cols,height*((len(where)+cols-1)//cols)),'white')
    for k,t in enumerate(where):
        im=Image.new('RGB',(width,height),'white');d=ImageDraw.Draw(im)
        a,b=[u for u in (0,1,2) if u!=axis]
        if axis==0:a,b=b,a
        for j in range(-50,90,tick):
            x=round(width*.5+(j-at[0])*sc);y=round(height*.5-(j-at[1])*sc)
            d.line((x,0,x,height),'#e1eaf9');d.line((0,y,width,y),'#e1eaf9')
            d.text((x,4),str(j),'#5480d0');d.text((0,y),str(j),'#5480d0')
        for p in v[abs(v[:,axis]-t)<margin]:
            x=round(width*.5+(p[a]-at[0])*sc);y=round(height*.5-(p[b]-at[1])*sc)
            d.ellipse((x-1,y-1,x+1,y+1),fill='#232327')
        d.text((19,19),'xyz'[axis]+'='+str(t),'red')
        out.paste(im,((k%cols)*width,(k//cols)*height))
    out.save('check/'+name+'.png')
if __name__=='__main__':
    v,f=read()
    print(v.min(0),v.max(0))
    for i in [0,1,2]:print(i,v[v[:,i].argmax()],v[v[:,i].argmin()])
    panel(v,1,[3,7,11,15,19,24,29,35,40,43,47,52],height=288)
    panel(v,0,[0,3,7,11,14,17],width=420,height=500,sc=9,at=(4,56),name='zx')
    panel(v,1,[55,58,60,62,67,71,73,75,77],width=380,sc=8,name='head')
    np.savez('work/center.npz',v=v,f=f)

