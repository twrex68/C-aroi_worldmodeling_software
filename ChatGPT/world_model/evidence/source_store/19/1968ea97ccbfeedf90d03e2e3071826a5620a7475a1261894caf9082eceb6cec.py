"""Schedule complete raw context, reusing identical-current-terrain providers.

Saddle effects remain an explicit next operation; the earlier no-saddle gate
is not changed or reused as a passing preparation proof.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    support=load_json(bound(cfg['inputs']['support']))
    reuse=load_json(bound(cfg['inputs']['reuse']))
    sources=load_json(bound(cfg['inputs']['complete_sources']))
    assert not support['passed'] and reuse['passed'] and sources['passed']
    assert reuse['inputs']['support']==cfg['inputs']['support']
    by_id={r['initial_region']:r for r in reuse['regions']}
    rows=[];tiles=[];checks={}
    for row in support['regions']:
        label=row['initial_region'];r=by_id[label];local=load_json(bound(row['control']))
        b=row['context_bbox'];sb=row['source_bbox'];shape=(b[1]-b[0],b[3]-b[2])
        failed=[k for k,v in local['checks'].items() if not v]
        assert failed==(['entire_extended_context_clear_of_held_pass_effects'] if r['held_passes'] else [])
        assert r['plan']==row['control'] and r['source']==row['source'] and r['context_bbox']==b
        coverage=np.zeros(shape,np.uint8)
        coverage[sb[0]-b[0]:sb[1]-b[0],sb[2]-b[2]:sb[3]-b[2]]+=1
        for tile in local['tiles']:
            t=tile['bbox'];coverage[t[0]-b[0]:t[1]-b[0],t[2]-b[2]:t[3]-b[2]]+=1
        checks['region_%03d_raw_context_partition_exact'%label]=bool((coverage==1).all())
        if r['reusable_provider'] is None:tiles.extend(local['tiles'])
        rows.append(dict(**r, source_bbox=sb, native_bbox=row['native_bbox'], owned_cells=row['owned_cells'],
            source_cells=row['source_cells'], context_cells=int(coverage.size),
            export_tiles=local['tiles'] if r['reusable_provider'] is None else [],
            saddle_effects_pending=bool(r['held_passes']), numerical_context_verified=False))
    checks.update(all59_regions_retained=len(rows)==len(sources['regions'])==59,
        exact_owned_count=sum(r['owned_cells'] for r in rows)==sources['owned_cells'],
        no_duplicate_export_tiles=len({r['id'] for r in tiles})==len(tiles))
    dest=report.parent/'CARRAND_TEXTURE_RAW_CONTEXT_PLAN_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,tiles=tiles,
        parts=[dict(part=i//32+1,tiles=tiles[i:i+32]) for i in range(0,len(tiles),32)],
        reused_contexts=sum(r['reusable_provider'] is not None for r in rows),
        export_cells=sum(t['cells'] for t in tiles),context_cells=sum(r['context_cells'] for r in rows),
        owned_cells=sum(r['owned_cells'] for r in rows),
        source_context_complete=False,post_saddle_context_applied=False,full_driver_prepared=False,
        scope='Raw source-context export/assembly plan only. Twenty-two complete providers reused; only missing rings exported. Every original context rectangle and component ownership is unchanged, including five explicitly pending saddle contexts.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
