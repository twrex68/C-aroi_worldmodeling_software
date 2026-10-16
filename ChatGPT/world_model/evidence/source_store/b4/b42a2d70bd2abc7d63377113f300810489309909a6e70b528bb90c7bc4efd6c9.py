"""Carry verified original pass19 state into complete recovered source columns."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

CASTS=dict(z_start=np.float32,u_shape=np.float32,k_mult=np.float32,d_mult=np.float32,acc_crit_km2=np.float32,ceiling=np.float64)
MAPPING=dict(z_start='zs',ceiling='ceil',u_shape='u',k_mult='km',d_mult='dmf',acc_crit_km2='accf',family='fam',driver_protect='prot',driver_outlets='outl')


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    source=load_json(bound(cfg['inputs']['source_columns']));verified=load_json(bound(cfg['inputs']['source_verified']))
    assert source['passed'] and verified['passed'] and verified['inputs']['candidate']==cfg['inputs']['source_columns']
    app=load_json(bound(cfg['inputs']['pass19_state']));proof=load_json(bound(cfg['inputs']['pass19_verified']))
    original=load_json(bound(cfg['inputs']['pass19_source']))
    assert proof['passed'] and proof['inputs']['saddle_application']==cfg['inputs']['pass19_state'] and app['inputs']['regional_source']==cfg['inputs']['pass19_source']
    assert source['held_pass_contacts']==[dict(pass_label=19,context_cells=16640)]
    with np.load(bound(source['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    ids=a['native_index'];y,x=ids//8192,ids%8192;b=app['native_bbox']
    assert b==original['native_bbox'];use=(y>=b[0])&(y<b[1])&(x>=b[2])&(x<b[3]);yy,xx=y[use]-b[0],x[use]-b[2]
    assert int(use.sum())==16812
    metadata_keys={'native_index','source_pair_id','raw_pre_saddle_domain','inside_held_pass_padded_context'}
    source_keys=set(a)-metadata_keys
    with np.load(bound(original['payload']),allow_pickle=False) as f:
        for k in source_keys:
            expected=f[k][yy,xx];assert a[k][use].dtype==expected.dtype and a[k][use].tobytes()==expected.tobytes(),k
    for k,dt in CASTS.items():a[k]=a[k].astype(dt)
    a['post_saddle_domain']=a['raw_pre_saddle_domain'].copy()
    for k in ('ps_rel','ps_crest','ps_spur','ps_uzone'):a[k]=np.zeros(len(ids),bool)
    a['ps_wapp']=np.ones(len(ids),np.float64)
    a['saved_own']=np.zeros(len(ids),bool)
    with np.load(bound(app['payload']),allow_pickle=False) as f:
        for k,v in MAPPING.items():
            assert a[k].dtype==f[v].dtype,(k,a[k].dtype,f[v].dtype)
            a[k][use]=f[v][yy,xx]
        for k,v in (('post_saddle_domain','dom'),*((k,k) for k in ('ps_rel','ps_crest','ps_spur','ps_uzone','ps_wapp'))):
            assert a[k].dtype==f[v].dtype;a[k][use]=f[v][yy,xx]
    expected=(a['raw_pre_saddle_domain']|a['ps_rel'])&~a['ps_crest']&~a['ps_spur']
    assert np.array_equal(expected,a['post_saddle_domain']) and not (expected&a['driver_protect']).any()
    assert not ((a['ps_rel']|a['ps_crest']|a['ps_spur']|a['ps_uzone'])&a['saral_design_fixed']).any()
    counts=dict(source_coordinates=len(ids),pass19_source_overlap_cells=int(use.sum()),
        source_domain_cells=int(a['raw_pre_saddle_domain'].sum()),post_saddle_domain_cells=int(expected.sum()),
        added_domain_cells=int((expected&~a['raw_pre_saddle_domain']).sum()),removed_domain_cells=int((~expected&a['raw_pre_saddle_domain']).sum()),
        **{k+'_cells':int(a[k].sum()) for k in ('ps_rel','ps_crest','ps_spur','ps_uzone')},
        prepared_cells=0,erosion_owned_cells=0)
    groups=[dict(group=int(g),cells=int((expected&(a['upl_group']==g)).sum()),types=np.unique(a['upl_type'][expected&(a['upl_group']==g)]).tolist()) for g in np.unique(a['upl_group'][expected])]
    payload=report.parent/'CARRAND_UNCOVERED_POSTSADDLE_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**a)
    checks=dict(all60_original_source_fields_match_pass19_overlap=True,all_original_global_pass_casts_retained=True,
        exact_original_saddle_state_used=True,only_pass19_dependency=True,post_saddle_domain_equation_exact=True,
        physical_fixed_controls_disjoint_from_saddle_changes=True,no_new_erosion_owner=True,output_within_limit=payload.stat().st_size<250*1048576)
    dest=report.parent/'CARRAND_UNCOVERED_POSTSADDLE_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],counts=counts,post_saddle_groups=groups,
        fields={k:dict(dtype=v.dtype.str,cells=len(v)) for k,v in a.items()},source_columns=list(sorted(source_keys)),
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),saddle_state_complete=True,
        full_driver_prepared=False,terrain_grown=False,whole_fits_complete=False,complete_numeric_context=False,new_erosion_admitted=False,
        scope='Recovered source coordinates now carry original post-saddle fields and exact global casts. Other source values are preserved. No transient preparation, new erosion ownership or evolved heights are claimed. Original raw source targets remain retained separately.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
