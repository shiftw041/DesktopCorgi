"""Decode the off-screen snapshots emitted by the Win32 application."""
import struct
from pathlib import Path
from PIL import Image
p=Path('check/pet')
for file in p.glob('*.raw'):
    b=file.read_bytes();w,h=struct.unpack('<ii',b[:8])
    if w*h*4+8==len(b):
        im=Image.frombytes('RGBA',(w,h),b[8:],'raw','BGRa')
        im.save(file.with_suffix('.png'))

