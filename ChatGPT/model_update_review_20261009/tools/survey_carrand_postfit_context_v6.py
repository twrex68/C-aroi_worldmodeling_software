"""Inventory complete post-growth components and spatial context, not terrain."""
import ast
import gc
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from export_carrand_fit_fields_v2 import native_source


def packed(value):return np.packbits(value,axis=1,bitorder='little')


def explicit_islands(doc,box):
    """Only explicit true flags justify a partition class difference."""
    b=doc['native_bbox'];shape=(box[1]-box[0],box[3]-box[2])
    result=np.zeros(shape,bool)
    if doc.get('payload'):
        with np.load(bound(doc['payload']),allow_pickle=False) as f:
            if 'carrand_island_active' in f.files:
                result[:]=f['carrand_island_active'][box[0]-b[0]:box[1]-b[0],box[2]-b[2]:box[3]-b[2]]
        return result
    movable=load_json(bound(doc['inputs']['movable_source']))
    for row in [*movable['tiles'],*doc['background_tiles']]:
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            if 'carrand_island_active' not in f.files:continue
            ids=f['native_index'];y,x=ids//8192-box[0],ids%8192-box[2]
            use=(y>=0)&(y<shape[0])&(x>=0)&(x<shape[1])
            result[y[use],x[use]]=f['carrand_island_active'][use]
    return result


