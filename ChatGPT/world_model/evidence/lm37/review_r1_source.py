"""Native, unexaggerated comparison of the local spill correction."""
import hashlib
import os
import tempfile
from pathlib import Path
import numpy as np
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
def main(args):
    from PIL import Image,ImageDraw
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    old_report=load_json(HERE/'finish_r2/out/FINISHED.json');new_report=load_json(HERE/'spill_r1/out/CANDIDATE.json')
    with np.load(store/old_report['restart']) as f:
        p=f['coords'];old=f['height'];wet=f['wet'];h,w=map(int,f['subdivision']);step=f['step'];stamp=f['source_stamp']
    with np.load(store/new_report['restart']) as f:
        np.testing.assert_array_equal(p,f['coords']);new=f['height'];np.testing.assert_array_equal(wet,f['wet'])
    assert np.all(new<=old+1.e-8)
    lookup={tuple(q):i for i,q in enumerate(p)}
    change=old-new
    peak=old_report['summit_index'][0]
    worst=int(change.max(axis=(1,2)).argmax())
    outer=np.where(~stamp,change.max(axis=(1,2)),-1.)
    points=[('summit',peak),('old-mountain-pond',lookup[(1584,2433)]),('largest-change',worst),('ordinary-ground',int(outer.argmax()))]
    prefix=f'terrain/lone-mountain/review/16-25-spill-{new_report["key"]}/'
    files={};frames=[]
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        temp=Path(folder)
        for name,k in points:
            center=p[k];radius=np.array([7,12]);top=center-radius;size=(2*radius+1)*[h,w]
            before=np.full(size,np.nan);after=before.copy();sea=np.zeros(size,bool)
            for q,index in lookup.items():
                rel=np.array(q)-top
                if np.all(rel>=0) and np.all(rel<2*radius+1):
                    a,b=rel*[h,w];sl=np.s_[a:a+h,b:b+w]
                    before[sl]=old[index];after[sl]=new[index];sea[sl]=wet[index]
            canvas=Image.new('RGB',(int(size[1]*2),int(size[0]+30)),'white')
            for n,surface in enumerate((before,after)):
                finite=np.isfinite(surface);height=np.nan_to_num(surface)
                gy,gx=np.gradient(height,step[0]*1000/h,step[1]*1000/w)
                light=np.clip((.7071+.5*(gx-gy))/np.sqrt(1+gx*gx+gy*gy),.1,1.)
                rgb=np.clip(np.array([166,176,140])*(.3+light[...,None]),0,255).astype('uint8')
                rgb[~finite]=[240,239,231];rgb[sea]=[70,140,172]
                canvas.paste(Image.fromarray(rgb),(n*int(size[1]),30))
            ImageDraw.Draw(canvas).text((5,5),f'{name} {center.tolist()}  before / spill candidate  native samples, 1x relief',fill='black')
            path=temp/(name+'.png');canvas.save(path)
            files[prefix+path.name]=(path,file_identity(path))
            frames.append(dict(label=name,native=center.tolist(),image=prefix+path.name))
        receipt=publish(store,'16-25-spill-review-'+new_report['key'],files,
            dict(before=old_report['identity'],candidate=new_report['identity'],native_scale=True),policy,temp)
        for name,(_,identity) in files.items():assert file_identity(store/name)==identity
    write(args.out/'REVIEW.json',dict(status='RENDERED_FOR_INSPECTION',release=receipt,frames=frames,
        unchanged_samples=int(np.count_nonzero(change==0)),lowered_over_1m=int(np.count_nonzero(change>1.)),
        maximum_lowering_m=float(change.max())))
if __name__=='__main__':dispatch(main)
