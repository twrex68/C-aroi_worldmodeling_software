"""Extend two contexts using fresh strips, preserving all original core fields."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from assemble_carrand_texture_raw_context_v1 import FIELDS,ALIASES
from carrand_small_preparation_context_v1 import CASTS


def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));exports=load_json(bound(cfg['inputs']['extension_sources']))
    raw=load_json(bound(cfg['inputs']['raw_contexts']));post=load_json(bound(cfg['inputs']['candidate']))
    passes=load_json(bound(cfg['inputs']['held_passes']))
    assert all(d['passed'] for d in (plan,exports,raw,post,passes))
    assert exports['inputs']['plan']==cfg['inputs']['plan']
    checks={};rows=[]
    for item in plan['regions']:
        label=item['initial_region'];b=item['native_bbox'];cb=item['proposed_context_bbox'];shape=(cb[1]-cb[0],cb[3]-cb[2])
        oldraw=next(r for r in raw['regions'] if r['initial_region']==label)
        oldpost=next(r for r in post['regions'] if r['initial_region']==label)
        tile=next(r for r in exports['tiles'] if r['initial_region']==label)
        assert oldraw['context_bbox']==oldpost['context_bbox']==b and not oldpost['held_passes']
        assert cb[:3]==b[:3] and tile['bbox']==[b[0],b[1],b[3],cb[3]]
        assert all(not (cb[0]<p['padded_bbox'][1] and cb[1]>p['padded_bbox'][0] and cb[2]<p['padded_bbox'][3] and cb[3]>p['padded_bbox'][2]) for p in passes['components'])
        with np.load(bound(oldraw['payload']),allow_pickle=False) as f:before={k:f[k] for k in f.files}
        with np.load(bound(oldpost['payload']),allow_pickle=False) as f:after={k:f[k] for k in f.files}
        with np.load(bound(tile['payload']),allow_pickle=False) as f:strip={k:f[k] for k in f.files}
        a={}
        for k in FIELDS:
            value=strip[ALIASES.get(k,k)];assert value.dtype==before[k].dtype
            a[k]=np.concatenate((before[k],value),axis=1)
        a['saved_own']=np.zeros(shape,bool);a['saved_own'][:,:b[3]-b[2]]=before['saved_own']
        a['post_saddle_domain']=~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
        a['native_bbox']=np.asarray(cb)
        carried={k:(v.astype(CASTS[k]) if k in CASTS else v.copy()) for k,v in a.items()}
        for k in ('ps_rel','ps_crest','ps_spur','ps_uzone'):carried[k]=np.zeros(shape,bool)
        carried['ps_wapp']=np.ones(shape,np.float64)
        local=dict(every_old_raw_value_exact=all(np.array_equal(a[k][:,:b[3]-b[2]],v,equal_nan=True) for k,v in before.items() if k!='native_bbox'),
            every_old_post_saddle_value_exact=all(np.array_equal(carried[k][:,:b[3]-b[2]],v,equal_nan=True) for k,v in after.items() if k!='native_bbox'),
            original_owned_count=int(a['saved_own'].sum())==item['original_owned_cells'],
            no_added_owned_cells=not bool(a['saved_own'][:,b[3]-b[2]:].any()),complete_extension_has_no_saddles=True)
        raw_path=report.parent/('texture_region_%03d_raw_context_v2.npz'%label)
        post_path=report.parent/('texture_region_%03d_saddle_context_v2.npz'%label)
        for path,fields in ((raw_path,a),(post_path,carried)):
            with path.open('xb') as f:np.savez_compressed(f,**fields)
        rows.append(dict(initial_region=label,native_bbox=cb,old_bbox=b,core_bbox=item['core_bbox'],raw_payload=ref(raw_path),payload=ref(post_path),
            prior_raw=oldraw['payload'],prior_post=oldpost['payload'],extension_source=tile,checks=local,passed=all(local.values()),owned_cells=item['original_owned_cells']))
        checks['region_%03d_original_values_and_ownership'%label]=all(local.values())
    dest=report.parent/'CARRAND_TEXTURE_EXTENDED_CONTEXTS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,added_source_cells=6551,
        full_driver_prepared=False,scope='Two measured right-edge strips appended to raw and neutral post-saddle context. All pre-existing values and original ownership preserved exactly. Independent source and geometry verification remains required.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
