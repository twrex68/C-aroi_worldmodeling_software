"""Complete native enclosed-gap classification over the whole Carrand area."""
from pathlib import Path
import numpy as np
import build_carrand_enclosed_holes_v1 as holes
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_area_holes_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    g=load_json(paths['provinces']);prior=load_json(paths['holes']);box=cfg['native_bbox']
    s=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id'),'protect':(paths['aux'],'protect')})
    stat,labels,accepted=holes.scan(s,[box],g['dy_km']*g['dx_km'],1000.,rows=97)
    checks=[dict(check='complete_global_hole_components_exact',passed=stat['components']==prior['components']),dict(check='complete_global_hole_acceptance_exact',passed=stat['accepted_labels']==prior['accepted_labels'])]
    for win in prior['windows']:
        b=win['bbox'];sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]));old=families.payload(win)
        checks.append(dict(check=win['id']+'_hole_replay',passed=np.array_equal(labels[0][sl],old['source_hole_component']) and np.array_equal(accepted[0][sl],old['hole_enclosed'])))
    p=report.with_name('CARRAND_AREA_HOLES_v1.npz')
    with p.open('xb') as f:np.savez_compressed(f,source_hole_component=labels[0],hole_enclosed=accepted[0],native_bbox=np.asarray(box,np.int32))
    for k,pth in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(pth)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_AREA_HOLES_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],bbox=box,checks=checks,**stat,area_enclosed_cells=int(accepted[0].sum()),payload=dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p)),fresh_stage_c_complete=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,holes=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(holes.__file__),Path(context.__file__),Path(families.__file__))))
