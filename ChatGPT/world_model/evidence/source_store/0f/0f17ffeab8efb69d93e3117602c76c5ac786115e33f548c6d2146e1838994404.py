"""Map every active unowned context cell to complete original source regions."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    initial=load_json(bound(cfg['inputs']['initial_domain']));old=load_json(bound(cfg['inputs']['covered_domain']));new=load_json(bound(cfg['inputs']['postsaddle']))
    with np.load(bound(old['payload']),allow_pickle=False) as f:
        use=f['domain_category']==2;parts=[dict(native_index=f['native_index'][use],source_group=f['first_upland_group'][use],source_type=f['first_upland_type'][use],
            source_class=f['first_source_class'][use],source_stage=np.ones(int(use.sum()),np.uint8),pass_released=np.zeros(int(use.sum()),bool))]
    with np.load(bound(new['payload']),allow_pickle=False) as f:
        use=f['post_saddle_domain'];parts.append(dict(native_index=f['native_index'][use],source_group=f['upl_group'][use],source_type=f['upl_type'][use],
            source_class=f['cls'][use],source_stage=np.full(int(use.sum()),2,np.uint8),pass_released=f['ps_rel'][use]))
    a={k:np.concatenate([p[k] for p in parts]) for k in parts[0]};order=np.argsort(a['native_index']);a={k:v[order] for k,v in a.items()}
    ids=a['native_index'];assert len(ids)==504803 and np.all(np.diff(ids)>0)
    inventory=load_json(bound(cfg['inputs']['inventory']))
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:assert not f['owners'].ravel()[ids].any()
    h,w=initial['native_shape']
    with np.load(bound(initial['payload']),allow_pickle=False) as f:domain=np.unpackbits(f['packed_initial_source_domain'],axis=1,count=w,bitorder='little').astype(bool)
    yy,xx=np.mgrid[-4:5,-4:5];near=ndi.binary_dilation(domain,structure=yy*yy+xx*xx<=16);labels,n=ndi.label(near,np.ones((3,3),bool));del near
    records={r['label']:r for r in initial['groups']};assert n==len(records)
    counts=np.bincount(labels.ravel(),minlength=n+1);source_counts=np.bincount(labels[domain],minlength=n+1)
    objects=ndi.find_objects(labels)
    for ident,sl in enumerate(objects,1):
        b=[sl[0].start,sl[0].stop,sl[1].start,sl[1].stop];r=records[ident]
        first=sl[0].start*w+sl[1].start+int(np.flatnonzero(labels[sl[0].start,sl[1]]==ident)[0])
        assert b==r['bbox'] and r['first']==first and r['cells']==int(counts[ident])
    a['initial_growth_region']=labels.ravel()[ids];a['initial_source_domain_member']=domain.ravel()[ids]
    assert np.all(a['initial_source_domain_member']|a['pass_released'])
    assert np.all((a['initial_growth_region']>0)|a['pass_released'])
    held=load_json(bound(cfg['inputs']['held_passes']));pass_rows=[]
    for r in held['components']:
        b=r['padded_bbox'];b4=[max(0,b[0]-4),min(h,b[1]+4),max(0,b[2]-4),min(w,b[3]+4)]
        contacts=[int(k) for k in np.unique(labels[b4[0]:b4[1],b4[2]:b4[3]]) if k]
        hit=(ids//w>=b[0])&(ids//w<b[1])&(ids%w>=b[2])&(ids%w<b[3])
        pass_rows.append(dict(pass_label=r['label'],group_contact_bbox=b4,possible_initial_regions=contacts,active_context_cells=int(hit.sum())))
    direct=set(int(x) for x in a['initial_growth_region'] if x);reached=set(direct);selected={p['pass_label'] for p in pass_rows if p['active_context_cells']}
    while True:
        before=(len(reached),len(selected))
        for p in pass_rows:
            b=p['group_contact_bbox'];touch=bool(reached&set(p['possible_initial_regions'])) or p['pass_label'] in selected
            touch|=any(b[0]<q['group_contact_bbox'][1] and q['group_contact_bbox'][0]<b[1] and b[2]<q['group_contact_bbox'][3] and q['group_contact_bbox'][2]<b[3] for q in pass_rows if q['pass_label'] in selected)
            if touch:reached.update(p['possible_initial_regions']);selected.add(p['pass_label'])
        if before==(len(reached),len(selected)):break
    source_plan=load_json(bound(cfg['inputs']['source_plan']));existing={r['initial_region'] for r in source_plan['regions']};rows=[]
    for ident in sorted(reached):
        r=records[ident];b=r['bbox'];use=a['initial_growth_region']==ident
        pad=[max(0,b[0]-24),min(h,b[1]+24),max(0,b[2]-24),min(w,b[3]+24)]
        rows.append(dict(**r,initial_source_domain_cells=int(source_counts[ident]),active_context_cells=int(use.sum()),
            from_existing_preparation=int((use&(a['source_stage']==1)).sum()),from_recovered_source=int((use&(a['source_stage']==2)).sum()),
            already_registered_owner_region=ident in existing,source_buffer_bbox=pad,source_buffer_cells=(pad[1]-pad[0])*(pad[3]-pad[2]),
            groups=np.unique(a['source_group'][use]).tolist(),possible_held_passes=[p['pass_label'] for p in pass_rows if p['pass_label'] in selected and ident in p['possible_initial_regions']]))
    payload=report.parent/'CARRAND_CONTEXT_GROWTH_DEPENDENCIES_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**a)
    metrics=dict(active_unowned_cells=len(ids),covered_prepared_cells=int((a['source_stage']==1).sum()),recovered_postsaddle_cells=int((a['source_stage']==2).sum()),
        initially_unmapped_released_cells=int((a['initial_growth_region']==0).sum()),direct_initial_regions=len(direct),conservative_initial_regions=len(reached),
        additional_initial_regions=len(reached-existing),already_registered_initial_regions=len(reached&existing),
        conservative_complete_initial_domain_cells=sum(r['initial_source_domain_cells'] for r in rows))
    checks=dict(complete504803_active_unowned_cells_once=True,no_existing_owner_duplicated=True,full_initial_topology_exact=True,
        every_noninitial_domain_cell_original_pass_release=True,all_unmapped_cells_original_pass_release=True,
        complete_conservative_pass_contacts_closed=True,all_complete_source_region_records_retained=True,no_erosion_admission=True)
    dest=report.parent/'CARRAND_CONTEXT_GROWTH_DEPENDENCIES_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],counts=metrics,source_regions=rows,
        direct_regions=sorted(direct),required_initial_regions=sorted(reached),additional_initial_regions=sorted(reached-existing),
        all_pass_contacts=pass_rows,required_passes=sorted(selected),payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        actual_growth_component_closure=False,source_preparation_complete=False,new_erosion_admitted=False,whole_fits_complete=False,
        scope='Exact active unowned identities mapped to full original source regions, with conservative held-pass contact closure. Original-source components precede physical exclusions and actual saddle splits/joins; no extra erosion ownership or whole-group fitting closure is claimed.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
