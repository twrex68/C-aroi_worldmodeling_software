"""Locate unresolved growth donors throughout the full texture support."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    context=load_json(bound(cfg['inputs']['postfit_context']))
    source=load_json(bound(cfg['inputs']['texture_source']))
    initial=load_json(bound(cfg['inputs']['initial_domain']))
    membership=load_json(bound(cfg['inputs']['membership']))
    with np.load(bound(context['payload']),allow_pickle=False) as f:
        owners=f['owners'];h,w=owners.shape
        support=np.unpackbits(f['packed_texture_support'],axis=1,count=w,bitorder='little').astype(bool)
        covered=np.unpackbits(f['packed_source_covered'],axis=1,count=w,bitorder='little').astype(bool)
        protected=np.unpackbits(f['packed_protected_in_every_covering_preparation'],axis=1,count=w,bitorder='little').astype(bool)
    with np.load(bound(initial['payload']),allow_pickle=False) as f:
        domain=np.unpackbits(f['packed_initial_source_domain'],axis=1,count=w,bitorder='little').astype(bool)
    labels,n=ndimage.label(ndimage.distance_transform_edt(~domain)<=4,np.ones((3,3),bool))
    assert n==len(initial['groups'])
    sizes=np.bincount(labels.ravel())
    for row in initial['groups']:
        assert sizes[row['label']]==row['cells'] and labels.ravel()[row['first']]==row['label']
    unowned=support&(owners==0)
    candidate=unowned&domain&~(covered&protected)
    postpass_additions=np.zeros((h,w),bool)
    for row in membership['regions']:
        prep=load_json(bound(row['preparation']));b=prep['native_bbox'];sl=(slice(*b[:2]),slice(*b[2:]))
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            if 'post_saddle_domain' not in f.files:continue
            postpass_additions[sl]|=f['post_saddle_domain']&~f['driver_protect']&unowned[sl]
    candidate|=postpass_additions
    with np.load(bound(source['payload']),allow_pickle=False) as f:
        new_ids=f['native_index'];new_candidate=f['pre_saddle_growth_candidate']
        assert len(new_ids)==source['required_cells'] and not covered.ravel()[new_ids].any()
        candidate.ravel()[new_ids]=new_candidate
    ids=np.flatnonzero(candidate);selected=np.unique(labels.ravel()[ids]);selected=selected[selected>0]
    current={r['initial_region'] for r in membership['regions']};rows=[]
    for ident in selected:
        row=next(r for r in initial['groups'] if r['label']==ident);b=row['bbox']
        sl=(slice(*b[:2]),slice(*b[2:]));full=(labels[sl]==ident)&domain[sl]
        yy,xx=np.nonzero(full)
        rows.append(dict(**row,source_domain_cells=int(full.sum()),required_unowned_texture_cells=int((candidate[sl]&(labels[sl]==ident)).sum()),
            intersects_existing_prepared_region=int(ident) in current,
            source_domain_bbox=[int(yy.min()+b[0]),int(yy.max()+b[0]+1),int(xx.min()+b[2]),int(xx.max()+b[2]+1)],
            proposed_source_buffer_bbox=[max(0,b[0]-20),min(h,b[1]+20),max(0,b[2]-20),min(w,b[3]+20)]))
    payload=report.parent/'CARRAND_TEXTURE_GROWTH_DEPENDENCIES_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_index=ids,initial_growth_region=labels.ravel()[ids],
        outside_original_source_coverage=~covered.ravel()[ids],post_saddle_addition=postpass_additions.ravel()[ids])
    checks=dict(entire_composed_context_scanned=int(unowned.sum())==context['texture']['unowned_context_cells'],
        initial_global_group_contract_reproduced=True,new_source_eligibility_exact=int(new_candidate.sum())==source['required_source_growth_candidates'],
        all_candidates_unowned=not owners.ravel()[ids].any(),all_candidates_in_texture_support=bool(support.ravel()[ids].all()))
    dest=report.parent/'CARRAND_TEXTURE_GROWTH_DEPENDENCIES_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),unowned_texture_context_cells=int(unowned.sum()),
        unresolved_growth_candidate_cells=len(ids),new_source_candidate_cells=int(new_candidate.sum()),
        candidates_without_initial_group=int((labels.ravel()[ids]==0).sum()),source_groups=rows,
        all_raw_context_ready=len(ids)==0,whole_fits_complete=False,
        scope='Conservative growth-donor inventory over every unowned texture-support cell. Reproduces the complete initial grouping, excludes cells protected in all covering preparations, includes saved post-saddle additions and current missing-source eligibility. Additional groups require full source/preparation/erosion/fitting admission; no source elevation substitutes for unfinished raw growth.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
