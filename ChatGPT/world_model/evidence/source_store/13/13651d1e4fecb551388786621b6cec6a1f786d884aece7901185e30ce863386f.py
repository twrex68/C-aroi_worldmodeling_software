"""Verify real source overlap, unchanged ownership and the original branch predicate."""
import ast
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
def exact(a,b):return a.dtype==b.dtype and a.shape==b.shape and a.tobytes()==b.tobytes()
def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    current=load_json(bound(cfg['inputs']['candidate']));prior=load_json(bound(cfg['inputs']['previous_candidate']));w=load_json(bound(cfg['inputs']['upland_witness']));sp=load_json(bound(cfg['inputs']['spatial']));req=load_json(bound(cfg['inputs']['requirements']))
    assert all(d['passed'] for d in (current,prior,w,sp,req))
    row=next(r for r in current['regions'] if r['initial_region']==110);old=next(r for r in prior['regions'] if r['initial_region']==110)
    b=row['native_bbox'];ob=old['native_bbox'];assert b==w['witness']['proposed_bbox'] and ob==w['current_bbox']
    with np.load(bound(row['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    with np.load(bound(old['payload']),allow_pickle=False) as f:previous={k:f[k] for k in f.files}
    sl=(slice(ob[0]-b[0],ob[1]-b[0]),slice(ob[2]-b[2],ob[3]-b[2]));checks={}
    assert set(a)==set(previous)
    for k in previous:
        if k=='native_bbox':continue
        checks['retained_context_'+k]=exact(a[k][sl],previous[k]);assert checks['retained_context_'+k],k
    source=load_json(bound(w['witness']['provider']));pb=source['native_bbox'];cut=[max(b[0],pb[0]),min(b[1],pb[1]),max(b[2],pb[2]),min(b[3],pb[3])]
    ns=(slice(cut[0]-b[0],cut[1]-b[0]),slice(cut[2]-b[2],cut[3]-b[2]));ps=(slice(cut[0]-pb[0],cut[1]-pb[0]),slice(cut[2]-pb[2],cut[3]-pb[2]))
    with np.load(bound(w['witness']['provider_payload']),allow_pickle=False) as f:
        for k in f.files:
            if k in ('native_bbox','saved_own','candidate_growth_own'):continue
            checks['independent_provider_overlap_'+k]=exact(a[k][ns],f[k][ps]);assert checks['independent_provider_overlap_'+k],k
    y,x=w['witness']['native_yx'];iy,ix=y-b[0],x-b[2];um=a['post_saddle_domain']&(a['upl_type']>0)
    assert um[iy,ix] and not a['candidate_growth_own'][iy,ix] and not a['fixed'][iy,ix] and not a['driver_protect'][iy,ix]
    assert a['upl_type'][iy,ix]==w['witness']['upl_type']==2 and a['upl_group'][iy,ix]==w['witness']['upl_group']==10069
    assert not (um&a['candidate_growth_own']).any()
    assert a['saved_own'].sum()==previous['saved_own'].sum() and a['candidate_growth_own'].sum()==previous['candidate_growth_own'].sum()
    tree=ast.parse(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'));node=next(n for n in ast.walk(tree) if isinstance(n,ast.If) and n.lineno==2093)
    assert ast.unparse(node.test)=='UM.any()'
    predicate=compile(ast.Expression(node.test),'<original transient predicate>','eval');assert bool(eval(predicate,{'UM':um}))
    assignment=next(n for n in node.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='zs_fit' for t in n.targets))
    assert ast.unparse(assignment)=='zs_fit = zs0'
    prior_proof=load_json(bound(cfg['inputs']['previous_verified']));proof=load_json(bound(cfg['inputs']['candidate_verified']))
    assert proof['payload']['sha256']==prior_proof['payload']['sha256'] and proof['payload']['bytes']==prior_proof['payload']['bytes']
    assert sp['all_local_spatial_gates_passed'] and not sp['unresolved_preparation_contexts'] and not req['context_extensions'] and not req['unresolved_water_regions']
    checks.update(real_verified_upland_witness=True,witness_not_owned=True,owned_upland_still_empty=True,initial_and_candidate_counts_unchanged=True,original_transient_branch_predicate_true=True,global_branch_true_by_real_witness=True,original_zs_fit_initialization_inside_same_branch=True,component_witness_byte_identical=True,all_local_spatial_gates_pass=True,no_remaining_measured_extent_gaps=True)
    dest=report.parent/'CARRAND_REGION110_REAL_CONTEXT_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_bbox=b,previous_bbox=ob,witness=w['witness'],context_upland_cells=int(um.sum()),owned_upland_cells=0,provider_overlap_cells=(cut[1]-cut[0])*(cut[3]-cut[2]),component_witness=proof['payload'],original_branch_test=ast.unparse(node.test),branch_initialization=ast.unparse(assignment),local_preparation_context_gate_closed=True,full_native_values_verified=False,global_operands_complete=False,full_driver_prepared=False,new_erosion_admitted=False,scope='Real neighboring upland source activates the unchanged original transient predicate. Every retained context field and independently stored provider overlap is byte-exact; native ownership is unchanged. Full native preparation values and all global/noise operands remain to be executed and verified.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
