"""Original-expression maximal-domain oracle plus independent mask graph closure."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_lone_lower_eligibility_v1 import original_upper


def sl(b): return (slice(b[0],b[1]),slice(b[2],b[3]))
def sub(a,b): return (slice(a[0]-b[0],a[1]-b[0]),slice(a[2]-b[2],a[3]-b[2]))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    doc=load_json(bound(cfg['inputs']['candidate']));assert doc['passed']
    old=load_json(bound(cfg['inputs']['spatial_bounds']));inv=load_json(bound(cfg['inputs']['component_inventory']))
    held=load_json(bound(cfg['inputs']['held_passes']));passes=load_json(bound(cfg['inputs']['pass_records']))
    post=load_json(bound(cfg['inputs']['global_uplands']))
    with np.load(bound(cfg['inputs']['global_partition']),allow_pickle=False) as f:cls=f['cls']
    diag=load_json(bound(cfg['inputs']['class_diagnostic']))
    with np.load(bound(diag['payload']),allow_pickle=False) as f:
        assert f['explicit_island'].all();cls.ravel()[f['native_index']]=f['prepared_class']
    with np.load(bound(post['payloads']['type']),allow_pickle=False) as f:types=f['upl_type']
    env=dict(np=np,ndimage=ndimage,dom=np.ones(cls.shape,bool),upl=types,cls=cls)
    upper,source_proof=original_upper(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'),env)
    del env
    secondary=load_json(bound(cfg['inputs']['secondary_columns']));uplands=load_json(bound(cfg['inputs']['upland_columns']))
    def output_key(control,source):return next(r['output'] for r in control['field_order'] if r['source']==source)
    with np.load(bound(secondary['payload']),allow_pickle=False) as f:
        ids=f['native_index'];transient=f[output_key(secondary,'upl_tr')]
    with np.load(bound(uplands['payload']),allow_pickle=False) as f:
        assert np.array_equal(ids,f['native_index'])
        assert np.array_equal(types.ravel()[ids],f[output_key(uplands,'upl_type')])
        assert np.array_equal(cls.ravel()[ids],f[output_key(uplands,'cls')])
    expected=transient & (cls.ravel()[ids]!=5)
    assert not np.any(expected & ~upper.ravel()[ids])
    owned_lowering_upper_check=dict(cells=len(ids),original_transient_nonlone_cells=int(expected.sum()),omitted_eligible_owned_cells=0)
    del ids,transient,expected,types
    h,w=cls.shape;del cls
    with np.load(bound(old['payload']),allow_pickle=False) as f:
        base=np.unpackbits(f['packed_initial_support'],axis=1,count=w,bitorder='little').astype(bool)
        old_required=np.unpackbits(f['packed_required_read_support'],axis=1,count=w,bitorder='little').astype(bool)
    nodes={}
    for row in old['lones']:
        b=row['required_read_bbox'];y,x=np.ogrid[b[0]:b[1],b[2]:b[3]]
        def within(k):
            q=row[k];return (y>=q[0]) & (y<q[1]) & (x>=q[2]) & (x<q[3])
        writes=within('centred_bbox') | within('cone_bbox') | (within('lower_bbox') & upper[sl(b)])
        reads=writes | within('ring_bbox')
        nodes[('lone',row['lone'])]=(b,reads,writes)
        result=next(r for r in doc['lones'] if r['lone']==row['lone'])
        assert result==dict(lone=row['lone'],read_cells=int(reads.sum()),possible_write_cells=int(writes.sum()),
            bounding_read_cells=reads.size,impossible_lowering_only_cells=int((~reads).sum()))
    for row in held['components']:
        b=row['padded_bbox'];m=np.ones((b[1]-b[0],b[3]-b[2]),bool);nodes[('pass',row['label'])]=(b,m,m)
    selected={('lone',i) for i in old['initial_selected_lones']}
    selected.update(k for k,(b,r,writes) in nodes.items() if np.any(base[sl(b)] & writes))
    queue=list(selected);edges=0
    while queue:
        key=queue.pop();a,reads,_=nodes[key]
        for other,(b,_,writes) in nodes.items():
            c=[max(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),min(a[3],b[3])]
            if c[0]<c[1] and c[2]<c[3] and np.any(reads[sub(c,a)] & writes[sub(c,b)]):
                edges+=1
                if other not in selected:selected.add(other);queue.append(other)
    required=base.copy()
    for key in selected:
        b,reads,_=nodes[key];required[sl(b)] |= reads
    assert sorted(i for k,i in selected if k=='lone')==doc['selected_lones']
    assert sorted(i for k,i in selected if k=='pass')==doc['selected_passes']
    assert sorted(set(doc['selected_lones'])-set(old['initial_selected_lones']))==doc['added_lones']
    assert sorted(set(doc['selected_passes'])-{r['global_label'] for r in passes['records']})==doc['missing_pass_records']
    assert not np.any(required & ~old_required)
    with np.load(bound(doc['payload']),allow_pickle=False) as f:
        for key,value in (('lowering_upper',upper),('required_read_support',required),('removed_rectangular_support',old_required & ~required)):
            assert np.array_equal(f['packed_'+key],np.packbits(value,axis=1,bitorder='little'))
    assert int(upper.sum())==doc['lowering_upper_cells'];del upper
    with np.load(bound(inv['payload']),allow_pickle=False) as f:
        owners=f['owners'];covered=np.unpackbits(f['packed_source_covered'],axis=1,count=w,bitorder='little').astype(bool)
        protected=np.unpackbits(f['packed_protected_in_every_covering_preparation'],axis=1,count=w,bitorder='little').astype(bool)
    counts={k:0 for k in doc['counts']}
    for y in range(0,h,128):
        s=(slice(y,min(h,y+128)),slice(None));r=required[s];b=base[s];o=owners[s]>0;c=covered[s];p=protected[s]
        masks=dict(required_cells=r,initial_support_cells=b,added_read_cells=r & ~b,owned_required_cells=r & o,
            prepared_covered_unowned_held_cells=r & ~o & c & p,prepared_covered_unowned_other_cells=r & ~o & c & ~p,
            outside_prepared_crops=r & ~c,removed_from_rectangular_envelope=old_required[s] & ~r)
        for k,v in masks.items():counts[k]+=int(v.sum())
    assert counts==doc['counts']
    with np.load(bound(inv['payload']),allow_pickle=False) as f:
        for kind,extra in doc['additional_touched_stamp_components'].items():
            lab=f[kind+'_labels'];found=set()
            for y in range(0,h,128):
                s=(slice(y,min(h,y+128)),slice(None));found.update(int(x) for x in np.unique(lab[s][required[s]]) if x)
            assert sorted(found-{r['component'] for r in inv['components'][kind]['records']})==extra
    with np.load(bound(post['payloads']['group']),allow_pickle=False) as f:groups=f['upl_group']
    touched=set()
    for y in range(0,h,128):
        s=(slice(y,min(h,y+128)),slice(None));touched.update(int(x) for x in np.unique(groups[s][required[s]]) if x)
    assert sorted(touched-set(inv['all_owned_upland_groups']))==doc['potential_additional_upland_groups']
    checks=dict(original_eligibility_expressions_checked=True,original_maximal_domain_hill_selection_exact=True,
        all_owned_upland_and_class_source_values_exact=True,all_owned_lowering_eligible_cells_retained=True,
        complete_cone_fill_ring_windows_retained=True,independent_mask_graph_closure_exact=True,
        stored_masks_exact=True,coverage_counts_independently_counted=True,new_component_and_group_dependencies_exact=True,
        missing_pass_records_exact=True,no_expansion_outside_prior_envelope=True,no_numeric_context_claim=not doc['complete_numeric_context'],
        no_terrain_change=not doc['terrain_changed'])
    dest=report.parent/'CARRAND_LONE_ELIGIBILITY_CLOSURE_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],original_source_proof=source_proof,
        owned_lowering_upper_check=owned_lowering_upper_check,counts=counts,directed_edges_checked=edges,
        selected_lones=doc['selected_lones'],selected_passes=doc['selected_passes'],missing_pass_records=doc['missing_pass_records'],
        complete_numeric_context=False,complete_all_operator_closure=False,whole_fits_complete=False,terrain_changed=False,
        scope='Independent original-expression maximal-domain eligibility, exact existing owned-source agreement, graph closure and saved-mask/count checks. This is a narrower conservative height dependency envelope, not complete numeric state or permission to substitute source heights for evolved context.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
