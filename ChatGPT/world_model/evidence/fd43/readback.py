"""Verify every retained 50 m pair and measure the adjoining o716 face."""
import os
from pathlib import Path
import sys

import numpy as np
import rasterio
from rasterio.windows import Window

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'fd40'))
from verify_face import (District, FRAME, NATIVE, NO, STORE, NativeTransform, declared, dispatch,
    file_identity, load_json, read_one, save, signed_profiles)


def neighbour(candidate, construction, queue):
    if candidate['branch']!='LP_branch_o716':
        return None
    checked=next(row for row in queue['completed'] if row['branch']=='LP_branch_o1598')
    manifest=load_json(STORE/checked['release'])
    assert file_identity(STORE/checked['terrain'])==checked['identity']==manifest['files'][checked['terrain']]
    reports={}
    with rasterio.open(STORE/checked['terrain']) as old:
        for width,files in construction['files'].items():
            with rasterio.open(STORE/files['terrain']) as src:
                start=max(src.bounds.left,old.bounds.left)
                end=min(src.bounds.right,old.bounds.right)
                assert src.bounds.top==old.bounds.bottom and end>start
                n=int((end-start)/50.)
                iy=int((start-src.bounds.left)/50.)
                ix=int((start-old.bounds.left)/50.)
                a=src.read(window=Window(iy,0,n,1))[:,0]
                b=old.read(window=Window(ix,old.height-1,n,1))[:,0]
                compare=(a[0]!=NO)&(b[0]!=NO)
                delta=np.abs(a[0,compare]-b[0,compare])
                reports[width]=dict(face_cells=n,comparable=int(compare.sum()),
                    stage_class_disagreements=int(((a[1,compare]==0.)^(b[1,compare]==0.)).sum()),
                    p95_height_step_m=float(np.percentile(delta,95)) if len(delta) else None,
                    maximum_height_step_m=float(delta.max()) if len(delta) else None)
    return dict(ordinary_neighbour=checked['terrain'],contact=reports)


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    found=load_json(HERE/'fit_r1/out/BUILT.json')
    assert found['status']=='PASS' and found['registry']==declared.record()['registry_sha256']
    latest=HERE/'fit_r2/out/BUILT.json'
    if latest.is_file():
        obtained=load_json(latest)
        assert obtained['registry']==found['registry'] and obtained['queue']==found['queue']
        completed={item['branch'] for item in obtained['results']}
        found['results']+=obtained['results']
        found['holds']=[item for item in found['holds'] if item['branch'] not in completed]+obtained['holds']
    for item in found['results']:
        declared.require_inside('lp',item['native_bounds'],root=root)
    plan=load_json(HERE.parent/'fa33/sites_r2/out/SITES.json')
    queue=load_json(STORE/found['queue'])
    tf=NativeTransform.from_json(root/FRAME)
    profiles=signed_profiles()
    with np.load(root/NATIVE) as native:
        district=District(root,tf,native['cls'],native['lake_id'])
    results=[]
    for item in found['results']:
        manifest=load_json(STORE/item['release'])
        assert file_identity(STORE/item['receipt'])==manifest['files'][item['receipt']]
        record=load_json(STORE/item['receipt'])
        measured=read_one(dict(**record,release=item['release']),root,plan,tf,profiles,district)
        anchor=neighbour(item,record,queue)
        if anchor:
            measured['existing_seam']=anchor
        for check in measured['checks'].values():
            beds=check.pop('recovered_core_gap_beds_m')
            levels=check.pop('recovered_core_gap_stages_m')
            assert len(beds)==len(levels)==item['recovered_gaps']
            wet=[z for z,stage in zip(beds,levels,strict=True) if stage==0.]
            dry=[z for z,stage in zip(beds,levels,strict=True) if stage==NO]
            assert len(wet)+len(dry)==len(beds) and all(z<0. for z in wet) and all(z>0. for z in dry)
            check.update(restored_count=len(beds),restored_marine_count=len(wet),restored_dry_count=len(dry),
                restored_bed_range_m=[min(wet),max(wet)] if wet else None,restored_stage_m=0. if wet else None)
        results.append(measured)
        save(args.out/'VERIFIED.json',dict(status='RUNNING',results=results))
    save(args.out/'VERIFIED.json',dict(status='PASS',results=results,builder_holds=found['holds']))


if __name__=='__main__':
    dispatch(main)
