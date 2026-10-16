"""Independent coverage and byte-level verification of complete missing source."""
import ast
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    c=load_json(bound(cfg['inputs']['candidate']));assert c['passed'] and all(c['checks'].values())
    domain=load_json(bound(cfg['inputs']['domain']));plan=load_json(bound(cfg['inputs']['plan']))
    with np.load(bound(domain['payload']),allow_pickle=False) as f:ids=f['native_index'][f['observation_count']==0]
    with np.load(bound(c['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    assert np.array_equal(ids,a['native_index']) and len(ids)==923611
    keys=set(a)-{'native_index','source_pair_id','raw_pre_saddle_domain','inside_held_pass_padded_context'}
    seen=np.zeros(len(ids),np.uint8);rows=[]
    for part in cfg['parts']:
        d=load_json(bound(part['candidate']));v=load_json(bound(part['verification']))
        assert v['passed'] and all(v['checks'].values()) and v['inputs']['candidate']==part['candidate']
        assert d['inputs']['plan']==cfg['inputs']['plan']
        for row in d['tiles']:
            if row['role']!='inner':continue
            b=row['bbox'];lo,hi=np.searchsorted(ids,[8192*b[0],8192*b[1]]);ix=np.arange(lo,hi);x=ids[ix]%8192
            ix=ix[(x>=b[2])&(x<b[3])];y=ids[ix]//8192-b[0];x=ids[ix]%8192-b[2]
            assert (a['source_pair_id'][ix]==row['pair']).all()
            with np.load(bound(row['payload']),allow_pickle=False) as f:
                assert set(f.files)-{'native_bbox'}==keys
                for k in keys:
                    v=f[k][y,x];assert a[k].dtype==v.dtype and a[k][ix].tobytes()==v.tobytes(),(row['pair'],k)
            seen[ix]+=1;rows.append(dict(pair=row['pair'],target_cells=len(ix),source=row['payload'],bbox=b,source_fields=len(keys)))
    assert (seen==1).all() and rows==c['rows']
    tree=ast.parse(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'))
    node=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and n.lineno==2004)
    env=dict(np=np,prot=a['driver_protect'],u=a['u_shape'],cls=a['cls'],extra=a['lem_extra'],DOMAIN_CLS=(4,5,6,11))
    exec(compile(ast.Module(body=[node],type_ignores=[]),'<D48 original pre-saddle domain>','exec'),env)
    raw=env['dom'];assert np.array_equal(raw,a['raw_pre_saddle_domain']) and not (raw&a['saral_design_fixed']).any()
    held=load_json(bound(cfg['inputs']['held_passes']));contact=np.zeros(len(ids),bool);pass_rows=[];yy,xx=ids//8192,ids%8192
    for row in held['components']:
        b=row['padded_bbox'];use=(b[0]<=yy)&(yy<b[1])&(b[2]<=xx)&(xx<b[3])
        if use.any():pass_rows.append(dict(pass_label=row['label'],context_cells=int(use.sum())))
        contact|=use
    assert np.array_equal(contact,a['inside_held_pass_padded_context']) and pass_rows==c['held_pass_contacts']
    counts=dict(source_coordinates=len(ids),source_fields=len(keys),raw_domain_cells=int(raw.sum()),
        raw_domain_outside_held_pass_context_cells=int((raw&~contact).sum()),raw_domain_inside_held_pass_context_cells=int((raw&contact).sum()),
        source_outside_raw_domain_cells=int((~raw).sum()),held_pass_context_cells=int(contact.sum()),
        protected_cells=int(a['driver_protect'].sum()),fixed_physical_cells=int(a['saral_design_fixed'].sum()),source_pairs=len(rows),source_parts=len(cfg['parts']))
    assert counts==c['counts']
    assert {str(int(k)):int(np.count_nonzero(a['cls']==k)) for k in np.unique(a['cls'])}==c['source_classes']
    groups=[dict(group=int(g),cells=int((raw&(a['upl_group']==g)).sum()),types=np.unique(a['upl_type'][raw&(a['upl_group']==g)]).tolist()) for g in np.unique(a['upl_group'][raw])]
    assert groups==c['raw_domain_groups']
    assert all(a[k].dtype.str==v['dtype'] and len(a[k])==v['cells'] for k,v in c['fields'].items())
    checks=dict(all_missing_coordinates_exact=True,every_coordinate_covered_once=True,independent_bbox_index_lookup=True,
        every_source_column_byte_and_dtype_exact=True,all_paired_source_physical_verifications_passed=True,
        original_raw_domain_AST_exact=True,all_held_context_contacts_exact=True,all_counts_classes_groups_exact=True,
        no_source_promoted_to_prepared_or_evolved_state=not c['prepared_coverage_complete'] and not c['complete_numeric_context'],
        no_new_erosion_ownership=not c['new_erosion_admitted'])
    dest=report.parent/'CARRAND_UNCOVERED_SOURCE_COLUMNS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],counts=counts,payload=c['payload'],
        source_classes=c['source_classes'],raw_domain_groups=groups,held_pass_contacts=pass_rows,
        source_coverage_complete=True,prepared_coverage_complete=False,complete_numeric_context=False,whole_fits_complete=False,terrain_changed=False))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
