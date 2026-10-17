"""Measure finite support, whole local stamps and nearest donor sufficiency."""
import gc
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_growth_spatial_measure_v1 import measure
def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))
def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));proof=load_json(bound(cfg['inputs']['expanded_verified']));plan=load_json(bound(cfg['inputs']['support_plan']))
    assert candidate['passed'] and proof['passed'] and proof['inputs']['candidate']==cfg['inputs']['candidate']
    by_id={r['initial_region']:r for r in plan['regions']};rows=[];unresolved=[];checks={};size=0
    for row in candidate['regions']:
        label=row['initial_region'];src=load_json(bound(row['control']));b=row['native_bbox'];cb=by_id[label]['native_bbox']
        with np.load(bound(row['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
        assert a['native_bbox'].tolist()==b and int(a['candidate_growth_own'].sum())==row['counts']['post_saddle_candidate_cells']
        sl=(slice(cb[0]-b[0],cb[1]-b[0]),slice(cb[2]-b[2],cb[3]-b[2]));assert a['candidate_growth_own'][sl].sum()==a['candidate_growth_own'].sum()
        m=measure(cfg,report,label,a,b,cb);geometry=ref(m.pop('geometry'));size+=geometry['bytes'];assert size<230*1048576
        failed=[k for k,v in {**m['checks'],**m['preparation_context_checks']}.items() if not v]
        dest=report.parent/('CARRAND_GROWTH_SPATIAL_REGION_%03d_v1.json'%label)
        write_new_json(dest,dict(passed=True,measurement_complete=True,initial_region=label,native_bbox=b,core_bbox=cb,payload=row['payload'],geometry=geometry,source=row['control'],**m,failed_preparation_checks=failed,local_spatial_checks_complete=not failed,global_class_density_equivalence_independently_proven=False,whole_group_operands_verified=False,noise_operands_complete=False,full_driver_prepared=False))
        rows.append(dict(initial_region=label,control=ref(dest),payload=row['payload'],geometry=geometry,owned_cells=int(a['candidate_growth_own'].sum()),context_cells=a['candidate_growth_own'].size,native_bbox=b,core_bbox=cb))
        if failed:unresolved.append(dict(initial_region=label,failed_checks=failed,missing_water_cells=m['missing_water_donor_cells'],missing_clock_cells=m['missing_clock_donor_cells']))
        checks['region_%03d_verified_candidate_registration'%label]=True;del a;gc.collect()
    assert len(rows)==52 and sum(r['owned_cells'] for r in rows)==1377734
    dest=report.parent/'CARRAND_GROWTH_SPATIAL_MEASUREMENTS_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],regions=rows,unresolved_preparation_contexts=unresolved,geometry_bytes=size,all_local_spatial_gates_passed=not unresolved,global_class_density_equivalence_independently_proven=False,whole_group_operands_verified=False,noise_operands_complete=False,full_driver_prepared=False,new_erosion_admitted=False,scope='Original spatial equations measured on all52 verified candidate components; unresolved local gates reported explicitly. Global class/density equivalence, whole group closure, noise and independent geometry proof remain before native preparation.'))
    write_new_json(report,dict(passed=True,control=ref(dest)))
