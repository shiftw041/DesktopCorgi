"""Transparent sprite pack. One compressed, premultiplied rectangle per frame."""
from actions import FRAMES
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from scipy.signal import resample_poly
import json,zlib,struct,wave,io
import numpy as np
DST=Path('work/next')
TMP=Path('work/pet')
S=3
def bubble(water):
    im=Image.new('RGBA',(312*3,94*3));d=ImageDraw.Draw(im)
    def rect(x,y,w,h,r,fill):d.rounded_rectangle((x*3,y*3,(x+w)*3,(y+h)*3),3*r,fill=fill)
    rect(3,6,306,77,31,'#59290625')
    rect(3,2,306,77,31,'#fff9ec')
    d.polygon([(140*3,74*3),(172*3,74*3),(156*3,92*3)],fill='#fff9ec')
    rect(19,18,44,44,22,'#d5f1eb' if water else '#ffe3b4')
    if water:
        d.polygon([(41*3,24*3),(31*3,40*3),(51*3,40*3)],fill='#328b94')
        d.ellipse((30.5*3,33*3,51.5*3,54*3),fill='#328b94')
        d.arc((35*3,36*3,48*3,49*3),90,177,'#ecfdff',width=5)
    else:
        d.ellipse((31*3,30*3,51*3,50*3),fill='#cb6524')
        for angle in np.arange(8)*np.pi/4:
            c=np.cos(angle);s=np.sin(angle);d.line(((41+c*12.5)*3,(40+s*12.5)*3,(41+c*16)*3,(40+s*16)*3),'#cb6524',5)
    d.text((77*3,10*3),'陪我喝口水吧' if water else '起来伸个懒腰吧',font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',72),fill='#4a3023')
    d.text((78*3,43*3),'点这里，5 分钟后再提醒',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',51),fill='#81624f')
    return im.resize((312,94),Image.Resampling.LANCZOS)
def sprite(out,im,x,y):
    p=np.array(im.convert('RGBa'))[:,:,[2,1,0,3]].copy()
    # The GDI compositor consumes premultiplied BGRA. Keep the matte intact.
    assert np.all(p[:,:,:3]<=p[:,:,3:])
    p[:,1:]-=p[:,:-1]
    buf=zlib.compress(p.tobytes(),4)
    pos=out.tell();out.write(buf)
    return (pos,len(buf),int(x),int(y),im.width,im.height,zlib.crc32(buf))
def encode():
    offsets=[];names=[];groups=[]
    with (DST/'Nemo.art').open('wb') as out:
        out.write(b'NEMOPET3')
        for k,N in FRAMES.items():
            dr=(DST if k in ['look','nap','sleep','typing','tap','sit'] else TMP)/k
            meta=json.loads((dr/'index.json').read_text());assert meta['min_clearance']>1
            a,b=meta['root'];ratio=S/meta['scale']
            idx=len(offsets);mins=[]
            for i in range(N):
                with Image.open(dr/('%03d.png'%i)) as ori:
                    im=ori.resize((round(ori.width*ratio),round(ori.height*ratio)),Image.Resampling.LANCZOS)
                x,y,r,bot=im.getchannel('A').point(lambda z:255 if z>2 else 0).getbbox()
                x-=1;y-=1;r+=1;bot+=1
                ox=round(a*ratio)-x;oy=round(b*ratio)-y
                offsets.append(sprite(out,im.crop((x,y,r,bot)),ox,oy))
                mins.append((ox,oy,r-x-ox,bot-y-oy))
            groups.append((idx,N,*np.max(mins,axis=0).tolist()))
            names.append(k.upper())
            print(k,N,out.tell(),flush=True)
        for water in [0,1]:
            p=bubble(water)
            offsets.append(sprite(out,p,156,94))
            p.save('check/pet/alert%d.png'%water)
        from butterfly import moth
        for i in range(14):offsets.append(sprite(out,moth(i),56,50))
        voices=[]
        for i in (0,10,17,18):
            with wave.open('../CloverCorgi/assets/voice%02d.wav'%i,'rb') as src:
                rate=src.getframerate()
                s=np.frombuffer(src.readframes(src.getnframes()),'<i2').astype('f')
            pcm=np.clip(resample_poly(s,44100,rate)*.72,-32767,32767).astype('<i2')
            wav=io.BytesIO()
            with wave.open(wav,'wb') as fi:
                fi.setparams((1,2,44100,0,'NONE',''));fi.writeframes(pcm.tobytes())
            data=wav.getvalue()
            voices.append((out.tell(),len(data),zlib.crc32(data)))
            out.write(data)
        length=out.tell()
    def inline(items):return ',\n'.join('{'+','.join(str(i) for i in r)+'}' for r in items)
    info='constexpr int COLS=31, ROWS=13, CENTER_VIEW=201, BUTTERFLY_COUNT=14;\n'
    info+='enum Clip {'+','.join(names)+',NCLIP};\n'
    info+='struct Sprite { unsigned pos,bytes;int x,y,w,h;unsigned crc;};\n'
    info+='struct Action {int index,n,left,top,right,bottom;};\n'
    info+='struct Audio {unsigned pos,bytes,crc;};\n'
    info+='static constexpr unsigned FILESIZE='+str(length)+', BUBBLE='+str(len(offsets)-16)+';\n'
    info+='static constexpr Sprite frame[]={'+inline(offsets)+'};\n'
    info+='static constexpr Action scene[]={'+inline(groups)+'};\n'
    info+='static constexpr Audio sound[]={'+inline(voices)+'};\n'
    (TMP/'index.h').write_text(info,encoding='utf8')
    # Rendered head from the supplied print at its actual angle.
    p=Image.open('desktop/Nemo.png').crop((38,0,590,552))
    p.save(TMP/'pet.ico',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
if __name__=='__main__':encode()


