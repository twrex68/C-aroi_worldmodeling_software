"""Preserve every owned prepared height, ceiling and optional fit reference."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values(): bound(r)
    ack=load_json(bound(cfg['inputs']['boundary_ack']))
    assert ack['controller_pid']==cfg['controller_pid'] and not ack['worker_active']
    assert ack['hold']==cfg['inputs']['boundary_hold']
    plan=load_json(bound(cfg['inputs']['plan']))
    assert plan['passed'] and plan['expected_regions']==126 and plan['expected_owned_cells']==7098556
    w=plan['native_shape'][1]
    parts={k:[] for k in plan['fields']};rows=[]
    for row in plan['regions']:
        prep=load_json(bound(row['preparation']))
        assert prep['passed'] and prep['full_driver_prepared'] and prep['payloads']==row['payloads']
        b=row['native_bbox'];shape=(b[1]-b[0],b[3]-b[2])
        with np.load(bound(row['payloads']['secondary']),allow_pickle=False) as f:
            own=f['owned'];protect=f['driver_protect']
            assert own.shape==shape and own.dtype==bool and not protect[own].any()
            assert int(own.sum())==row['owned_cells']
            y,x=np.nonzero(own);n=len(y)
            present='zs_fit' in f.files
            fit=np.full(n,np.nan,np.float64)
            fit_dtype=None
            if present:
                raw=f['zs_fit'][own];fit_dtype=raw.dtype.str
                assert np.can_cast(raw.dtype,np.float64,casting='safe') and np.isfinite(raw).all()
                fit[:]=raw
                assert np.array_equal(fit.astype(raw.dtype),raw)
            assert present==('zs_fit' in row['field_metadata']['secondary'])
        with np.load(bound(row['payloads']['primary']),allow_pickle=False) as f:
            start=f['zs'][own];ceiling=f['ceil'][own]
            assert start.dtype==np.float32 and np.isfinite(start).all()
            assert np.can_cast(ceiling.dtype,np.float64,casting='safe')
            assert not (np.isnan(ceiling)|np.isneginf(ceiling)).any()
            assert np.array_equal(ceiling.astype(np.float64).astype(ceiling.dtype),ceiling)
        data=dict(native_index=(y+b[0]).astype(np.int64)*w+x+b[2],
            initial_growth_region=np.full(n,row['initial_region'],np.int16),
            prepared_start_m=start,prepared_ceiling_m=ceiling.astype(np.float64),
            fit_reference_m=fit,fit_reference_present=np.full(n,present,bool))
        for k,v in data.items():parts[k].append(v)
        rows.append(dict(initial_region=row['initial_region'],owned_cells=n,preparation=row['preparation'],
            payloads=row['payloads'],fit_reference_present=present,
            source_dtypes=dict(zs=start.dtype.str,ceil=ceiling.dtype.str,zs_fit=fit_dtype)))
        del own,protect,y,x,data,start,ceiling,fit
    values={k:np.concatenate(v) for k,v in parts.items()};del parts
    order=np.argsort(values['native_index'],kind='stable')
    values={k:v[order] for k,v in values.items()};del order
    ids=values['native_index'];assert len(ids)==plan['expected_owned_cells'] and np.all(np.diff(ids)>0)
    assert ids[0]>=0 and ids[-1]<int(np.prod(plan['native_shape']))
    payload=report.parent/'CARRAND_PREPARED_HEIGHT_COLUMNS_v1.npz'
    with payload.open('xb') as stream:np.savez_compressed(stream,**values)
    checks=dict(all126_regions_present=len(rows)==126,all7098556_original_owned_cells_unique=True,
        protected_cells_never_owned=True,all_present_values_lossless=True,
        optional_fit_reference_presence_explicit=True,no_absent_reference_substitution=True,
        output_within_budget=payload.stat().st_size<240*1048576)
    dest=report.parent/'CARRAND_PREPARED_HEIGHT_COLUMNS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        fields={k:dict(dtype=v.dtype.str,cells=len(v)) for k,v in values.items()},
        native_shape=plan['native_shape'],regions=rows,owned_cells=len(ids),
        fit_reference_present_cells=int(values['fit_reference_present'].sum()),
        absent_fit_reference_regions=[r['initial_region'] for r in rows if not r['fit_reference_present']],
        prepared_height_columns_complete=True,raw_growth_complete=False,whole_fits_complete=False,
        scope='Unmodified owned prepared input columns only. Explicit absent fit references are NaN with false availability and cannot stand in for terrain. Unowned context, other prepared fields, terminal growth and actual whole fitting remain separate.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
