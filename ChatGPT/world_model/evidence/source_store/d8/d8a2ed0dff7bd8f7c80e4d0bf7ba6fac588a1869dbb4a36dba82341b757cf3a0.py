"""Exhaustive independent native-index checks of every saved raw context.

Fresh export rings additionally replay current physical source and lake-ID
equations. Reused cells are compared to previously verified immutable sources.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_driver_preparation_v3 import KEYS
from carrand_small_region_context_v1 import LAND_KEYS,ROUTING_KEYS
from verify_carrand_context_land_v2 import verify_land

FIELDS=KEYS+LAND_KEYS+ROUTING_KEYS+('fixed','wet','island')
ALIASES=dict(fixed='saral_design_fixed',wet='carrand_selected_water',island='carrand_island_active',effective_water='carrand_effective_water')


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));plan=load_json(bound(cfg['inputs']['plan']))
    assert candidate['passed'] and plan['passed'] and candidate['inputs']['plan']==cfg['inputs']['plan']
    assert candidate['parts']==cfg['parts'] and not candidate['post_saddle_context_applied']
    cache={};checks={};rows=[];allowned=[];checks_count=0

    def values(payload, keys):
        k=(payload['sha256'],tuple(keys))
        if k not in cache:
            with np.load(bound(payload),allow_pickle=False) as f:cache[k]={name:f[name] for name in keys}
        return cache[k]

    for row,p in zip(candidate['regions'],plan['regions']):
        label=row['initial_region'];b=row['context_bbox'];shape=(b[1]-b[0],b[3]-b[2])
        assert label==p['initial_region'] and row['phase']=='raw_before_saddle'
        assert all(row[k]==p[k] for k in p if k!='source_context_assembled')
        assert row['source_context_assembled'] and not p['source_context_assembled']
        with np.load(bound(row['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
        yy,xx=np.indices(shape);native_y=yy.ravel()+b[0];native_x=xx.ravel()+b[2]
        seen=np.zeros(native_y.size,bool);expected={};provider=row['reusable_provider']
        local={}

        def gather(payload,box,aliases=None):
            aliases={} if aliases is None else aliases
            use=(native_y>=box[0])&(native_y<box[1])&(native_x>=box[2])&(native_x<box[3])
            if not use.any():return
            assert not seen[use].any();seen[use]=True
            raw=values(payload,[aliases.get(k,k) for k in FIELDS]);y=native_y[use]-box[0];x=native_x[use]-box[2]
            for k in FIELDS:
                field=raw[aliases.get(k,k)]
                if k not in expected:expected[k]=np.empty(native_y.size,field.dtype)
                assert expected[k].dtype==field.dtype
                expected[k][use]=field[y,x]

        source=load_json(bound(row['source']));assert source['passed']
        if provider is not None:
            doc=load_json(bound(provider['control']))
            if provider['kind']=='complete_source':
                assert doc['passed'];gather(doc['payload'],doc['native_bbox'])
            else:
                child=load_json(bound(provider['profile']));base=load_json(bound(child['inputs']['regional_source']))
                assert base['passed'];gather(base['payload'],base['native_bbox'])
                for pair in child['parts']:
                    part=load_json(bound(pair['control']));assert part['passed']
                    for tile in part['tiles']:
                        if tile['initial_region']==base['initial_region']:gather(tile['payload'],tile['bbox'],ALIASES)
            local['all_reused_current_source_cells_reconstructed']=bool(seen.all())
        else:
            gather(source['payload'],source['native_bbox'])
            for tile in row['ring_source_rows']:gather(tile['payload'],tile['bbox'],ALIASES)
            local['each_exported_ring_cell_and_source_once']=bool(seen.all())
        for k in FIELDS:
            local[k+'_native_index_reconstruction_exact']=a[k].shape==shape and a[k].dtype==expected[k].dtype and np.array_equal(a[k].ravel(),expected[k],equal_nan=True)
        sb=source['native_bbox'];raw=values(source['payload'],FIELDS+('saved_own',))
        inside=(native_y>=sb[0])&(native_y<sb[1])&(native_x>=sb[2])&(native_x<sb[3])
        y=native_y[inside]-sb[0];x=native_x[inside]-sb[2]
        local['every_original_source_buffer_value_exact']=all(np.array_equal(a[k].ravel()[inside],raw[k][y,x],equal_nan=True) and a[k].dtype==raw[k].dtype for k in FIELDS)
        expected_own=np.zeros(native_y.size,bool);expected_own[inside]=raw['saved_own'][y,x]
        local['only_new_component_ownership']=np.array_equal(a['saved_own'].ravel(),expected_own) and int(expected_own.sum())==row['owned_cells']
        dom=~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
        local['initial_domain_exact']=np.array_equal(dom,a['post_saddle_domain']) and bool(dom[a['saved_own']].all())
        local['native_registration_exact']=list(a['native_bbox'])==b
        land,counts=verify_land(cfg,a,b,row['ring_source_rows'])
        local.update(land)
        local={k:bool(v) for k,v in local.items()};checks_count+=len(local)
        checks['region_%03d_every_raw_context_check'%label]=all(local.values())
        allowned.append(native_y[expected_own]*8192+native_x[expected_own])
        dest=report.parent/('growth_region_%03d_raw_context_verified_v1.json'%label)
        write_new_json(dest,dict(passed=all(local.values()),checks=local,initial_region=label,native_bbox=b,
            payload=row['payload'],plan=row['plan'],source=row['source'],land_controls=counts,phase='raw_before_saddle',
            saddle_context_applied=False,full_driver_prepared=False))
        rows.append(dict(initial_region=label,control=ref(dest),payload=row['payload'],owned_cells=row['owned_cells'],context_cells=row['context_cells'],checks=len(local)))
        # Keep only the whole providers cached. Small per-region/ring arrays are
        # inexpensive and must not accumulate across all52 regions.
        keep=set()
        if provider is not None and provider['kind']=='complete_source':keep.add(load_json(bound(provider['control']))['payload']['sha256'])
        cache={k:v for k,v in cache.items() if k[0] in keep}
    ids=np.concatenate(allowned)
    checks['all_regions_exactly_once']=[r['initial_region'] for r in rows]==[r['initial_region'] for r in plan['regions']]
    checks['all1374641_initial_source_indices_unique']=len(ids)==len(np.unique(ids))==plan['owned_cells']==1374641
    dest=report.parent/'CARRAND_GROWTH_RAW_CONTEXTS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,
        regional_checks=checks_count,context_cells=sum(r['context_cells'] for r in rows),owned_cells=len(ids),
        raw_context_verified=True,post_saddle_context_applied=False,full_driver_prepared=False,
        scope='Every raw context field compared exhaustively by global native indices to immutable source providers or exported ring tiles; every fresh ring additionally replays independent physical source equations and lake identities. Complete original source overlaps and disjoint new ownership proven. Saddle application and global preparation dependencies are still separate.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
