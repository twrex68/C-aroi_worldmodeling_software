"""Independent complete-component, nearest-donor and composed-support checks."""
import gc
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def check_source_classes(doc,box,global_cls):
    """Inspect original dense or sparse samples without the exporter's reader."""
    h,w=box[1]-box[0],box[3]-box[2];seen=np.zeros((h,w),bool);changed_count=0
    changed_ids=[];explicit_ids=[]
    dense=bool(doc.get('payload'))
    if dense:refs=[doc['payload']]
    else:
        movable=load_json(bound(doc['inputs']['movable_source']))
        refs=[r['payload'] for r in [*movable['tiles'],*doc['background_tiles']]]
    for ref in refs:
        with np.load(bound(ref),allow_pickle=False) as f:
            if dense:
                b=doc['native_bbox'];sl=(slice(box[0]-b[0],box[1]-b[0]),slice(box[2]-b[2],box[3]-b[2]))
                values=f['cls'][sl];baseline=global_cls[box[0]:box[1],box[2]:box[3]]
                seen[:]=True;diff=values!=baseline
                if diff.any():
                    yy,xx=np.nonzero(diff);ids=(yy+box[0])*8192+xx+box[2]
                    islands=f['carrand_island_active'][sl][diff] if 'carrand_island_active' in f.files else np.zeros(len(ids),bool)
            else:
                ids=f['native_index'];yy,xx=ids//8192,ids%8192
                use=(yy>=box[0])&(yy<box[1])&(xx>=box[2])&(xx<box[3])
                y,x=yy[use],xx[use]
                assert not seen[y-box[0],x-box[2]].any();seen[y-box[0],x-box[2]]=True
                values=f['cls'][use];baseline=global_cls[y,x];diff=values!=baseline
                if diff.any():
                    ids=(y*8192+x)[diff]
                    islands=f['carrand_island_active'][use][diff] if 'carrand_island_active' in f.files else np.zeros(len(ids),bool)
            if diff.any():
                assert (values[diff]==12).all() and np.isin(baseline[diff],(0,1,2,3)).all()
                changed_count+=int(diff.sum())
                changed_ids.append(ids);explicit_ids.append(ids[islands])
    assert seen.all()
    return changed_count,changed_ids,explicit_ids


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    candidate=load_json(bound(cfg['inputs']['candidate']));assert candidate['passed']
    membership=load_json(bound(cfg['inputs']['membership']))
    followers=load_json(bound(cfg['inputs']['followers']))
    support=load_json(bound(membership['inputs']['fit_support']))
    upper=load_json(bound(support['inputs']['upper']));post=load_json(bound(support['inputs']['postpass']))
    with np.load(bound(cfg['inputs']['global_partition']),allow_pickle=False) as f:cls=f['cls']
    with np.load(bound(post['payloads']['type']),allow_pickle=False) as f:typ=f['upl_type']
    with np.load(bound(post['payloads']['group']),allow_pickle=False) as f:groups=f['upl_group']
    with np.load(bound(candidate['payload']),allow_pickle=False) as f:saved={k:f[k] for k in f.files}
    h,w=cls.shape;owners=saved['owners'];covered=np.zeros((h,w),bool);protected=np.ones((h,w),bool)
    transient=np.zeros((h,w),bool);phc=np.zeros((h,w),bool);pass_excluded=np.zeros((h,w),bool);count=0
    all_changes=[];all_explicit=[]
    for row in membership['regions']:
        prep=load_json(bound(row['preparation']));b=prep['native_bbox'];sl=(slice(*b[:2]),slice(*b[2:]))
        changed,change_ids,explicit_ids=check_source_classes(load_json(bound(row['source'])),b,cls)
        all_changes.extend(change_ids);all_explicit.extend(explicit_ids)
        expected=next(r for r in candidate['regions'] if r['region']==row['initial_region'])
        assert changed==expected['accepted_island_class_changes']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            own=f['owned'];ut=f['upl_tr'];prot=f['driver_protect']
            for ids in change_ids:
                yy,xx=ids//w-b[0],ids%w-b[2]
                assert not own[yy,xx].any() and prot[yy,xx].all()
            assert np.array_equal(owners[sl]==row['initial_region'],own)
            transient[sl][own]=ut[own]
            if 'phc_hills' in f.files:phc[sl][own]=f['phc_hills'][own]
            for key in ('ps_rel','ps_crest'):
                if key in f.files:pass_excluded[sl][own]|=f[key][own]
        count+=int(own.sum());covered[sl]=True;protected[sl]&=prot
    assert np.array_equal(np.unique(np.concatenate(all_changes)),np.unique(np.concatenate(all_explicit)))
    for key,value in (('source_covered',covered),('protected_in_every_covering_preparation',protected),
        ('owned_transient',transient),('owned_plateau_hills',phc),('owned_pass_excluded',pass_excluded)):
        assert np.array_equal(saved['packed_'+key],np.packbits(value,axis=1,bitorder='little')),key
    assert count==np.count_nonzero(owners)==candidate['owned_cells']
    own=owners>0;s8=np.ones((3,3),bool);rows=[]
    with np.load(bound(followers['expanded_core_payload']),allow_pickle=False) as f:
        core_ids=f['native_index'];core_groups=np.unique(f['source_group'])
    core=np.zeros((h,w),bool);core.ravel()[core_ids]=True
    near_core=ndimage.binary_dilation(core&(cls!=5),s8,iterations=3)
    for kind,entry in candidate['components'].items():
        labels=saved[kind+'_labels'];classes={'range':(4,),'lone':(5,),'hill_stamp':(6,),'island_cap_stamp':(4,5)}[kind]
        assert np.array_equal(labels>0,np.isin(cls,classes))
        assert int(labels.max())==entry['global_components']
        selected=set(int(v) for v in np.unique(labels[own]) if v>0)
        if kind in ('lone','hill_stamp'):
            touching=sorted(int(v) for v in np.unique(labels[near_core]) if v>0)
            assert touching==entry['touching_selected_upland_components']
            selected.update(touching)
        if kind=='range' and len(saved.get('margin_native_index',[])):
            donors=np.unique(saved['margin_donor_range_component']).tolist()
            assert donors==entry['margin_donor_components']
            assert entry['margin_cells']==len(saved['margin_native_index'])
            selected.update(v for v in donors if v>0)
        if kind=='island_cap_stamp':
            contacts=[]
            for g in np.unique(groups[core&(typ==3)]):
                gm=core&(groups==g)
                around=ndimage.binary_dilation(gm,s8,iterations=2)
                contact=[int(v) for v in np.unique(labels[around]) if v>0]
                contacts.append(dict(group=int(g),cells=int(gm.sum()),contact_components=contact))
                selected.update(contact)
            assert contacts==entry['island_groups']
        assert sorted(selected)==[r['component'] for r in entry['records']]
        assert len(selected)==entry['selected_components']
        for row in entry['records']:
            b=row['bbox'];crop=[max(0,b[0]-1),min(h,b[1]+1),max(0,b[2]-1),min(w,b[3]+1)]
            sl=(slice(crop[0],crop[1]),slice(crop[2],crop[3]))
            local,n=ndimage.label(np.isin(cls[sl],classes),s8)
            seed=row['seed_native_index'];sy,sx=seed//w-crop[0],seed%w-crop[2]
            ident=local[sy,sx];assert ident>0
            mask=local==ident
            assert np.array_equal(mask,labels[sl]==row['component'])
            yy,xx=np.nonzero(mask)
            assert [int(yy.min()+crop[0]),int(yy.max()+crop[0]+1),int(xx.min()+crop[2]),int(xx.max()+crop[2]+1)]==b
            owned=owners[sl]>0;unowned=mask&~owned;held=covered[sl]&protected[sl]
            assert int(mask.sum())==row['cells'] and int((mask&owned).sum())==row['owned_cells']
            assert int((unowned&held).sum())==row['known_protected_unowned_cells']
            assert int((unowned&~held).sum())==row['unresolved_unowned_cells']
            assert int(unowned.sum())==row['unowned_cells']
            assert bool(covered[sl][mask].all())==row['all_stamp_cells_source_covered']
            assert np.unique(owners[sl][mask&owned]).tolist()==row['growth_regions']
        rows.append(dict(kind=kind,components=len(entry['records']),all_component_footprints_and_counts_exact=True))
        gc.collect()
    margin_ids=saved.get('margin_native_index',np.array([],np.int64))
    expected_margins=own&(cls==11)&(typ==0)&~pass_excluded
    assert np.array_equal(margin_ids,np.flatnonzero(expected_margins))
    if len(margin_ids):
        nearest=saved['margin_nearest_range_native_index'];labels=saved['range_labels']
        assert np.array_equal(labels.ravel()[nearest],saved['margin_donor_range_component']) and (cls.ravel()[nearest]==4).all()
        y,x=np.nonzero(cls==4);tree=cKDTree(np.column_stack((y,x)));del y,x
        samples=np.column_stack((margin_ids//w,margin_ids%w))
        distance,_=tree.query(samples,workers=1)
        actual=np.hypot(margin_ids//w-nearest//w,margin_ids%w-nearest%w)
        assert np.allclose(distance,actual,rtol=0,atol=1e-9)
        del tree,samples
    texture=candidate['texture'];step=support['driver_native_step_km']
    r_env=int(4*(10./step)+.5);r_amp=int(4*(12./step)+.5)
    assert texture['composed_radius_pixels']==r_env+r_amp
    guard=ndimage.binary_dilation(cls==5,iterations=3)|np.isin(cls,(7,9))
    targets=own&np.isin(typ,(1,2))&~guard
    assert np.array_equal(saved['packed_texture_targets'],np.packbits(targets,axis=1,bitorder='little'))
    # Two independently composed support expansions, versus the producer's one.
    context=ndimage.maximum_filter(targets,size=2*r_env+1,mode='constant',cval=0)
    context=ndimage.maximum_filter(context,size=2*r_amp+1,mode='constant',cval=0)
    assert np.array_equal(saved['packed_texture_support'],np.packbits(context,axis=1,bitorder='little'))
    assert np.array_equal(saved['texture_uncovered_index'],np.flatnonzero(context&~covered))
    assert int(context.sum())==texture['support_cells'] and int((context&~own).sum())==texture['unowned_context_cells']
    selected_groups=np.unique(groups[own&(typ>0)]).tolist()
    assert selected_groups==candidate['all_owned_upland_groups']
    reached=set(int(v) for v in selected_groups)
    while True:
        expanded=reached|{v for k in reached for v in support['group_dependency_graph'][str(k)]}
        if expanded==reached:break
        reached=expanded
    assert sorted(reached-set(core_groups.tolist()))==candidate['additional_required_fitting_groups']
    extra=np.setdiff1d(np.flatnonzero(own&(typ>0)),core_ids,assume_unique=True)
    assert np.array_equal(extra,saved['additional_owned_upland_index'])
    assert len(extra)==candidate['additional_owned_upland_cells']
    follow=own&transient&(typ==0)
    with np.load(bound(followers['payload']),allow_pickle=False) as f:
        original_followers=f['native_index']
        assert follow.ravel()[original_followers].all()
    extra_followers=np.setdiff1d(np.flatnonzero(follow),original_followers,assume_unique=True)
    assert np.array_equal(extra_followers,saved['additional_follower_native_index'])
    assert len(extra_followers)==candidate['additional_follower_cells']
    previous=load_json(bound(cfg['inputs']['previous_inventory']))
    with np.load(bound(previous['payload']),allow_pickle=False) as f:
        original_owners=f['owners'];original_mask=original_owners>0
        assert np.array_equal(owners[original_mask],original_owners[original_mask])
        for kind in candidate['components']:
            assert np.array_equal(saved[kind+'_labels'],f[kind+'_labels'])
            assert set(r['component'] for r in previous['components'][kind]['records']) <= set(r['component'] for r in candidate['components'][kind]['records'])
        original_ids=f['margin_native_index']
        positions=np.searchsorted(saved['margin_native_index'],original_ids)
        assert np.array_equal(saved['margin_native_index'][positions],original_ids)
        assert np.array_equal(saved['margin_nearest_range_native_index'][positions],f['margin_nearest_range_native_index'])
    with np.load(bound(cfg['inputs']['owned_columns_payload']),allow_pickle=False) as f:
        assert np.array_equal(f['native_index'],np.flatnonzero(owners))
        assert np.array_equal(f['initial_growth_region'],owners.ravel()[f['native_index']])
        for key,full in (('source_class',cls),('source_upland_type',typ),('source_upland_group',groups)):
            assert np.array_equal(f[key],full.ravel()[f['native_index']])
    unresolved=sum(r['unresolved_unowned_cells'] for k in ('lone','hill_stamp')
        for r in candidate['components'][k]['records']
        if r['component'] in candidate['components'][k]['touching_selected_upland_components'])
    assert unresolved==candidate['selected_upland_touching_stamp_unresolved_cells']
    assert (unresolved==0)==candidate['external_follower_class_component_coverage_complete']
    checks=dict(all126_owned_preparations_exact=len(membership['regions'])==126,all_owned_column_identities_exact=True,prior_global_component_ids_retained=True,prior_followers_retained=True,all_full_component_crops_exact=True,
        source_component_classes_exact_and_island_changes_explicit=True,
        complete_component_selection_exact=True,island_contacts_exact=True,remaining_group_closure_exact=True,
        all_margin_donors_at_global_minimum_distance=True,composed_texture_support_exact=True,
        missing_context_retained_exactly=True,all_owned_upland_groups_exact=True,
        no_complete_postfit_support_claimed=not candidate['actual_complete_postfit_support'])
    dest=report.parent/'CARRAND_POSTFIT_CONTEXT_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],components=rows,
        owned_cells=count,margin_cells=len(margin_ids),texture=texture,
        additional_required_fitting_groups=candidate['additional_required_fitting_groups'],
        selected_upland_touching_stamp_unresolved_cells=candidate['selected_upland_touching_stamp_unresolved_cells'],
        additional_follower_cells=len(extra_followers),actual_complete_postfit_support=False,whole_fits_complete=False,
        scope='Every selected global component independently relabelled on its complete crop; all nearest-range donors checked against a KD-tree minimum (ties retain the original EDT choice); source/prepared masks recovered; composed texture support independently reproduced. This is dependency inventory, not completed numerical context or fitted terrain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
