"""Qualify resolved shore cells using their actual wet and dry geometry."""
import os
from pathlib import Path

import numpy as np
import rasterio

from branch import (APPROVED, CANDIDATES, HERE, MASTER, NO, STORE, WIDTHS, FineGeography,
    check_fit, declared, dispatch, load_json, retain, save, signed_profiles, verify_production_inputs)


def qualified(test, count):
    bed=np.asarray(test.get('former_gap_beds_m',[]))
    stage=np.asarray(test.get('former_gap_stages_m',[]))
    filled=(bed!=NO)&(((bed<0.)&(stage==0.))|((bed>0.)&(stage==NO)))
    return (len(bed)==count and filled.all() and test['missing_detail']==test['unsupported_wet']==0 and
        test['former_gap_to_open_sea']==int((stage==0.).sum()) and test['physical_face']==test['face_to_open_sea'])


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    original=load_json(HERE/'fit_r1/out/BUILT.json')
    assert original['registry']==declared.record()['registry_sha256']
    assert load_json(HERE/'fit_r1_owner.result.json')['accounting']['active_processes']==0
    pending=[h['branch'] for h in original['holds'] if h.get('tests') and h['tests'][0].get('former_gap_beds_m')]
    bounds=dict(CANDIDATES)
    for name in pending:
        declared.require_inside('lp',bounds[name],root=root)
    survey=HERE.parent/'fd40/survey_r1/out/SURVEY.json'
    previous=load_json(survey)
    plan=load_json(HERE.parent/'fa33/sites_r2/out/SITES.json')
    verify_production_inputs(plan)
    profile=signed_profiles()
    geo=FineGeography(root,profile)
    proof=dict(status='RUNNING',registry=original['registry'],queue=original['queue'],results=[],holds=[])
    out=args.out/'BUILT.json'
    with rasterio.open(STORE/MASTER) as master,rasterio.open(load_json(APPROVED)['terrain']) as accepted:
        for name in pending:
            screening=next((item for item in previous['sites'] if item['branch']==name),None)
            source_record=survey
            if screening is None:
                source_record=HERE/'fit_r1/out'/('SCREEN-'+name.split('_')[-1]+'.json')
                screening=load_json(source_record)
            source=next(item for item in plan['queue'] if item['tile']==screening['tile'])
            coords=np.asarray(screening['former_gap_cells'],dtype=int)
            trials,outputs=[],[]
            for width in WIDTHS:
                product,trial=check_fit(width,source,geo,master,accepted,profile,root,coords)
                if product is not None and qualified(trial,len(coords)):
                    trial.update(status='PASS',coastal_dry_recovered=len(coords)-trial['former_gap_to_open_sea'])
                trials.append(trial)
                outputs.append(product)
            if all(item['status']=='PASS' for item in trials):
                packet=retain(args,source,coords,trials,outputs,master.crs,original['registry'],source_record)
                proof['results'].append(dict(branch=name,release=packet['release'],receipt=packet['receipt'],
                    native_bounds=bounds[name],prior_neighbours=screening.get('ordinary_neighbours',[]),
                    recovered_gaps=len(coords),comparison=packet['comparison']))
            else:
                proof['holds'].append(dict(branch=name,tests=trials))
            save(out,proof)
    proof['status']='PASS' if proof['results'] else 'HOLD'
    save(out,proof)


if __name__=='__main__':
    dispatch(main)
