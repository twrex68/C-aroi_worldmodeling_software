"""Separate protection from actual original erosion-domain membership."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from export_carrand_fit_fields_v2 import native_source


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    heights=load_json(bound(cfg['inputs']['heights']));proof=load_json(bound(cfg['inputs']['heights_verified']))
    assert proof['passed'] and proof['inputs']['candidate']==cfg['inputs']['heights']
    plan=load_json(bound(cfg['inputs']['source_plan']));passes=load_json(bound(cfg['inputs']['held_passes']))
    with np.load(bound(heights['payload']),allow_pickle=False) as f:
        ids=f['native_index'];obs=f['observation_count'];hp=f['protected_observation_count'];cat=f['context_category']
    n=len(ids);a=dict(native_index=ids,observation_count=np.zeros(n,np.uint16),domain_observation_count=np.zeros(n,np.uint16),
        explicit_domain_observation_count=np.zeros(n,np.uint16),first_domain=np.zeros(n,bool),domain_conflict=np.zeros(n,bool),
        first_source_class=np.zeros(n,np.uint8),first_upland_type=np.zeros(n,np.uint8),first_upland_group=np.zeros(n,np.int32),
        source_label_conflict=np.zeros(n,bool))
    pos=np.full((7572,8192),-1,np.int32);pos.ravel()[ids]=np.arange(n,dtype=np.int32)
    rows=[]
    for row in plan['regions']:
        b=row['native_bbox'];src=native_source(load_json(bound(row['source'])),b,('cls','u_shape','lem_extra','upl_type','upl_group'))
        p=pos[b[0]:b[1],b[2]:b[3]];use=p>=0;ix=p[use]
        with np.load(bound(row['payloads']['secondary']),allow_pickle=False) as f:
            prot=f['driver_protect'];own=f['owned'];explicit='post_saddle_domain' in f.files
            rel=f['ps_rel'] if 'ps_rel' in f.files else np.zeros(prot.shape,bool)
            crest=f['ps_crest'] if 'ps_crest' in f.files else np.zeros(prot.shape,bool)
            spur=f['ps_spur'] if 'ps_spur' in f.files else np.zeros(prot.shape,bool)
            domain=((~prot&(src['u_shape']>0)&(np.isin(src['cls'],(4,5,6,11))|src['lem_extra']))|rel)&~crest&~spur&~prot
            mismatch=int(np.count_nonzero(domain!=f['post_saddle_domain'])) if explicit else 0
            contacts=[]
            if not explicit:
                assert row['initial_region'] in (4,12) and not any(k in f.files for k in ('ps_rel','ps_crest','ps_spur'))
                for r in passes['components']:
                    pb=r['padded_bbox']
                    if max(b[0],pb[0])<min(b[1],pb[1]) and max(b[2],pb[2])<min(b[3],pb[3]):contacts.append(r['label'])
            owner_outside=int(np.count_nonzero(own&~domain))
            assert not own[use].any()
        with np.load(bound(row['payloads']['primary']),allow_pickle=False) as f:
            nonzero_outside=int(np.count_nonzero((f['u']!=0)&~domain))
        d=domain[use];fresh=a['observation_count'][ix]==0
        a['first_domain'][ix[fresh]]=d[fresh]
        a['domain_conflict'][ix]|=(~fresh)&(a['first_domain'][ix]!=d)
        for key,source in (('first_source_class','cls'),('first_upland_type','upl_type'),('first_upland_group','upl_group')):
            v=src[source][use];a[key][ix[fresh]]=v[fresh]
            a['source_label_conflict'][ix]|=(~fresh)&(a[key][ix]!=v)
        a['observation_count'][ix]+=1;a['domain_observation_count'][ix]+=d.astype(np.uint16)
        a['explicit_domain_observation_count'][ix]+=int(explicit)
        rows.append(dict(initial_region=row['initial_region'],explicit_domain=explicit,full_preparation_cells=domain.size,
            explicit_mask_mismatches=mismatch,owned_cells_outside_domain=owner_outside,nonzero_prepared_u_outside_domain=nonzero_outside,
            missing_mask_held_pass_contacts=contacts,unowned_observations=len(ix),domain_observations=int(d.sum())))
    assert np.array_equal(obs,a['observation_count'])
    seen=obs>0;dc=a['domain_observation_count'];allout=seen&(dc==0);allin=seen&(dc==obs)
    a['domain_category']=np.select([~seen,a['domain_conflict'],allout,allin],[0,3,1,2],default=4).astype(np.uint8)
    counts=dict(required_unowned_cells=n,prepared_covered_cells=int(seen.sum()),uncovered_preparation_cells=int((~seen).sum()),
        outside_original_domain_in_every_cover=int(allout.sum()),inside_original_domain_in_every_cover=int(allin.sum()),
        domain_conflict_cells=int(a['domain_conflict'].sum()),source_label_conflict_cells=int(a['source_label_conflict'].sum()),
        held_and_outside_domain_cells=int((allout&(hp==obs)).sum()),unprotected_and_outside_domain_cells=int((allout&(hp==0)).sum()),
        unprotected_and_inside_domain_cells=int((allin&(hp==0)).sum()),original_height_category2_unprotected_cells=int((cat==2).sum()),
        total_prepared_observations=int(obs.astype(np.int64).sum()),explicit_mask_regions=sum(r['explicit_domain'] for r in rows))
    checks=dict(all126_preparations_classified=len(rows)==126,all124_saved_domain_masks_reconstructed=counts['explicit_mask_regions']==124 and all(r['explicit_mask_mismatches']==0 for r in rows),
        both_missing_masks_have_no_held_pass_contacts=all(not r['missing_mask_held_pass_contacts'] for r in rows),
        every_owned_cell_in_domain=all(r['owned_cells_outside_domain']==0 for r in rows),
        prepared_u_zero_outside_domain=all(r['nonzero_prepared_u_outside_domain']==0 for r in rows),
        height_coverage_exact=True,no_protection_as_domain_inference=True)
    payload=report.parent/'CARRAND_UNOWNED_DOMAIN_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**a)
    dest=report.parent/'CARRAND_UNOWNED_DOMAIN_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],counts=counts,regions=rows,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        fields={k:dict(dtype=v.dtype.str,cells=len(v)) for k,v in a.items()},
        category_codes={'uncovered':0,'outside_domain_every_cover':1,'inside_domain_every_cover':2,'domain_conflict':3,'unclassified':4},
        terminology_correction='Height survey v1 category2/all_movable_exact_height_cells means all-unprotected identical prepared heights. Only this domain survey determines original erosion-domain membership. The old arrays remain unchanged.',
        complete_numeric_context=False,whole_fits_complete=False,terrain_changed=False,new_erosion_admitted=False))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
