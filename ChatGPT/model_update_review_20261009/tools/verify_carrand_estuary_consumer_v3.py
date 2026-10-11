"""Exercise real combined terrain queries, exact held values and native coasts."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from carrand_saral_terrain_reader_v12 import SaralSystemTerrain
from carrand_saral_terrain_reader_v11 import SaralSystemTerrain as PriorTerrain
PROFILE=PKG/'profiles/carrand_estuary_consumer_full_v1.json'


def worker(report):
    p=load_json(PROFILE)
    for ref in p['inputs'].values():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256']
    assert load_json(ROOT/p['inputs']['measured_pilot']['path'])['passed']
    model=SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);a=model.estuary.data
    ee,nn=np.meshgrid(a['east_km'],a['north_km']);y,x=model.base.falls._native(ee,nn)
    indices=np.arange(ee.size)[::p['stride']]
    output={k:[] for k in ('index','kind','feature_id','bed_m','water_m','estuary_applied')}
    preserved=True;dry=True;replay=True;separate=True;reference=True;claims=0;untouched=0
    for start in range(0,len(indices),2048):
        ix=indices[start:start+2048];yy=y.ravel()[ix];xx=x.ravel()[ix]
        before=PriorTerrain.sample_native(model,yy,xx);after=model.sample_native(yy,xx);est=model.estuary.sample_native(yy,xx)
        used=after['estuary_applied'];claims+=int(used.sum());untouched+=int((~used).sum())
        for key in before:preserved&=np.array_equal(before[key][~used],after[key][~used],equal_nan=True)
        preserved&=not np.any(used&(before['kind']!=0))
        dry&=not np.any(used&~est['native_wet'])
        replay&=np.array_equal(after['solid_m'][used],a['bed_m'].ravel()[ix[used]])
        separate&=np.all(after['feature_id'][used]==7)
        reference&=np.all(after['water_m'][used]==0) and after['water_is_mean_sea_reference'][used].all() and not after['water_is_mean_sea_reference'][~used].any()
        for key,value in [('index',ix),('kind',after['kind']),('feature_id',after['feature_id']),('bed_m',after['solid_m']),('water_m',after['water_m']),('estuary_applied',used)]:output[key].append(value)
    # Classify every earlier uncovered upstream point with the actual full
    # reader; do not mistake a Falls-only coverage diagnostic for full support.
    missing=a['unsupported_water'];my,mx=y[missing],x[missing]
    q=model.sample_native(my,mx)
    checks=dict(original_query_fields_unchanged_outside_new_estuary=preserved,all_claims_original_native_water=dry,authored_grid_beds_exact=replay,estuary_feature_id_separate=separate,five_upstream_points_not_claimed=not q['estuary_applied'].any(),mean_sea_only_reference=reference)
    checks={k:bool(v) for k,v in checks.items()}
    dest=report.parent/'CARRAND_ESTUARY_CONSUMER_QUERIES_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**{k:np.concatenate(v) for k,v in output.items()})
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),measurements=dict(queried=len(indices),new_estuary_samples=claims,untouched_samples=untouched),upstream_edge_points=dict(east_km=ee[missing].tolist(),north_km=nn[missing].tolist(),native_y=my.tolist(),native_x=mx.tolist(),kind=q['kind'].tolist(),feature_id=q['feature_id'].tolist(),bed_m=[float(z) if np.isfinite(z) else None for z in q['solid_m']]),scope='Actual combined reader and native coastline, with coarse-node replay. Fine island exhaustive coverage and subcell interface continuity require separate checks; water zero is a design datum, not a hydraulic solution.'))


if __name__=='__main__':
    local=Path(__file__).parent
    extras=tuple(sorted(set([*local.glob('carrand_*reader*.py'),*local.glob('saral_*reader*.py'),local/'saral_continuous_terrain_v2.py',local/'saral_wet_network_v2.py',local/'saral_mapped_relief_v1.py',local/'saral_bank_preview_v2.py',local/'saral_branch_banks_v1.py',local/'build_saral_valley_context_v1.py'])))
    import ast
    seen=set(extras);queue=[Path(__file__),*extras]
    while queue:
        source=queue.pop()
        for node in ast.walk(ast.parse(source.read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
