"""Validate the installed or packaged Codex atlas. Run with Python and Pillow."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image
if not __debug__:raise SystemExit('Validation needs Python assertions enabled.')
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'nemo'
d=json.loads((p/'pet.json').read_text(encoding='utf-8'))
assert d['id']==p.name=='nemo' and d['displayName']=='尼莫' and d['spritesheetPath']=='spritesheet.webp'
im=Image.open(p/d['spritesheetPath'])
assert im.size==(1536,1872) and im.mode=='RGBA' and not getattr(im,'is_animated',False)
n=empty=0;low=500
for r,frames in enumerate([6,8,8,4,5,8,6,6,6]):
    seen=set()
    for i in range(8):
        a=im.crop((192*i,r*208,192*i+192,208*r+208))
        box=a.getchannel('A').getbbox()
        if i>=frames:assert box is None;empty+=1;continue
        x,y,X,Y=box
        low=min(low,x,y,192-X,208-Y)
        assert low>=6 and Y-y>124 and X-x>75,(r,i,box)
        if r==2:
            assert a.convert("RGBa").tobytes()==im.crop((i*192,208,i*192+192,416)).transpose(Image.Transpose.FLIP_LEFT_RIGHT).convert("RGBa").tobytes()
        seen.add(hashlib.sha256(a.tobytes()).hexdigest());n+=1
    assert len(seen)==frames,(r,len(seen),frames)
print('Valid',n,'animated cells,',empty,'empty cells, min inset',low,'px')


