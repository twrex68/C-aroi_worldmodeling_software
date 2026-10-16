"""Export lossless remaining owned fitting columns with explicit availability."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from export_carrand_fit_fields_v2 import native_source


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    ack=load_json(bound(cfg['inputs']['boundary_ack']))
    assert ack['controller_pid']==cfg['controller_pid'] and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    plan=load_json(bound(cfg['inputs']['plan']));pack=cfg['column_pack'];fields=plan['packs'][pack]
    assert plan['passed'] and plan['expected_regions']==126
    w=plan['native_shape'][1];parts={};rows=[]
    for row in plan['regions']:
        prep=load_json(bound(row['preparation']));assert prep['passed'] and prep['full_driver_prepared']
        b=row['native_bbox']
        with np.load(bound(row['payloads']['secondary']),allow_pickle=False) as f:
            own=f['owned'];assert own.dtype==bool and int(own.sum())==row['owned_cells']
            assert not f['driver_protect'][own].any()
            y,x=np.nonzero(own);n=len(y)
            values=dict(native_index=(y+b[0]).astype(np.int64)*w+x+b[2],initial_growth_region=np.full(n,row['initial_region'],np.int16))
            original={};presence={}
            if pack=='secondary':
                for field in fields:
                    key=field['source'];presence[key]=key in f.files
                    assert presence[key]==(key in row['secondary_field_metadata'])
                    if presence[key]:original[key]=f[key][own]
        if pack!='secondary':
            doc=load_json(bound(row['source']))
            source=native_source(doc,b,[f['source'] for f in fields])
            original={key:val[own] for key,val in source.items()};del source
            presence={field['source']:True for field in fields}
        bits=np.zeros(n,np.uint8);dtypes={}
        for i,field in enumerate(fields):
            key,out,dt=field['source'],field['output'],np.dtype(field['dtype'])
            dtypes[key]=original[key].dtype.str if presence[key] else None
            if presence[key]:
                a=original[key];assert np.can_cast(a.dtype,dt,casting='safe'),(row['initial_region'],key,a.dtype,dt)
                converted=a.astype(dt)
                assert np.array_equal(converted.astype(a.dtype).view(np.uint8),a.view(np.uint8)),key
                values[out]=converted;bits|=np.uint8(1<<i)
            else:
                values[out]=np.full(n,False if dt.kind=='b' else np.nan,dt)
        if pack=='secondary':values['field_presence_bits']=bits
        for k,a in values.items():parts.setdefault(k,[]).append(a)
        rows.append(dict(initial_region=row['initial_region'],owned_cells=n,preparation=row['preparation'],
            source=row['source'],presence=presence,original_dtypes=dtypes))
        del own,y,x,original,values,bits
    values={k:np.concatenate(parts[k]) for k in parts};del parts
    order=np.argsort(values['native_index'],kind='stable');values={k:a[order] for k,a in values.items()};del order
    ids=values['native_index'];assert len(ids)==7098556 and np.all(np.diff(ids)>0)
    heights=load_json(bound(cfg['inputs']['height_columns_verified']))
    with np.load(bound(heights['payload']),allow_pickle=False) as f:
        assert np.array_equal(ids,f['native_index']) and np.array_equal(values['initial_growth_region'],f['initial_growth_region'])
    payload=report.parent/('CARRAND_FIT_COLUMNS_'+pack.upper()+'_v1.npz')
    with payload.open('xb') as stream:np.savez_compressed(stream,**values)
    checks=dict(all126_preparations_present=len(rows)==126,complete_owned_identity_matches_height_export=True,
        all_present_values_lossless=True,optional_presence_explicit=True,source_fields_never_fabricated=True,
        no_protected_ownership=True,output_within_budget=payload.stat().st_size<250*1048576)
    dest=report.parent/('CARRAND_FIT_COLUMNS_'+pack.upper()+'_v1.json')
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],column_pack=pack,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        fields={k:dict(dtype=a.dtype.str,cells=len(a)) for k,a in values.items()},field_order=fields,
        regions=rows,owned_cells=len(ids),owned_columns_exported=True,complete_fitting_state=False,whole_fits_complete=False,
        scope='Exact original owned fitting controls. Optional unavailable fields retain explicit presence bits; placeholders are not terrain values or global branch selections. Unowned context and complete original component/pass records remain required.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
