"""Diagnose actual prepared class differences without altering terrain."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from export_carrand_fit_fields_v2 import native_source
from survey_carrand_postfit_context_v4 import explicit_islands


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    membership=load_json(bound(cfg['inputs']['membership']))
    with np.load(bound(cfg['inputs']['global_partition']),allow_pickle=False) as f:baseline=f['cls']
    current=baseline.copy();covered=np.zeros(baseline.shape,bool);islands=np.zeros(baseline.shape,bool)
    rows=[];conflicts=[]
    for row in membership['regions']:
        prep=load_json(bound(row['preparation']));doc=load_json(bound(row['source']));b=prep['native_bbox']
        sl=(slice(*b[:2]),slice(*b[2:]));src=native_source(doc,b,('cls',))['cls'];island=explicit_islands(doc,b)
        conflict=covered[sl]&(current[sl]!=src)
        if conflict.any():
            y,x=np.nonzero(conflict);conflicts.append(dict(region=row['initial_region'],cells=int(conflict.sum()),
                sample_native_index=((y[:20]+b[0])*8192+x[:20]+b[2]).tolist()))
        covered[sl]=True;current[sl]=src;islands[sl]|=island
        diff=src!=baseline[sl]
        pairs=np.column_stack((baseline[sl][diff],src[diff]))
        unique,counts=np.unique(pairs,axis=0,return_counts=True)
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            owned=f['owned'];prot=f['driver_protect']
        r=dict(region=row['initial_region'],source=row['source'],bbox=b,changed_cells=int(diff.sum()),
            owned_changed_cells=int((diff&owned).sum()),explicit_island_changes=int((diff&island).sum()),
            protected_changed_cells=int((diff&prot).sum()),
            pairs=[dict(legacy=int(pair[0]),prepared=int(pair[1]),cells=int(count)) for pair,count in zip(unique,counts)])
        rows.append(r);print(r,flush=True)
    ids=np.flatnonzero(current!=baseline)
    payload=report.parent/'CARRAND_POSTFIT_CLASS_DIAGNOSTIC_v1.npz'
    with payload.open('xb') as stream:np.savez_compressed(stream,native_index=ids,legacy_class=baseline.ravel()[ids],
        prepared_class=current.ravel()[ids],explicit_island=islands.ravel()[ids])
    dest=report.parent/'CARRAND_POSTFIT_CLASS_DIAGNOSTIC_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],regions=rows,overlap_conflicts=conflicts,
        unique_changed_cells=len(ids),payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        scope='Read-only class inventory. Records mismatches and overlap conflicts explicitly; does not approve a class change or establish post-fit equivalence.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
