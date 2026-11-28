"""Produce disjoint north/south-facing coast extensions with bounded parallel district carving."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import os
from pathlib import Path
import traceback

import numpy as np
from world_model.obligations import declared
from world_model.safe_io import load_json
from survey import ROUND,WHOLE,save
from drain import repair
from landward import build


def fixtures():
    for north,h,w in ((True,117,83),(False,149,106)):
        base=np.broadcast_to(.6+np.arange(h)[:,None]*.003,(h,w)).copy()
        if not north:
            base=base[::-1].copy()
        z=base.copy()
        z[h//2-2:h//2+3,w//2-2:w//2+3]-=.016
        fixed=np.zeros((h,w),bool)
        fixed[:,[0,-1]]=True
        fixed[[0,1,-2,-1]]=True
        receive=np.zeros_like(fixed)
        receive[0 if north else -1]=True
        fitted,r=repair(z,fixed,receive,49.8,np.linspace(48.6,48.7,h),vertical=True)
        assert r['raises']>0 and np.array_equal(base[fixed],fitted[fixed]) and r['maximum_raise_m']<.017


def one(args):
    k,out=args
    box=k['owner_box']
    declared.require_inside('lp',box,root=Path(os.environ['CEAROI_ROOT']))
    key=k['id']
    tile=out/key
    tile.mkdir()
    for variation in range(3):
        try:
            build(k,tile,variation)
            return dict(key=key,area=load_json(tile/'BUILD.json')['area_km2'],samples=k['new_samples'])
        except ValueError as exc:
            if not (exc.args and isinstance(exc.args[0],tuple) and exc.args[0][0]=='shape'):
                raise
            remaining=exc.args[0][1:]
    return dict(key=key,samples=0,unqualified=remaining)


def groups(contacts):
    # Exercise both physical signs before dispatching the remainder.
    picked=[]
    for sign in ('N','S'):
        picked.append(next(c for c in contacts if c['source']['shore']==sign))
    batches=[picked]
    chunk=[]
    count=0
    for contact in contacts:
        if contact in picked:
            continue
        if chunk and count+contact['new_samples']>3_150_000:
            batches.append(chunk)
            chunk,count=[],0
        chunk.append(contact)
        count+=contact['new_samples']
    if chunk:
        batches.append(chunk)
    return batches


def main(out):
    declared.require_inside('lp',WHOLE,root=Path(os.environ['CEAROI_ROOT']))
    fixtures()
    plan=load_json(ROUND/'survey_r1/out/CONTACTS.json')
    chunks=groups(plan['contacts'])
    index=int(os.environ.get('LP_NS_COHORT',out.parent.name.split('_r')[-1]))-1
    pairs=[(row,out) for row in chunks[index]]
    with ProcessPoolExecutor(max_workers=min(3,len(pairs))) as pool:
        records=list(pool.map(one,pairs))
    save(out/'BATCH.json',dict(group=index+1,total_groups=len(chunks),ready=[v['key'] for v in records if v['samples']],
         holds=[r for r in records if not r['samples']],new_samples=sum(r['samples'] for r in records)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        main(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

