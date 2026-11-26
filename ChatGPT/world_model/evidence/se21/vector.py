"""Screen drawn PDF subpaths on the Land Outlines layer for the native island shape."""
from pathlib import Path
import argparse
import json
import sys
import traceback
parser=argparse.ArgumentParser()
for key in ('root','work','out'):
    parser.add_argument('--'+key,type=Path,required=True)
args=parser.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
sys.excepthook=lambda t,v,b: (args.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(t,v,b)),encoding='utf8')
from pypdf import PdfReader
from pypdf.generic import ContentStream
from PIL import Image,ImageDraw
import numpy as np
from scipy.ndimage import label,find_objects
ART=args.root/'Review/Cearoi reference images/Lishan and Palantine V2 flat hill extent.png'


def paths(stream,resources,reader,selected=False):
    stack=[]
    current=[]
    for args,op in ContentStream(stream,reader).operations:
        if op in (b'BMC',b'BDC'):
            stack.append(selected)
            if op==b'BDC' and args[0]=='/OC':
                prop=resources.get('/Properties',{}).get_object().get(args[1])
                if prop:
                    selected=str(prop.get_object().get('/Name',''))=='Land Outlines'
        elif op==b'EMC':
            selected=stack.pop()
        elif op==b'Do' and selected:
            obj=resources['/XObject'][args[0]].get_object()
            if obj.get('/Subtype')=='/Form':
                yield from paths(obj,obj.get('/Resources',resources).get_object(),reader,selected)
        elif selected:
            if op==b'm':
                if len(current)>4:
                    yield current
                current=[np.asarray(args,float)]
            elif op==b'l':
                current.append(np.asarray(args,float))
            elif op==b'c' and current:
                start=current[-1]
                a,b,end=np.asarray(args,float).reshape(3,2)
                for t in (.25,.5,.75,1):
                    current.append((1-t)**3*start+3*(1-t)**2*t*a+3*(1-t)*t*t*b+t**3*end)
            elif op in (b'h',b'S',b's',b'f',b'f*',b'B',b'n'):
                if len(current)>4:
                    yield current
                current=[]


def main(out):
    with Image.open(ART) as im:
        rgb=np.array(im.crop((5810,6420,6085,6650)).convert('RGB'),dtype=int)
    lab,_=label(rgb[:,:,2]-rgb[:,:,0]<=15,np.ones((3,3)))
    hit=lab[194,102]
    shape=lab[find_objects(lab)[hit-1]]==hit
    truth=np.array(Image.fromarray(shape).resize((96,96),Image.Resampling.NEAREST))
    scores=[]
    for p in sorted((Path.home()/'Pictures/Cëaroi').glob('Cëaroi - Detail Map*.ai')):
        rd=PdfReader(p)
        results=[]
        for page in rd.pages:
            for line in paths(page.get_contents(),page['/Resources'],rd):
                pts=np.array(line)
                box=np.ptp(pts,axis=0)
                if min(box)<=0:
                    continue
                xy=(pts-pts.min(axis=0))*95/box
                xy[:,1]=95-xy[:,1]
                image=Image.new('1',(96,96))
                ImageDraw.Draw(image).polygon([tuple(pt) for pt in xy],fill=1)
                test=np.array(image)
                results.append(float((test&truth).sum()/(test|truth).sum()))
        scores.append(dict(file=p.name,subpaths=len(results),top_north_up_iou=sorted(results,reverse=True)[:5]))
    (out/'VECTORS.json').write_text(json.dumps(scores,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    main(args.out)
