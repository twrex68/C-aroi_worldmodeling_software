"""Run the proven floor-aware kernel on the freshly built source cores."""
from pathlib import Path
import hashlib
import sys
import numpy as np
import carrand_evolution_v2 as evolution
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
from world_model.completion import canonical_bytes
from world_model.checkpoint import CheckpointStore

PROFILE=PKG/'profiles/carrand_fresh_evolution_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for row in cfg['inputs'].values():evolution.read_bound(row)
    source=load_json(evolution.read_bound(cfg['inputs']['source_proof']))
    if not load_json(evolution.read_bound(cfg['inputs']['fresh_carry_verification']))['passed']:raise ValueError('Fresh source unverified')
    sys.path.insert(0,str(ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v3'))
    import cearoi_erosion_v8_carrand as engine
    rows=[];checks=[]
    for win in source['windows']:
        fields,original,own,args=evolution.fixture(cfg,win)
        floor=fields['carrand_minimum_land_height_m']
        if not np.array_equal(args['bed_floor'],floor.astype(float)):raise ValueError('Serialized floor differs from support')
        args['bed_floor']=floor.astype(float)
        start=fields['z_start'].astype(float);pits=engine.local_minima(start,False).astype(bool)&~args['outlets']
        z,diagnostics,run=evolution.evolve(engine,start,pits,[],args,cfg['numerics']['steps'])
        sig=hashlib.sha256(canonical_bytes(dict(inputs=cfg['inputs'],numerics=cfg['numerics'],window=win['id'],bbox=win['bbox']))).hexdigest()
        journal=CheckpointStore(report.parent/win['id'],sig,max_blob_bytes=1024*1024,max_entries=8)
        entry=journal.commit(evolution.encode_state(z,pits,diagnostics),dict(window=win['id'],native_bbox=win['bbox'],done=len(diagnostics),source_state='fresh-C26-core-with-approved-individual-source-carry',dtype='float64',scope='fixed-step native erosion kernel'))
        wet=fields['carrand_selected_water'];shore=np.isfinite(floor)
        metrics=dict(id=win['id'],bbox=win['bbox'],signature=sig,checkpoint=entry,evolving_cells=int(own.sum()),changed_cells=int(np.count_nonzero(z!=start)),max_change_m=float(np.abs(z-start).max()),
                     min_shore_margin_m=float(np.min(z[shore]-floor[shore],initial=np.inf)),incision_limited_cells=sum(d['incision_limited_cells'] for d in diagnostics),
                     diffusion_volume_residual_m_km2=max(abs(d['diffusion_volume_residual_m_km2']) for d in diagnostics),
                     max_sediment_balance_error=max(abs(d['balance_err']) for d in diagnostics),compiled=run['compiled'])
        checks.extend([dict(check=win['id']+'_finite_and_active',passed=bool(np.isfinite(z).all() and (np.any(z[own]!=start[own]) if own.any() else np.array_equal(z,start)))),
                       dict(check=win['id']+'_held_and_water_exact',passed=np.array_equal(z[~own],start[~own]) and np.array_equal(z[wet],start[wet])),
                       dict(check=win['id']+'_shore_floor',passed=metrics['min_shore_margin_m']>=-.002),
                       dict(check=win['id']+'_volume_balance',passed=metrics['diffusion_volume_residual_m_km2']<1e-5 and metrics['max_sediment_balance_error']==0)])
        rows.append(metrics)
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,windows=rows,inputs=cfg['inputs'],numerics=cfg['numerics'],
                              scope='Six actual floor-aware erosion steps on certified fresh 80x80 C26 cores. Dry-shore floors consumed from serialized source fields. Existing kernel recovery proof retained; no new full-stage recovery or convergence claim.',
                              fresh_source_cores=True,full_stage_execution=False,terrain_adopted=False))


if __name__=='__main__':
    cfg=load_json(PROFILE)
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(evolution.__file__),*[ROOT/r['path'] for r in cfg['inputs'].values() if r['path'].endswith('.py')])))
