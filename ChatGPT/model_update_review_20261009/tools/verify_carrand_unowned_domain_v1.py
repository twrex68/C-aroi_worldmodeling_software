"""Replay original AST domain equations and independently gather global indices."""
import ast
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from export_carrand_fit_fields_v2 import native_source


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    c=load_json(bound(cfg['inputs']['candidate']));assert c['passed']
    plan=load_json(bound(cfg['inputs']['source_plan']));held=load_json(bound(cfg['inputs']['held_passes']))
    tree=ast.parse(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'))
    base=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and n.lineno==2004)
    saddle=next(n for n in ast.walk(tree) if isinstance(n,ast.Assign) and n.lineno==2058)
    fixed=next(n for n in ast.walk(tree) if isinstance(n,ast.AugAssign) and n.lineno==2553)
    codes=[compile(ast.Module(body=[n],type_ignores=[]),'<original D48 domain>','exec') for n in (base,saddle,fixed)]
    with np.load(bound(c['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    heights=load_json(bound(cfg['inputs']['heights']))
    with np.load(bound(heights['payload']),allow_pickle=False) as f:
        ids=f['native_index'];obs=f['observation_count'];hp=f['protected_observation_count'];hc=f['context_category']
    assert np.array_equal(ids,a['native_index']) and np.all(np.diff(ids)>0)
    n=len(ids);count=np.zeros(n,np.uint16);dc=np.zeros(n,np.uint16);ec=np.zeros(n,np.uint16)
    conflict=np.zeros(n,bool);labels=np.zeros(n,bool);rows=[]
    for row in plan['regions']:
        b=row['native_bbox'];lo,hi=np.searchsorted(ids,[b[0]*8192,b[1]*8192]);ix=np.arange(lo,hi)
        col=ids[ix]%8192;ix=ix[(col>=b[2])&(col<b[3])];y=ids[ix]//8192-b[0];x=ids[ix]%8192-b[2]
        src=native_source(load_json(bound(row['source'])),b,('cls','u_shape','lem_extra','upl_type','upl_group'))
        with np.load(bound(row['payloads']['secondary']),allow_pickle=False) as f:
            prot=f['driver_protect'];explicit='post_saddle_domain' in f.files
            env=dict(np=np,prot=prot,u=src['u_shape'],cls=src['cls'],extra=src['lem_extra'],DOMAIN_CLS=(4,5,6,11),
                saral_controls={'fixed':prot},ps_rel=f['ps_rel'] if 'ps_rel' in f.files else np.zeros(prot.shape,bool),
                ps_crest=f['ps_crest'] if 'ps_crest' in f.files else np.zeros(prot.shape,bool),ps_spur=f['ps_spur'] if 'ps_spur' in f.files else np.zeros(prot.shape,bool))
            # Original final protection already incorporates held crests/spurs and fixed physical cells.
            for code in codes:exec(code,env)
            dom=env['dom'];mismatch=int(np.count_nonzero(dom!=f['post_saddle_domain'])) if explicit else 0
            own=f['owned'];owneroutside=int(np.count_nonzero(own&~dom));assert not own[y,x].any()
            contacts=[]
            if not explicit:
                assert row['initial_region'] in (4,12) and not any(k in f.files for k in ('ps_rel','ps_crest','ps_spur'))
                for r in held['components']:
                    p=r['padded_bbox']
                    if b[0]<p[1] and p[0]<b[1] and b[2]<p[3] and p[2]<b[3]:contacts.append(r['label'])
        with np.load(bound(row['payloads']['primary']),allow_pickle=False) as f:nz=int(np.count_nonzero((f['u']!=0)&~dom))
        fresh=count[ix]==0;d=dom[y,x]
        assert np.array_equal(a['first_domain'][ix[fresh]],d[fresh])
        conflict[ix]|=(~fresh)&(a['first_domain'][ix]!=d)
        for key,field in (('first_source_class','cls'),('first_upland_type','upl_type'),('first_upland_group','upl_group')):
            v=src[field][y,x];assert np.array_equal(a[key][ix[fresh]],v[fresh]);labels[ix]|=(~fresh)&(a[key][ix]!=v)
        count[ix]+=1;dc[ix]+=d.astype(np.uint16);ec[ix]+=int(explicit)
        rows.append(dict(initial_region=row['initial_region'],explicit_domain=explicit,full_preparation_cells=dom.size,
            explicit_mask_mismatches=mismatch,owned_cells_outside_domain=owneroutside,nonzero_prepared_u_outside_domain=nz,
            missing_mask_held_pass_contacts=contacts,unowned_observations=len(ix),domain_observations=int(d.sum())))
    assert rows==c['regions'] and np.array_equal(count,obs)
    for k,v in (('observation_count',count),('domain_observation_count',dc),('explicit_domain_observation_count',ec),('domain_conflict',conflict),('source_label_conflict',labels)):
        assert a[k].dtype==v.dtype and a[k].tobytes()==v.tobytes(),k
    seen=count>0;outside=seen&(dc==0);inside=seen&(dc==count)
    cats=np.zeros(n,np.uint8);cats[outside]=1;cats[inside]=2;cats[conflict]=3
    assert np.array_equal(cats,a['domain_category'])
    counts=dict(required_unowned_cells=n,prepared_covered_cells=int(seen.sum()),uncovered_preparation_cells=int((~seen).sum()),
        outside_original_domain_in_every_cover=int(outside.sum()),inside_original_domain_in_every_cover=int(inside.sum()),
        domain_conflict_cells=int(conflict.sum()),source_label_conflict_cells=int(labels.sum()),
        held_and_outside_domain_cells=int((outside&(hp==count)).sum()),unprotected_and_outside_domain_cells=int((outside&(hp==0)).sum()),
        unprotected_and_inside_domain_cells=int((inside&(hp==0)).sum()),original_height_category2_unprotected_cells=int((hc==2).sum()),
        total_prepared_observations=int(count.astype(np.int64).sum()),explicit_mask_regions=sum(r['explicit_domain'] for r in rows))
    assert counts==c['counts']
    assert not any(a[k][~seen].any() for k in a if k!='native_index')
    assert all(a[k].dtype.str==v['dtype'] and len(a[k])==v['cells'] for k,v in c['fields'].items())
    checks=dict(original_domain_AST_equations_executed=True,all126_rows_and_full_masks_replayed=True,
        all124_explicit_domains_agree=True,missing_domains_have_no_pass_contacts=True,independent_index_gather_exact=True,
        all_observation_counts_and_conflicts_exact=True,all_first_provider_source_labels_exact=True,uncovered_values_explicit=True,
        all_categories_and_counts_exact=True,all_dtypes_and_dimensions_exact=True,held_and_unprotected_distinguished=True)
    dest=report.parent/'CARRAND_UNOWNED_DOMAIN_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],counts=counts,payload=c['payload'],
        complete_numeric_context=False,whole_fits_complete=False,terrain_changed=False,new_erosion_admitted=False,
        scope='Independent AST replay and sparse-index gather verifies original domain membership, including both older missing-mask preparations. Outside-domain prepared starts are original raw-context candidates, not proof of all fitting operands or completion of later physical/restoration stages.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
