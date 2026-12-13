"""Measure drainage correction placement and render actual pregrade/final relief."""
import os
from pathlib import Path
import numpy as np
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import load_json
HERE=Path(__file__).resolve().parent

def main(args):
    from PIL import Image, ImageDraw
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    report=load_json(HERE/'finish_r2/out/FINISHED.json')
    with np.load(store/report['restart']) as f:
        p=f['coords'];z=f['height'];wet=f['wet'];signed=f['signed'];stamp=f['source_stamp']
        h,w=map(int,f['subdivision']);step=f['step']
    raw=np.empty_like(z)
    for record in map(load_json,HERE.glob('build_r*/out/BUILT.json')):
        with np.load(store/record['restart']) as f:raw[f['index']]=f['height']
    delta=z-raw;delta[wet]=0.
    order=np.argsort(delta.max(axis=(1,2)))[::-1]
    pick=[('summit',report['summit_index'][0]),('largest-fill',int(order[0]))]
    far=next(int(k) for k in order if np.linalg.norm((p[k]-p[order[0]])*step)>20.)
    pick.append(('separate-fill',far))
    lookup={tuple(q):k for k,q in enumerate(p)}
    previews=[]
    for name,k in pick:
        center=p[k];radius=np.array([7,12]);top=center-radius
        size=(2*radius+1)*[h,w]
        old=np.full(size,np.nan);new=old.copy();sea=np.zeros(size,bool)
        for q,index in lookup.items():
            rel=np.array(q)-top
            if np.all(rel>=0) and np.all(rel<2*radius+1):
                a,b=rel*[h,w];sl=np.s_[a:a+h,b:b+w]
                old[sl]=raw[index];new[sl]=z[index];sea[sl]=wet[index]
        canvas=Image.new('RGB',(size[1]*2,size[0]+30),'white')
        for n,image in enumerate((old,new)):
            finite=np.isfinite(image)
            filled=np.nan_to_num(image)
            gy,gx=np.gradient(filled,step[0]*1000/h,step[1]*1000/w)
            light=np.clip((.7071+.5*(gx-gy))/np.sqrt(1+gx*gx+gy*gy),.1,1.)
            rgb=np.clip(np.array([166,176,140])*(.3+light[...,None]),0,255).astype('uint8')
            rgb[~finite]=[240,239,231];rgb[sea]=[70,140,172]
            canvas.paste(Image.fromarray(rgb),(n*size[1],30))
        ImageDraw.Draw(canvas).text((5,5),f'{name} {center.tolist()}  original left / draining candidate right  1x relief',fill='black')
        file=args.out/(name+'.png');canvas.save(file);previews.append(file.name)
    rows=[]
    for label,mask in [('signed',signed),('stamp',stamp),('other',~(signed|stamp))]:
        values=delta[mask & ~wet[:,h//2,w//2]]
        rows.append(dict(region=label,percentiles_m=np.percentile(values,[50,90,99,100]).tolist(),
            over_1m=int((values>1).sum()),over_10m=int((values>10).sum())))
    write(args.out/'FILL.json',dict(status='MEASURED',regions=rows,previews=previews,
        largest_native=[dict(yx=p[k].tolist(),fill_m=float(delta[k].max())) for k in order[:15]]))
if __name__=='__main__':dispatch(main)