def component_records(labels,objects,selected,owners,covered,protected,extra=None):
    rows=[]
    for ident in selected:
        sl=objects[int(ident)-1];m=labels[sl]==ident
        own=owners[sl]>0;known_held=covered[sl]&protected[sl]
        outside=m&~own;unresolved=outside&~known_held
        y,x=np.nonzero(m)
        row=dict(component=int(ident),cells=int(m.sum()),bbox=[sl[0].start,sl[0].stop,sl[1].start,sl[1].stop],
            seed_native_index=int((y[0]+sl[0].start)*labels.shape[1]+x[0]+sl[1].start),
            owned_cells=int((m&own).sum()),unowned_cells=int(outside.sum()),
            known_protected_unowned_cells=int((outside&known_held).sum()),unresolved_unowned_cells=int(unresolved.sum()),
            growth_regions=np.unique(owners[sl][m&own]).tolist(),all_stamp_cells_source_covered=bool(covered[sl][m].all()))
        if extra:row.update(extra(ident,sl,m))
        rows.append(row)
    return rows


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    ack=load_json(bound(cfg['inputs']['boundary_ack']))
    assert ack['controller_pid']==cfg['controller_pid'] and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    membership=load_json(bound(cfg['inputs']['membership']))
    followers=load_json(bound(cfg['inputs']['followers']))
    proof=load_json(bound(cfg['inputs']['followers_verified']))
    assert proof['passed'] and proof['inputs']['candidate']==cfg['inputs']['followers']
    support=load_json(bound(membership['inputs']['fit_support']))
    post=load_json(bound(support['inputs']['postpass']))
    upper=load_json(bound(support['inputs']['upper']))
    with np.load(bound(cfg['inputs']['global_partition']),allow_pickle=False) as f:cls=f['cls']
    with np.load(bound(post['payloads']['type']),allow_pickle=False) as f:typ=f['upl_type']
    with np.load(bound(post['payloads']['group']),allow_pickle=False) as f:group=f['upl_group']
    with np.load(bound(followers['expanded_core_payload']),allow_pickle=False) as f:core_ids=f['native_index'];core_groups=np.unique(f['source_group'])
    h,w=cls.shape;owners=np.zeros((h,w),np.int16);covered=np.zeros((h,w),bool);protected=np.ones((h,w),bool)
    diagnosis=load_json(bound(cfg['inputs']['class_diagnostic']));assert not diagnosis['overlap_conflicts']
    island_class=np.zeros((h,w),bool)
    with np.load(bound(diagnosis['payload']),allow_pickle=False) as f:
        assert f['explicit_island'].all() and (f['prepared_class']==12).all() and np.isin(f['legacy_class'],(0,1,2,3)).all()
        island_class.ravel()[f['native_index']]=True
    transient=np.zeros((h,w),bool);phc=np.zeros((h,w),bool);pass_exclude=np.zeros((h,w),bool);region_rows=[]
    for row in membership['regions']:
        prep=load_json(bound(row['preparation']));b=prep['native_bbox'];sl=(slice(*b[:2]),slice(*b[2:]))
        src=native_source(load_json(bound(row['source'])),b,('cls','upl_type','upl_group'))
        changed=src['cls']!=cls[sl]
        if changed.any():
            assert island_class[sl][changed].all() and (src['cls'][changed]==12).all()
            assert np.isin(cls[sl][changed],(0,1,2,3)).all()
        # Accepted held islands replace legacy water, without changing any of
        # the range/lone/hill/margin or guarded-class masks used below.
        assert all(np.array_equal(src['cls']==c,cls[sl]==c) for c in (4,5,6,7,9,11))
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            own=f['owned'];prot=f['driver_protect'];ut=f['upl_tr']
            hills=f['phc_hills'] if 'phc_hills' in f.files else np.zeros_like(own)
            p=(f['ps_rel'] if 'ps_rel' in f.files else np.zeros_like(own))|(f['ps_crest'] if 'ps_crest' in f.files else np.zeros_like(own))
        assert not owners[sl][own].any() and not prot[own].any()
        assert not (changed&own).any() and prot[changed].all()
        assert np.array_equal(src['upl_type'][own],typ[sl][own]) and np.array_equal(src['upl_group'][own],group[sl][own])
        owners[sl][own]=row['initial_region'];covered[sl]=True;protected[sl]&=prot
        transient[sl][own]=ut[own];phc[sl][own]=hills[own];pass_exclude[sl][own]=p[own]
        region_rows.append(dict(region=row['initial_region'],preparation=row['preparation'],source=row['source'],bbox=b,
            owned_cells=int(own.sum()),transient_owned_cells=int(ut[own].sum()),plateau_hill_owned_cells=int(hills[own].sum()),pass_excluded_owned_cells=int(p[own].sum()),
            accepted_island_class_changes=int(changed.sum())))
    own=owners>0;core=np.zeros((h,w),bool);core.ravel()[core_ids]=True
    all_owned_u=own&(typ>0);owned_groups=np.unique(group[all_owned_u])
    all_owned_u_ids=np.flatnonzero(all_owned_u)
    additional_owned_core=np.setdiff1d(all_owned_u_ids,core_ids,assume_unique=True)
    reached=set(int(x) for x in owned_groups)
    while True:
        expanded=reached|{v for k in reached for v in support['group_dependency_graph'][str(k)]}
        if expanded==reached:break
        reached=expanded
    extra_fit_groups=sorted(reached-set(core_groups.tolist()))
    arrays=dict(owners=owners,packed_source_covered=packed(covered),packed_protected_in_every_covering_preparation=packed(protected),
        packed_owned_transient=packed(transient),packed_owned_plateau_hills=packed(phc),packed_owned_pass_excluded=packed(pass_exclude),
        additional_owned_upland_index=additional_owned_core)
    component_sets={};s8=np.ones((3,3),bool)
    # Source class labels are global, so no component can be truncated at a tile.
    near_core=ndimage.binary_dilation(core&(cls!=5),s8,3)
    margins=own&(cls==11)&(typ==0)&~pass_exclude
    for kind,mask in (('range',cls==4),('lone',cls==5),('hill_stamp',cls==6),('island_cap_stamp',np.isin(cls,(4,5)))):
        labels,n=ndimage.label(mask,s8);objects=ndimage.find_objects(labels)
        selected=set(int(v) for v in np.unique(labels[own]) if v>0)
        contacts={}
        if kind in ('lone','hill_stamp'):
            touching=set(int(v) for v in np.unique(labels[near_core]) if v>0)
            selected|=touching
            contacts['touching_selected_upland_components']=sorted(touching)
        if kind=='range' and margins.any():
            # Match the original unweighted full-sheet nearest-range operator.
            _,indices=ndimage.distance_transform_edt(labels==0,return_indices=True)
            margin_ids=np.flatnonzero(margins);y,x=np.nonzero(margins)
            donors=labels[indices[0,y,x],indices[1,y,x]]
            arrays['margin_native_index']=margin_ids;arrays['margin_donor_range_component']=donors
            arrays['margin_nearest_range_native_index']=indices[0,y,x].astype(np.int64)*w+indices[1,y,x]
            selected.update(int(v) for v in np.unique(donors) if v>0)
            contacts['margin_cells']=len(margin_ids);contacts['margin_donor_components']=np.unique(donors).tolist()
            del indices
        if kind=='island_cap_stamp':
            islands=[]
            for g in np.unique(group[core&(typ==3)]):
                gm=core&(group==g);near=ndimage.binary_dilation(gm,s8,2)
                ls=[int(v) for v in np.unique(labels[near]) if v>0];selected.update(ls)
                islands.append(dict(group=int(g),cells=int(gm.sum()),contact_components=ls))
            contacts['island_groups']=islands
        rows=component_records(labels,objects,sorted(selected),owners,covered,protected)
        component_sets[kind]=dict(global_components=int(n),selected_components=len(rows),records=rows,**contacts)
        arrays[kind+'_labels']=labels
        print(kind,len(rows),'components; unresolved unowned cells',sum(r['unresolved_unowned_cells'] for r in rows),flush=True)
        del mask,objects;gc.collect()
    # Texture amplitude filtering composes the10-km and12-km Gaussian supports.
    source=bound(cfg['inputs']['driver']).read_text(encoding='utf-8-sig');tree=ast.parse(source)
    fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='texture_preserving_fit')
    assert 'max(env_km, 12.0) / s' in ast.unparse(fn)
    step=support['driver_native_step_km'];r_env=int(4*(10./step)+.5);r_amp=int(4*(12./step)+.5);r_total=r_env+r_amp
    guard=ndimage.binary_dilation(cls==5,iterations=3)|np.isin(cls,(7,9))
    texture_mask=own&np.isin(typ,(1,2))&~guard
    texture_support=ndimage.maximum_filter(texture_mask,size=2*r_total+1,mode='constant',cval=0)
    uncovered=texture_support&~covered;unowned_support=texture_support&~own
    arrays['packed_texture_targets']=packed(texture_mask);arrays['packed_texture_support']=packed(texture_support)
    arrays['texture_uncovered_index']=np.flatnonzero(uncovered)
    texture=dict(envelope_km=10.,amplitude_km=12.,envelope_radius_pixels=r_env,amplitude_radius_pixels=r_amp,
        composed_radius_pixels=r_total,target_cells=int(texture_mask.sum()),support_cells=int(texture_support.sum()),
        unowned_context_cells=int(unowned_support.sum()),uncovered_source_cells=int(uncovered.sum()),
        actual_raw_and_fitted_context_exported=False,original_operator_ast=ast.unparse(fn))
    follows=own&transient&(typ==0)
    with np.load(bound(followers['payload']),allow_pickle=False) as f:
        prior_followers=f['native_index']
        assert follows.ravel()[prior_followers].all()
    extra_followers=np.setdiff1d(np.flatnonzero(follows),prior_followers,assume_unique=True)
    arrays['additional_follower_native_index']=extra_followers
    previous=load_json(bound(cfg['inputs']['previous_inventory']))
    with np.load(bound(previous['payload']),allow_pickle=False) as f:
        oldowners=f['owners']; oldown=oldowners>0
        assert np.array_equal(owners[oldown],oldowners[oldown])
        for kind in component_sets:
            assert np.array_equal(arrays[kind+'_labels'],f[kind+'_labels'])
            assert set(r['component'] for r in previous['components'][kind]['records']) <= set(r['component'] for r in component_sets[kind]['records'])
        oldmargin=f['margin_native_index'];positions=np.searchsorted(arrays['margin_native_index'],oldmargin)
        assert np.array_equal(arrays['margin_native_index'][positions],oldmargin)
        assert np.array_equal(arrays['margin_nearest_range_native_index'][positions],f['margin_nearest_range_native_index'])
    with np.load(bound(cfg['inputs']['owned_columns_payload']),allow_pickle=False) as f:
        ids=np.flatnonzero(own)
        assert np.array_equal(ids,f['native_index'])
        assert np.array_equal(owners.ravel()[ids],f['initial_growth_region'])
        assert np.array_equal(cls.ravel()[ids],f['source_class'])
        assert np.array_equal(typ.ravel()[ids],f['source_upland_type'])
        assert np.array_equal(group.ravel()[ids],f['source_upland_group'])
    follow_components=[r for kind in ('lone','hill_stamp') for r in component_sets[kind]['records']
        if r['component'] in component_sets[kind]['touching_selected_upland_components']]
    unresolved_follow=sum(r['unresolved_unowned_cells'] for r in follow_components)
    payload=report.parent/'CARRAND_POSTFIT_CONTEXT_v1.npz'
    with payload.open('xb') as stream:np.savez_compressed(stream,**arrays)
    checks=dict(all126_preparations_accounted=len(region_rows)==126,unique_owned_count_exact=int(own.sum())==membership['total_owned_cells'],
        source_component_classes_match_global_partition=True,only_accepted_held_islands_change_water_class=True,owned_groups_types_match_global_maps=True,
        prior_followers_retained=True,all_owned_column_identities_exact=True,prior_global_component_ids_retained=True,full_native_component_labels_retained=True,
        composed_texture_radius_explicit=True,below_output_budget=payload.stat().st_size<230*1048576)
    dest=report.parent/'CARRAND_POSTFIT_CONTEXT_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_shape=[h,w],regions=region_rows,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),components=component_sets,texture=texture,
        owned_cells=int(own.sum()),all_owned_upland_cells=int(all_owned_u.sum()),all_owned_upland_groups=owned_groups.tolist(),
        additional_owned_upland_cells=len(additional_owned_core),additional_required_fitting_groups=extra_fit_groups,
        selected_upland_touching_stamp_unresolved_cells=unresolved_follow,
        external_follower_class_component_coverage_complete=unresolved_follow==0,
        additional_follower_cells=len(extra_followers),actual_complete_postfit_support=False,whole_fits_complete=False,
        scope=f'Whole-native range/lone/hill/island-cap component inventory, original nearest-range donors for owned margins, and composed{r_total}-pixel texture context. Reads all126 original prepared sources and masks. Component/source coverage is not numerical post-fit context equivalence. Missing or unowned support remains explicit; no raw growth or fitted terrain is fabricated.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
