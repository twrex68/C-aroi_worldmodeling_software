"""Carry exact verified saddle fields, retaining each additional region's owner."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_driver_preparation_v3 import KEYS
from carrand_small_region_context_v1 import LAND_KEYS,ROUTING_KEYS
from carrand_small_preparation_context_v1 import CASTS
from carrand_held_saddles_v1 import SOURCE_NAMES
from inspect_carrand_texture_context_reuse_v1 import saddle_code

FIELDS=KEYS+LAND_KEYS+ROUTING_KEYS+('fixed','wet','island')
PASS_KEYS=('ps_rel','ps_crest','ps_spur','ps_wapp','ps_uzone')


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    raw=load_json(bound(cfg['inputs']['raw_contexts']));verified=load_json(bound(cfg['inputs']['raw_verified']))
    applied=load_json(bound(cfg['inputs']['saddle_application']));proof=load_json(bound(cfg['inputs']['saddle_verified']))
    held=load_json(bound(cfg['inputs']['held_passes']))
    assert all(d['passed'] for d in (raw,verified,applied,proof,held))
    assert verified['inputs']['candidate']==cfg['inputs']['raw_contexts'] and proof['inputs']['saddle_application']==cfg['inputs']['saddle_application']
    assert proof['saddle_application_verified'] and saddle_code(bound(cfg['inputs']['driver']))==saddle_code(bound(applied['inputs']['driver']))
    original=load_json(bound(applied['inputs']['regional_source']));pb=applied['native_bbox'];assert original['native_bbox']==pb
    with np.load(bound(original['payload']),allow_pickle=False) as f:old={k:f[k] for k in FIELDS}
    with np.load(bound(applied['payload']),allow_pickle=False) as f:post={k:f[k] for k in tuple(SOURCE_NAMES)+PASS_KEYS+('dom',)}
    rows=[];checks={};total_bytes=0
    for row in raw['regions']:
        label=row['initial_region'];b=row['context_bbox']
        with np.load(bound(row['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
        initial_owned=a['saved_own'].copy();fixed_start=a['z_start'][a['fixed']].astype(np.float32);local={}
        overlaps=[p for p in held['components'] if p['padded_bbox'][0]<b[1] and p['padded_bbox'][1]>b[0] and p['padded_bbox'][2]<b[3] and p['padded_bbox'][3]>b[2]]
        local['all_held_pass_contacts_exact']=sorted(p['label'] for p in overlaps)==sorted(row['held_passes'])
        if overlaps:
            assert row['saddle_application']==cfg['inputs']['saddle_application'] and row['saddle_verified']==cfg['inputs']['saddle_verified']
            assert pb[0]<=b[0]<b[1]<=pb[1] and pb[2]<=b[2]<b[3]<=pb[3]
            sl=(slice(b[0]-pb[0],b[1]-pb[0]),slice(b[2]-pb[2],b[3]-pb[2]))
            local['complete_raw_context_matches_verified_saddle_input']=all(a[k].dtype==old[k].dtype and np.array_equal(a[k],old[k][sl],equal_nan=True) for k in FIELDS)
            assert local['complete_raw_context_matches_verified_saddle_input'],label
            for source_name,target in SOURCE_NAMES.items():a[target]=post[source_name][sl].copy()
            for k in PASS_KEYS:a[k]=post[k][sl].copy()
            a['post_saddle_domain']=post['dom'][sl].copy()
        else:
            for k,dtype in CASTS.items():a[k]=a[k].astype(dtype)
            for k in PASS_KEYS:a[k]=np.ones(a['saved_own'].shape,np.float64) if k=='ps_wapp' else np.zeros(a['saved_own'].shape,bool)
        expected=(~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])|a['ps_rel'])&~a['ps_crest']&~a['ps_spur']
        local.update(post_saddle_domain_exact=np.array_equal(expected,a['post_saddle_domain']),
            own_component_mask_unchanged=np.array_equal(initial_owned,a['saved_own']),
            every_owned_cell_eligible=bool(expected[initial_owned].all()),
            no_fixed_cell_owned=not bool((initial_owned&a['fixed']).any()),
            fixed_height_original_driver_cast_exact=np.array_equal(a['z_start'][a['fixed']],fixed_start),
            dry_shore_floors_preserved=bool((a['z_start']>=a['carrand_minimum_land_height_m']-.002).all()))
        local={k:bool(v) for k,v in local.items()};assert all(local.values()),(label,local)
        payload=report.parent/('texture_region_%03d_saddle_context_v1.npz'%label)
        with payload.open('xb') as f:np.savez_compressed(f,**a)
        total_bytes+=payload.stat().st_size;assert total_bytes<220*1048576
        rows.append(dict(row,raw_payload=row['payload'],payload=ref(payload),phase='post_saddle_before_native_preparation',
            saddle_context_applied=True,saddle_effects_pending=False,application_checks=local))
        checks['region_%03d_saved_saddle_carry_and_ownership'%label]=all(local.values())
    dest=report.parent/'CARRAND_TEXTURE_SADDLE_CONTEXTS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,
        owned_cells=raw['owned_cells'],context_cells=raw['context_cells'],payload_bytes=total_bytes,
        saved_saddle_regions=[r['initial_region'] for r in rows if r['held_passes']],
        independent_verified=False,global_preparation_operands_complete=False,full_driver_prepared=False,terrain_grown=False,
        scope='Exact previously verified saddle fields carried into five complete contexts after exhaustive source-input equality. Other contexts receive the original global casts and neutral saddle fields. Each newly admitted owner is unchanged; no Region121 ownership is copied. Further native preparation and its nonlocal operands remain pending.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
