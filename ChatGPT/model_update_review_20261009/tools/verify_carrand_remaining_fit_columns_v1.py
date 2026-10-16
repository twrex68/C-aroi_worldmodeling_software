"""Independently gather original fields by global native indices, all owners."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def exact(a,b):
    return a.dtype==b.dtype and a.shape==b.shape and np.array_equal(a.view(np.uint8),b.view(np.uint8))


def source_by_index(doc,b,own,ids,keys):
    """Independent source gather, without the producer's crop assembler."""
    sb=doc['native_bbox']
    if doc.get('payload'):
        with np.load(bound(doc['payload']),allow_pickle=False) as f:
            y,x=np.nonzero(own);y+=b[0]-sb[0];x+=b[2]-sb[2]
            assert list(f['native_bbox'])==sb
            return {key:f[key][y,x] for key in keys}
    source=load_json(bound(doc['inputs']['movable_source']))
    seen=np.zeros(len(ids),bool);out={}
    for tile in source['tiles']+doc['background_tiles']:
        with np.load(bound(tile['payload']),allow_pickle=False) as f:
            tid=f['native_index'];pos=np.searchsorted(ids,tid)
            use=(pos<len(ids))
            use[use]&=ids[pos[use]]==tid[use]
            if not use.any():continue
            dest=pos[use];assert not seen[dest].any();seen[dest]=True
            for key in keys:
                a=f[key][use]
                if key not in out:out[key]=np.empty(len(ids),a.dtype)
                assert out[key].dtype==a.dtype;out[key][dest]=a
    assert seen.all()
    return out


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    ack=load_json(bound(cfg['inputs']['boundary_ack']))
    assert ack['controller_pid']==cfg['controller_pid'] and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    plan=load_json(bound(cfg['inputs']['plan']));c=load_json(bound(cfg['inputs']['candidate']))
    assert c['passed'] and c['owned_columns_exported'] and c['inputs']['plan']==cfg['inputs']['plan']
    pack=cfg['column_pack'];assert c['column_pack']==pack
    fields=plan['packs'][pack];w=plan['native_shape'][1]
    with np.load(bound(c['payload']),allow_pickle=False) as f:values={k:f[k] for k in f.files}
    ids=values['native_index'];assert len(ids)==7098556 and np.all(np.diff(ids)>0)
    seen=np.zeros(len(ids),bool);rows=[];records={r['initial_region']:r for r in c['regions']}
    assert len(records)==126
    for row in plan['regions']:
        prep=load_json(bound(row['preparation']));assert prep['passed'] and prep['full_driver_prepared']
        b=row['native_bbox']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            own=f['owned'];y,x=np.nonzero(own);expected=(y+b[0]).astype(np.int64)*w+x+b[2]
            pos=np.searchsorted(ids,expected);assert (pos<len(ids)).all() and np.array_equal(ids[pos],expected)
            assert not seen[pos].any() and not f['driver_protect'][own].any()
            if pack=='secondary':original={q['source']:f[q['source']][own] for q in fields if q['source'] in f.files}
        if pack!='secondary':original=source_by_index(load_json(bound(row['source'])),b,own,expected,[q['source'] for q in fields])
        bit=0;record=records[row['initial_region']]
        assert record['source']==row['source'] and record['preparation']==row['preparation']
        for i,q in enumerate(fields):
            key=q['source'];present=key in original;got=values[q['output']][pos]
            assert record['presence'][key]==present
            if present:
                a=original[key];assert record['original_dtypes'][key]==a.dtype.str
                assert np.can_cast(a.dtype,got.dtype,casting='safe')
                assert exact(got,a.astype(got.dtype)) and exact(got.astype(a.dtype),a)
                bit|=1<<i
            else:
                assert pack=='secondary' and record['original_dtypes'][key] is None
                assert not got.any() if got.dtype.kind=='b' else np.isnan(got).all()
        if pack=='secondary':assert (values['field_presence_bits'][pos]==bit).all()
        assert (values['initial_growth_region'][pos]==row['initial_region']).all()
        assert len(pos)==record['owned_cells']==row['owned_cells']
        seen[pos]=True;rows.append(dict(initial_region=row['initial_region'],owned_cells=len(pos),
            passed=True,original_fields_bit_exact=True,availability_exact=True,ownership_exact=True))
    assert seen.all()
    h=load_json(bound(cfg['inputs']['height_columns_verified']))
    with np.load(bound(h['payload']),allow_pickle=False) as f:
        assert exact(ids,f['native_index']) and exact(values['initial_growth_region'],f['initial_growth_region'])
    # Direct bridges to older independent operand exports, where applicable.
    followers=load_json(bound(cfg['inputs']['followers']));bridges=[]
    mapping={
        'secondary':{'expanded_core_payload':{'transient_upland':'transient_upland','hill_headroom_excluded':'hill_headroom_excluded'},
                     'payload':{'plateau_hill':'plateau_hill','plateau_background_m':'plateau_background_m'}},
        'upland_source':{'expanded_core_payload':{'source_class':'source_class','source_upland_type':'source_type',
            'source_upland_group':'source_group','source_upland_mean_m':'source_upland_mean_m','source_upland_peak_m':'source_upland_peak_m'},
            'payload':{'source_class':'source_class'}},
        'stamp_source':{},
    }[pack]
    for payload,columns in mapping.items():
        with np.load(bound(followers[payload]),allow_pickle=False) as f:
            old_ids=f['native_index'];pos=np.searchsorted(ids,old_ids);assert np.array_equal(ids[pos],old_ids)
            for new,old in columns.items():
                a=f[old];got=values[new][pos]
                assert np.can_cast(a.dtype,got.dtype,casting='safe')
                assert exact(got,a.astype(got.dtype)) and exact(got.astype(a.dtype),a),(pack,new)
            bridges.append(dict(payload=followers[payload],cells=len(old_ids),columns=columns,bit_exact=True))
    checks=dict(all126_regions_verified=len(rows)==126,all7098556_owned_cells_exact=bool(seen.all()),
        original_source_bytes_recoverable=True,explicit_availability_exact=True,no_fabricated_source_fields=True,
        no_protected_ownership=True,height_export_identity_bit_exact=True,prior_applicable_operands_bit_exact=True)
    dest=report.parent/('CARRAND_FIT_COLUMNS_'+pack.upper()+'_VERIFIED_v1.json')
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],column_pack=pack,
        payload=c['payload'],regions=rows,prior_operand_bridges=bridges,owned_cells=len(ids),
        owned_columns_verified=True,complete_fitting_state=False,whole_fits_complete=False,
        scope='Full original-index source gather and prepared-field comparison on every owner. Complete owned controls only; unowned spatial context, geometry and actual terrain fitting remain unproved.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
