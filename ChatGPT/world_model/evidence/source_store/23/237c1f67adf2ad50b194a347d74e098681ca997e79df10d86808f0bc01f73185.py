"""Assemble exact saved pass records; inventory current spatial dependencies."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_held_saddles_v1 import digest


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));assert plan['passed']
    arrays={};rows=[]
    for source in plan['sources']:
        geo=load_json(bound(source['geometry']));app=load_json(bound(source['application']))
        proof=load_json(bound(source['verification']))
        assert proof['passed'] and proof['inputs']['saddle_application']==source['application']
        applied={r['global_label']:r for r in app['shaped_records']}
        with np.load(bound(geo['payload']),allow_pickle=False) as g,np.load(bound(app['payload']),allow_pickle=False) as a:
            for original in geo['records']:
                label=original['global_label'];fields=dict(original['fields']);meta=dict(original['metadata'])
                for names in fields.values():
                    for name in names if isinstance(names,list) else [names]:
                        assert name not in arrays;arrays[name]=g[name]
                if meta['skip'] is None:
                    saved=applied[label];assert saved['bbox']==meta['bbox']
                    for key,sourcekey in (('z0','z0'),('rel','released')):
                        name=f'pass_{label:03d}_{key}';assert name not in arrays
                        arrays[name]=a[saved[sourcekey]];fields[key]=name
                    meta['rim_held_px']=saved['rim_held_cells']
                    assert np.array_equal(arrays[fields['rel']],arrays[fields['cx']]&~arrays[fields['crest']])
                rows.append(dict(global_label=label,source_region=source['region'],source_local_id=meta['id'],
                    metadata=meta,fields=fields))
    rows.sort(key=lambda r:r['global_label']);assert [r['global_label'] for r in rows]==plan['available_global_labels']
    inventory=load_json(bound(plan['inputs']['component_inventory']))
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:
        owners=f['owners'];required=owners>0
        required |= np.unpackbits(f['packed_texture_support'],axis=1,count=8192,bitorder='little').astype(bool)
        for kind in ('range','lone','hill_stamp'):
            labels=f[kind+'_labels'];selected=[r['component'] for r in inventory['components'][kind]['records']]
            required |= np.isin(labels,selected)
    held=load_json(bound(plan['inputs']['held_passes']));contacts=[]
    for component in held['components']:
        b=component['padded_bbox'];sl=(slice(*b[:2]),slice(*b[2:]))
        n=int(required[sl].sum())
        if n:contacts.append(dict(global_label=component['label'],bbox=b,required_support_cells=n,
            records_available=component['label'] in plan['available_global_labels'],below_size_threshold=component['below_driver_size_threshold']))
    missing=[r['global_label'] for r in contacts if not r['records_available']]
    path=report.parent/'CARRAND_POSTFIT_PASS_RECORDS_v1.npz'
    with path.open('xb') as f:np.savez_compressed(f,**arrays)
    fieldmeta={k:dict(dtype=v.dtype.str,shape=list(v.shape),sha256=digest(v)) for k,v in arrays.items()}
    checks=dict(all_retained_candidate_records_present=len(rows)==len(plan['available_global_labels']),
        all_retained_shaped_records_present=sum(r['metadata']['skip'] is None for r in rows)==len(plan['available_shaped_labels']),
        global_order_retained=True,original_geometry_and_saddle_values_retained=True,
        current_spatial_support_measured=True,within_output_limit=path.stat().st_size<200*1048576)
    dest=report.parent/'CARRAND_POSTFIT_PASS_RECORDS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],plan=cfg['inputs']['plan'],
        records=rows,fields=fieldmeta,payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path)),
        candidate_count=len(rows),shaped_count=sum(r['metadata']['skip'] is None for r in rows),
        current_support_cells=int(required.sum()),pass_contacts=contacts,missing_current_support_labels=missing,
        current_component_texture_pass_coverage_complete=not missing,
        final_lone_neighborhood_coverage_verified=False,independent_record_replay=False,pass_fitting_complete=False,whole_fits_complete=False,
        scope='Original complete geometry plus saved seeded saddle state, in global order, ready for an explicit containing-frame reader. Coverage concerns current owners, complete selected stamp footprints and texture support only. No fitted terrain or final lone influence closure is claimed.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
