from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[3400,3600,5824,5312],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')

import hashlib
from scipy import ndimage as nd
from PIL import Image
E=D.parent;T=E/'tracks15'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checked(p,d):
    assert sha(p)==d,p
    return p



import gzip,struct
folder=R/'Review/Cearoi reference images/Current Authoritative'
sources=read(E/'axis78/maps_r1/out/sources.json')
pdn=next(folder.glob('*.pdn'))
blob=checked(pdn,sources[pdn.name]).read_bytes()
assert blob[:4]==b'PDN3'
w,h=16384,7696
pos=blob.index(b'\x1f\x8b\x08',7+int.from_bytes(blob[4:7],'little'))-13
assert blob[pos-1]==11
Image.MAX_IMAGE_PIXELS=w*h
info=[]
for layer in range(2):
    fmt,size=struct.unpack_from('>BI',blob,pos);pos+=5
    assert fmt==0 and size==262144
    raw=bytearray(w*h*4)
    count=(len(raw)+size-1)//size
    seen=set()
    for _ in range(count):
        i,num=struct.unpack_from('>II',blob,pos);pos+=8
        assert i<count and i not in seen
        seen.add(i)
        chunk=gzip.decompress(blob[pos:pos+num]);pos+=num
        assert len(chunk)==min(size,len(raw)-i*size)
        raw[i*size:i*size+len(chunk)]=chunk
    im=Image.frombytes('RGBA',(w,h),bytes(raw),'raw','BGRA')
    del raw
    fn=out/f'layer{layer}.png'
    im.save(fn,compress_level=2)
    assert hashlib.sha256(im.tobytes()).digest()==hashlib.sha256(Image.open(fn).tobytes()).digest()
    info.append(dict(file=fn.name,sha=sha(fn),alpha=im.getextrema()[3],chunks=count,colors=im.getpixel((7250,2050))))
    del im
    save('layers.json',info)
assert pos==len(blob)
