"""Replay original saddle arithmetic and global casts for recovered source."""
import ast
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_held_saddles_v1 import apply


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    c=load_json(bound(cfg['inputs']['candidate']));source=load_json(bound(cfg['inputs']['source_columns']))
    assert c['passed'] and c['inputs']['source_columns']==cfg['inputs']['source_columns']
    with np.load(bound(c['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    with np.load(bound(source['payload']),allow_pickle=False) as f:raw={k:f[k] for k in f.files}
    assert np.array_equal(a['native_index'],raw['native_index']);ids=a['native_index'];n=len(ids)
    oldcfg=load_json(bound(cfg['inputs']['pass19_profile']));assert oldcfg['inputs']['regional_source']==cfg['inputs']['pass19_source']
    replay,original,b,meta=apply(oldcfg);assert not meta['arithmetic_statements_modified'] and meta['source_arrays_unchanged']
    lo,hi=np.searchsorted(ids,[b[0]*8192,b[1]*8192]);ix=np.arange(lo,hi);xx=ids[ix]%8192
    ix=ix[(xx>=b[2])&(xx<b[3])];yy,xx=ids[ix]//8192-b[0],ids[ix]%8192-b[2]
    outside=np.ones(n,bool);outside[ix]=False
    mapping={'z_start':'zs','u_shape':'u','k_mult':'km','d_mult':'dmf','acc_crit_km2':'accf','ceiling':'ceil','family':'fam','driver_protect':'prot','driver_outlets':'outl'}
    env={v:raw[k].copy() for k,v in mapping.items()}
    tree=ast.parse(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'))
    casts=[node for node in ast.walk(tree) if isinstance(node,ast.Assign) and 2013<=node.lineno<=2015]
    assert len(casts)==9;env['np']=np
    exec(compile(ast.Module(body=sorted(casts,key=lambda n:(n.lineno,n.col_offset)),type_ignores=[]),'<original global saddle casts>','exec'),env)
    for k in raw:
        if k in mapping:
            key=mapping[k];expected=env[key];assert expected.dtype==a[k].dtype
            for selected,v in ((outside,expected[outside]),(ix,replay[key][yy,xx])):
                assert a[k][selected].dtype==v.dtype and a[k][selected].tobytes()==v.tobytes(),k
        else:assert raw[k].dtype==a[k].dtype and raw[k].tobytes()==a[k].tobytes(),k
    for k,v in (('post_saddle_domain','dom'),*((k,k) for k in ('ps_rel','ps_crest','ps_spur','ps_uzone','ps_wapp'))):
        expected=raw['raw_pre_saddle_domain'].copy() if k=='post_saddle_domain' else np.ones(n,np.float64) if k=='ps_wapp' else np.zeros(n,bool)
        expected[ix]=replay[v][yy,xx]
        assert expected.dtype==a[k].dtype and expected.tobytes()==a[k].tobytes(),k
    for k in c['source_columns']:
        value=original[k][yy,xx];assert raw[k][ix].dtype==value.dtype and raw[k][ix].tobytes()==value.tobytes(),k
    assert not a['saved_own'].any() and a['saved_own'].dtype==bool
    dom=a['post_saddle_domain'];counts=dict(source_coordinates=n,pass19_source_overlap_cells=len(ix),source_domain_cells=int(raw['raw_pre_saddle_domain'].sum()),
        post_saddle_domain_cells=int(dom.sum()),added_domain_cells=int((dom&~raw['raw_pre_saddle_domain']).sum()),removed_domain_cells=int((~dom&raw['raw_pre_saddle_domain']).sum()),
        **{k+'_cells':int(a[k].sum()) for k in ('ps_rel','ps_crest','ps_spur','ps_uzone')},prepared_cells=0,erosion_owned_cells=0)
    assert counts==c['counts'] and not (dom&a['driver_protect']).any()
    groups=[dict(group=int(g),cells=int((dom&(a['upl_group']==g)).sum()),types=np.unique(a['upl_type'][dom&(a['upl_group']==g)]).tolist()) for g in np.unique(a['upl_group'][dom])]
    assert groups==c['post_saddle_groups'] and all(a[k].dtype.str==r['dtype'] and len(a[k])==r['cells'] for k,r in c['fields'].items())
    checks=dict(original_saddle_block_replayed=True,original_global_cast_statements_executed=True,all60_raw_source_overlap_columns_exact=True,
        every_result_field_byte_and_dtype_exact=True,all_unchanged_source_columns_exact=True,all_pass_masks_and_domain_exact=True,
        independent_sparse_coordinate_gather=True,all_counts_and_groups_exact=True,no_erosion_owner_introduced=True,
        original_raw_source_targets_preserved=True,no_prepared_or_evolved_claim=not c['full_driver_prepared'] and not c['terrain_grown'])
    dest=report.parent/'CARRAND_UNCOVERED_POSTSADDLE_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],counts=counts,post_saddle_groups=groups,payload=c['payload'],
        original_block_sha256=meta['original_block_sha256'],saddle_state_complete=True,full_driver_prepared=False,terrain_grown=False,whole_fits_complete=False,complete_numeric_context=False))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
