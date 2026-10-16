"""Bound original saddle providers, with no terrain formula or ownership changes."""
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_driver_preparation_v3 import KEYS
from inspect_carrand_texture_context_reuse_v1 import saddle_code

MAPPING=dict(z_start='zs',ceiling='ceil',u_shape='u',k_mult='km',d_mult='dmf',acc_crit_km2='accf',family='fam',driver_protect='prot',driver_outlets='outl')
CASTS=dict(z_start=np.float32,u_shape=np.float32,k_mult=np.float32,d_mult=np.float32,acc_crit_km2=np.float32,ceiling=np.float64)
PASS_KEYS=('ps_rel','ps_crest','ps_spur','ps_wapp','ps_uzone')
RAW_KEYS=KEYS+('driver_protect','driver_outlets','fixed','wet','island')

def overlap(a,b):
    c=[max(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),min(a[3],b[3])]
    return c if c[0]<c[1] and c[2]<c[3] else None

def local(b,frame):return (slice(b[0]-frame[0],b[1]-frame[0]),slice(b[2]-frame[2],b[3]-frame[2]))

def providers(cfg,regions):
    plan=load_json(bound(cfg['inputs']['pass_plan']));held=load_json(bound(plan['inputs']['held_passes']))
    assert plan['available_global_labels']==list(range(1,23)) and not plan['unbound_global_labels']
    passes={p['label']:p for p in held['components']};out=[]
    for src in plan['sources']:
        useful=[passes[k] for k in src['labels'] if any(overlap(passes[k]['padded_bbox'],r['native_bbox']) for r in regions)]
        if not useful:continue
        app=load_json(bound(src['application']));proof=load_json(bound(src['verification']))
        assert app['passed'] and proof['passed'] and proof['saddle_application_verified']
        assert proof['inputs']['saddle_application']==src['application']
        original=load_json(bound(app['inputs']['regional_source']));assert original['passed'] and original['native_bbox']==app['native_bbox']
        assert saddle_code(bound(cfg['inputs']['driver']))==saddle_code(bound(app['inputs']['driver']))
        with np.load(bound(original['payload']),allow_pickle=False) as f:raw={k:f[k] for k in RAW_KEYS}
        with np.load(bound(app['payload']),allow_pickle=False) as f:post={k:f[k] for k in tuple(MAPPING.values())+PASS_KEYS+('dom',)}
        out.append(dict(source=src,application=app,original=original,raw=raw,post=post,passes=useful,bbox=app['native_bbox']))
    return out,held
