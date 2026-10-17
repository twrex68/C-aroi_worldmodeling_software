"""Save every original raw context with new ownership and checked overlaps."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_driver_preparation_v3 import KEYS
from carrand_small_region_context_v1 import LAND_KEYS, ROUTING_KEYS, context

FIELDS=KEYS+LAND_KEYS+ROUTING_KEYS+('fixed','wet','island')
ALIASES=dict(fixed='saral_design_fixed',wet='carrand_selected_water',island='carrand_island_active',effective_water='carrand_effective_water')


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));assert plan['passed']
    parts=[];export_rows={}
    for pair in cfg['parts']:
        rr=load_json(bound(pair['receipt']));doc=load_json(bound(pair['control']))
        assert rr['passed'] and not rr['changed'] and rr['accounting']['active_processes']==0 and rr['result']['control']==pair['control']
        assert doc['passed'] and doc['inputs']['plan']==cfg['inputs']['context_schedule']
        expected=next(p for p in plan['parts'] if p['part']==doc['part'])
        assert [(t['id'],t['bbox']) for t in doc['tiles']]==[(t['id'],t['bbox']) for t in expected['tiles']]
        for row in doc['tiles']:assert row['id'] not in export_rows;export_rows[row['id']]=row
        parts.append(doc['part'])
    assert sorted(parts)==[p['part'] for p in plan['parts']]
    cache={};rows=[];checks={};total_bytes=0
    for item in plan['regions']:
        label=item['initial_region'];b=item['context_bbox'];sb=item['source_bbox'];shape=(b[1]-b[0],b[3]-b[2])
        source=load_json(bound(item['source']));assert source['passed'] and source['native_bbox']==sb
        with np.load(bound(source['payload']),allow_pickle=False) as f:small={k:f[k] for k in FIELDS+('saved_own',)}
        provider=item['reusable_provider'];sl=(slice(sb[0]-b[0],sb[1]-b[0]),slice(sb[2]-b[2],sb[3]-b[2]))
        if provider is not None:
            key=provider['control']['sha256']
            if key not in cache:
                doc=load_json(bound(provider['control']));assert doc['passed'] or provider['kind']=='source_context'
                if provider['kind']=='complete_source':
                    with np.load(bound(doc['payload']),allow_pickle=False) as f:raw={k:f[k] for k in FIELDS}
                    pb=doc['native_bbox']
                else:
                    raw,pb,_,_=context(load_json(bound(provider['profile'])))
                cache[key]=(raw,pb)
            raw,pb=cache[key];ps=(slice(b[0]-pb[0],b[1]-pb[0]),slice(b[2]-pb[2],b[3]-pb[2]))
            a={k:raw[k][ps].copy() for k in FIELDS}
            overlap=all(a[k].dtype==small[k].dtype and np.array_equal(a[k][sl],small[k],equal_nan=True) for k in FIELDS)
            checks['region_%03d_full_current_source_overlap_exact'%label]=overlap
            assert overlap,label
            records=[]
        else:
            a={k:np.empty(shape,small[k].dtype) for k in FIELDS};seen=np.zeros(shape,bool);seen[sl]=True
            for k in FIELDS:a[k][sl]=small[k]
            records=[]
            for tile in item['export_tiles']:
                row=export_rows[tile['id']];bb=row['bbox'];ts=(slice(bb[0]-b[0],bb[1]-b[0]),slice(bb[2]-b[2],bb[3]-b[2]))
                assert not seen[ts].any();seen[ts]=True
                with np.load(bound(row['payload']),allow_pickle=False) as f:
                    assert list(f['native_bbox'])==bb
                    for k in FIELDS:
                        value=f[ALIASES.get(k,k)];assert a[k].dtype==value.dtype;a[k][ts]=value
                records.append(row)
            checks['region_%03d_complete_export_coverage'%label]=bool(seen.all());assert seen.all()
        a['saved_own']=np.zeros(shape,bool);a['saved_own'][sl]=small['saved_own']
        a['post_saddle_domain']=~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
        # This remains the initial domain; the phase marker prevents a consumer
        # from treating its compatible key name as applied saddle preparation.
        checks['region_%03d_raw_domain_and_owned_cells'%label]=bool(a['post_saddle_domain'][a['saved_own']].all()) and int(a['saved_own'].sum())==item['owned_cells']
        payload=report.parent/('growth_region_%03d_raw_context_v1.npz'%label)
        with payload.open('xb') as f:np.savez_compressed(f,**a,native_bbox=np.asarray(b))
        total_bytes+=payload.stat().st_size;assert total_bytes<220*1048576
        rows.append(dict(item,payload=ref(payload),raw_fields={k:dict(dtype=v.dtype.str,shape=list(v.shape)) for k,v in a.items()},
            ring_source_rows=records,source_context_assembled=True,phase='raw_before_saddle',saddle_context_applied=False))
    dest=report.parent/'CARRAND_GROWTH_RAW_CONTEXTS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parts=cfg['parts'],regions=rows,
        owned_cells=sum(r['owned_cells'] for r in rows),context_cells=sum(r['context_cells'] for r in rows),payload_bytes=total_bytes,
        independent_verified=False,post_saddle_context_applied=False,full_driver_prepared=False,
        scope='All raw source-context arrays serialized with exact overlap checks and only the new component ownership. Reused providers keep their original current-terrain values; fresh rings retain every field. Saddle effects and original native preparation remain pending.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
