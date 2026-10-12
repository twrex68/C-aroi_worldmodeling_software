"""Certify base-rise donors against raw eligibility beyond both source domains.

Unknown cells remain possible donors unless original class/lake/protection rules
prove they cannot ever supply this pass. No unknown elevation is synthesized.
"""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from inspect_carrand_source_support_v1 import member_crops
from survey_carrand_relief_v1 import read_crop

PROFILE=PKG/'profiles/carrand_contact_base_support_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','fields','provinces')}
    assert docs['support']['passed'] and docs['fields']['passed']
    wins=docs['fields']['domains'];pad=64;boxes=[[b[0]-pad,b[1]+pad,b[2]-pad,b[3]+pad] for b in (r['bbox'] for r in wins)]
    classes=member_crops(paths['partition'],'cls',boxes);lakes=member_crops(paths['partition'],'lake_id',boxes);bits=member_crops(paths['aux'],'protect',boxes)
    dy=docs['provinces']['dy_km'];dx=docs['provinces']['dx_km'];rad=int(4*5/((dy+dx)/2)+.5)
    checks={};rows=[]
    for win,box,cls,lid,prot in zip(wins,boxes,classes,lakes,bits):
        shape=cls.shape;known=np.zeros(shape,bool);src=np.zeros(shape,bool);ceil=np.zeros(shape,np.float32)
        water=np.isin(cls,(0,1,2))|(lid>0)
        held=((prot&np.uint8(0xbf))>0)|np.isin(cls,(0,1,2,3))|(lid>0)
        possible=(~held&np.isin(cls,(6,8,9,11,12)))|((cls==7)&~water)
        overlap_exact=True
        for other in wins:
            b=other['bbox'];ov=[max(box[0],b[0]),min(box[1],b[1]),max(box[2],b[2]),min(box[3],b[3])]
            if ov[0]>=ov[1] or ov[2]>=ov[3]:continue
            raw=arrays(next(r for r in docs['support']['domains'] if r['id']==other['id'])['payload']);f=arrays(other['payload'])
            dst=(slice(ov[0]-box[0],ov[1]-box[0]),slice(ov[2]-box[2],ov[3]-box[2]))
            sl=(slice(ov[0]-b[0],ov[1]-b[0]),slice(ov[2]-b[2],ov[3]-b[2]))
            value=(f['upl_type'][sl]>0)&~np.isin(raw['cls'][sl],(0,1,2,4,5))&(raw['lake_id'][sl]==0)
            seen=known[dst];overlap_exact &= np.array_equal(src[dst][seen],value[seen]) and np.array_equal(ceil[dst][seen],f['ceiling'][sl][seen])
            assert np.array_equal(cls[dst],raw['cls'][sl]) and np.array_equal(lid[dst],raw['lake_id'][sl])
            src[dst]=value;ceil[dst]=f['ceiling'][sl];known[dst]=True
        name=win['id'];checks[name+'_saved_overlap_exact']=bool(overlap_exact)
        checks[name+'_eligibility_upper_bound_covers_all_known_sources']=not bool((src&~possible).any())
        unknown=possible&~known;distance,(yy,xx)=ndi.distance_transform_edt(~src,sampling=(dy,dx),return_indices=True)
        y,x=np.indices(shape);omitted=np.minimum.reduce(((y+1)*dy,(shape[0]-y)*dy,(x+1)*dx,(shape[1]-x)*dx))
        if unknown.any():omitted=np.minimum(omitted,ndi.distance_transform_edt(~unknown,sampling=(dy,dx)))
        core=np.zeros(shape,bool);core[pad+23:shape[0]-pad-23,pad+23:shape[1]-pad-23]=True
        stamp=np.isin(cls,(4,5));targets=core&stamp&(distance<=10.)
        needed=ndi.maximum_filter(targets.astype(np.uint8),size=2*rad+1)>0
        bad=needed&(distance>=omitted)
        checks[name+'_classification_certified']=bool(np.all(omitted[core&stamp]>10.))
        checks[name+'_all_required_donors_certified']=not bool(bad.any())
        reference=read_crop(paths['reference'],box)
        row=dict(id=name,bbox=box,input_bbox=win['bbox'],extra_halo_native_cells=pad,known_cells=int(known.sum()),
            possible_unknown_donors=int(unknown.sum()),raw_excluded_unknown_cells=int((~known&~possible).sum()),needed_cells=int(needed.sum()),
            uncertified_cells=int(bad.sum()),minimum_donor_margin_km=float((omitted-distance)[needed].min()) if needed.any() else None)
        if bad.any():
            by,bx=np.nonzero(bad);row['bad_bbox']=[int(by.min()+box[0]),int(by.max()+box[0]+1),int(bx.min()+box[2]),int(bx.max()+box[2]+1)]
        dest=report.parent/(name+'_base_support_v1.npz')
        with dest.open('xb') as f:np.savez_compressed(f,upland_source=src,unknown_source=unknown,ceiling=ceil,reference_m=reference,
            raw_possible_source=possible,known_source_fields=known,native_bbox=np.asarray(box,np.int32))
        row['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest));rows.append(row)
    control=report.parent/'CARRAND_CONTACT_BASE_SUPPORT_v1.json'
    passed=all(checks.values())
    write_new_json(control,dict(passed=passed,inputs=cfg['inputs'],checks=checks,domains=rows,
        scope='Expanded raw class/lake/protection eligibility and exact saved source donors. Unknown possible donors are excluded only by strict physical-distance certification; no missing height or upland field is invented.'))
    write_new_json(report,dict(passed=passed,checks=checks,control=dict(path=control.relative_to(ROOT).as_posix(),**file_identity(control))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
