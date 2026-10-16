"""Independent whole-sheet EDT topology and active-context dependency checks."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    c=load_json(bound(cfg['inputs']['candidate']));assert c['passed']
    with np.load(bound(c['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    old=load_json(bound(cfg['inputs']['covered_domain']));new=load_json(bound(cfg['inputs']['postsaddle']));ids=a['native_index']
    seen=np.zeros(len(ids),bool)
    for doc,stage in ((old,1),(new,2)):
        with np.load(bound(doc['payload']),allow_pickle=False) as f:
            use=f['domain_category']==2 if stage==1 else f['post_saddle_domain'];v=f['native_index'][use];ix=np.searchsorted(ids,v)
            assert np.array_equal(ids[ix],v) and not seen[ix].any() and (a['source_stage'][ix]==stage).all();seen[ix]=True
            for target,key in (('source_group','first_upland_group' if stage==1 else 'upl_group'),('source_type','first_upland_type' if stage==1 else 'upl_type'),('source_class','first_source_class' if stage==1 else 'cls')):
                assert np.array_equal(a[target][ix],f[key][use])
            assert np.array_equal(a['pass_released'][ix],np.zeros(len(v),bool) if stage==1 else f['ps_rel'][use])
    assert seen.all() and len(ids)==504803 and np.all(np.diff(ids)>0)
    initial=load_json(bound(cfg['inputs']['initial_domain']));h,w=initial['native_shape']
    with np.load(bound(initial['payload']),allow_pickle=False) as f:dom=np.unpackbits(f['packed_initial_source_domain'],axis=1,count=w,bitorder='little').astype(bool)
    # EDT supplies a genuinely separate construction of the radius-four support.
    near=ndi.distance_transform_edt(~dom)<=4;lab,n=ndi.label(near,np.ones((3,3),bool));del near
    assert np.array_equal(lab.ravel()[ids],a['initial_growth_region']) and np.array_equal(dom.ravel()[ids],a['initial_source_domain_member'])
    records={r['label']:r for r in initial['groups']};assert len(records)==n
    counts=np.bincount(lab.ravel(),minlength=n+1);domaincounts=np.bincount(lab[dom],minlength=n+1)
    for ident,sl in enumerate(ndi.find_objects(lab),1):
        r=records[ident];assert [sl[0].start,sl[0].stop,sl[1].start,sl[1].stop]==r['bbox'] and counts[ident]==r['cells']
        assert int(lab.ravel()[r['first']])==ident
    held=load_json(bound(cfg['inputs']['held_passes']));pass_rows=[];yy,xx=ids//w,ids%w
    for p in held['components']:
        b=p['padded_bbox'];pad=[max(0,b[0]-4),min(h,b[1]+4),max(0,b[2]-4),min(w,b[3]+4)]
        members=sorted(set(int(k) for k in lab[pad[0]:pad[1],pad[2]:pad[3]].ravel())-{0})
        hit=(b[0]<=yy)&(yy<b[1])&(b[2]<=xx)&(xx<b[3])
        pass_rows.append(dict(pass_label=p['label'],group_contact_bbox=pad,possible_initial_regions=members,active_context_cells=int(hit.sum())))
    assert pass_rows==c['all_pass_contacts']
    # Undirected region/pass graph, reached by an independent frontier walk.
    graph={('region',i):set() for i in records}
    for p in pass_rows:
        pk=('pass',p['pass_label']);graph[pk]=set()
        for i in p['possible_initial_regions']:graph[pk].add(('region',i));graph[('region',i)].add(pk)
    for p in pass_rows:
        b=p['group_contact_bbox']
        for q in pass_rows:
            d=q['group_contact_bbox']
            if b[0]<d[1] and d[0]<b[1] and b[2]<d[3] and d[2]<b[3]:graph[('pass',p['pass_label'])].add(('pass',q['pass_label']))
    direct=sorted(set(int(k) for k in a['initial_growth_region'])-{0});visited={('region',i) for i in direct}|{('pass',p['pass_label']) for p in pass_rows if p['active_context_cells']}
    todo=list(visited)
    while todo:
        for node in graph[todo.pop()]-visited:visited.add(node);todo.append(node)
    reached=sorted(i for kind,i in visited if kind=='region');passes=sorted(i for kind,i in visited if kind=='pass')
    assert direct==c['direct_regions'] and reached==c['required_initial_regions'] and passes==c['required_passes']
    source_plan=load_json(bound(cfg['inputs']['source_plan']));existing={r['initial_region'] for r in source_plan['regions']};rows=[]
    for i in reached:
        r=records[i];b=r['bbox'];use=a['initial_growth_region']==i;pad=[max(0,b[0]-24),min(h,b[1]+24),max(0,b[2]-24),min(w,b[3]+24)]
        rows.append(dict(**r,initial_source_domain_cells=int(domaincounts[i]),active_context_cells=int(use.sum()),
            from_existing_preparation=int((use&(a['source_stage']==1)).sum()),from_recovered_source=int((use&(a['source_stage']==2)).sum()),
            already_registered_owner_region=i in existing,source_buffer_bbox=pad,source_buffer_cells=(pad[1]-pad[0])*(pad[3]-pad[2]),
            groups=np.unique(a['source_group'][use]).tolist(),possible_held_passes=[p['pass_label'] for p in pass_rows if p['pass_label'] in passes and i in p['possible_initial_regions']]))
    assert rows==c['source_regions'] and sorted(set(reached)-existing)==c['additional_initial_regions']
    inventory=load_json(bound(cfg['inputs']['inventory']))
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:assert not f['owners'].ravel()[ids].any()
    assert (a['initial_source_domain_member']|a['pass_released']).all() and ((a['initial_growth_region']>0)|a['pass_released']).all()
    metrics=dict(active_unowned_cells=len(ids),covered_prepared_cells=int((a['source_stage']==1).sum()),recovered_postsaddle_cells=int((a['source_stage']==2).sum()),
        initially_unmapped_released_cells=int((a['initial_growth_region']==0).sum()),direct_initial_regions=len(direct),conservative_initial_regions=len(reached),
        additional_initial_regions=len(set(reached)-existing),already_registered_initial_regions=len(set(reached)&existing),
        conservative_complete_initial_domain_cells=sum(r['initial_source_domain_cells'] for r in rows))
    assert metrics==c['counts']
    checks=dict(all_active_context_identities_source_columns_exact=True,complete_initial_topology_independent_edt=True,
        original_regions_and_native_members_exact=True,only_original_pass_releases_outside_initial_domain=True,
        all_conservative_pass_contacts_exact=True,independent_graph_frontier_closure_exact=True,
        complete_region_records_and_counts_exact=True,no_owner_duplicated=True,no_extra_erosion_admitted=not c['new_erosion_admitted'])
    dest=report.parent/'CARRAND_CONTEXT_GROWTH_DEPENDENCIES_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],counts=metrics,source_regions=rows,additional_initial_regions=c['additional_initial_regions'],
        required_passes=passes,payload=c['payload'],actual_growth_component_closure=False,source_preparation_complete=False,new_erosion_admitted=False,whole_fits_complete=False))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
