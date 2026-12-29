"""A local two-wing cursor animation. Each wing flaps about the thorax."""
import numpy as np
from PIL import Image, ImageDraw
from math import sin,cos,pi
def moth(step,side=112):
    S=4;N=112*S
    im=Image.new('RGBA',(N,N))
    f=step/14*2*pi
    ink='#123366'
    def path(s,p,lag=0):
        x,y=p
        r=(y-56)*.018
        lean=.61+.53*(.5-.5*cos(f+.25*r+lag))
        return ((56+s*x*cos(lean-.49+.57*(.5-.5*cos(f-.11*r)))+2.48*sin((y-56)*.034))*S,
                (y-.104*x*(1-cos(f+lag))+1.02*sin(f))*S)
    def line(s,points,col,w):
        ImageDraw.Draw(im).line([path(s,t) for t in points],col,max(1,round(w*S)),joint='curve')
    def bead(s,x,y,r,col):
        a,b=path(s,(x,y))
        ImageDraw.Draw(im).ellipse([a-r*S,b-r*S,a+r*S,b+r*S],col)
    def region(s,points,color1,color2):
        mask=Image.new('L',(N,N))
        ImageDraw.Draw(mask).polygon([path(s,t) for t in points],fill=255)
        from PIL.ImageColor import getrgb
        y=np.arange(N,dtype='f')/S
        q=np.maximum(0.,np.minimum(1,(y-min(t[1] for t in points))/(max(t[1] for t in points)-min(t[1] for t in points))))
        col=np.uint8((1-q[:,None])*getrgb(color1)+q[:,None]*getrgb(color2))
        im.paste(Image.fromarray(col[:,None,:]).resize((N,N)),(0,0),mask)
    for s in [-1,1]:
        for pts,cap,a,b in [
          ([(1,54),(27,44),(37,64),(39,75),(35,80),(32,80),(31,85),(26,87),(23,86),(18,96),(16,87),(10,84),(7,80),(4,72)],[(4,59),(27,51),(33,72),(29,74),(28,79),(22,80),(19,77),(16,80),(10,77)],'#35e5ff','#166fe7'),
          ([(1,58),(9,40),(21,27),(31,21),(42,17),(48,17),(49,21),(48,30),(45,40),(42,44),(41,50),(36,56),(30,60),(20,62),(4,60)],[(4,57),(13,40),(21,33),(33,26),(40,25),(37,41),(32,50),(28,55),(20,58)],'#2694ff','#51f0fb')]:
            line(s,pts+pts[:1],'#e9ffff',2.5)
            region(s,pts,ink,ink);region(s,cap,a,b)
        line(s,[(3,60),(17,67),(23,82)],'#20519c',1.45)
        line(s,[(4,59),(24,64),(34,74)],'#1c52a3',1.45)
        line(s,[(4,58),(17,47),(37,30)],'#20519c',1.41)
        line(s,[(15,48),(26,47),(38,43)],'#194284',1.52)
        line(s,[(25,47),(30,57)],'#1d469b',1.43)
        line(s,[(16,47),(20,33)],'#225ab2',1.29)
        for x,y,r in [(44,23,1.8),(42.3,31,1.7),(40,37.3,1.85),(37,45,1.6),(31,52,1.36),(32,76,1.81),(25,82,1.68),(17,82,1.7)]:
            bead(s,x,y,r,'#e4faff')
        line(s,[(0,45),(5,34),(11,29)],'#122441',1.95)
        bead(s,11,29,1.84,'#2562b2')
    line(1,[(0,48),(0,57),(0,70)],'#12284d',5.5)
    bead(1,0,46,4.2,'#13284a')
    line(1,[(0,52),(0,59)],'#568cff',1.69)
    return im.resize((side,side),Image.Resampling.LANCZOS)
if __name__=='__main__':
    frames=[moth(i,112) for i in range(14)]
    frames[0].save('check/next/wing.png')
    frames[5].save('check/next/wing5.png')


