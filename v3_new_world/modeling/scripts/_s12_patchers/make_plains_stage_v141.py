"""Opt-in exact-shape execution scope; original component limits stay default."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'l3_plains_stage_v140.py').read_text(encoding='utf-8')
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
change('enabled=False, floor_m=None, metric_frame=None):','enabled=False, floor_m=None, metric_frame=None, execution_scope=None):')
change('or src.size>262144 or min(src.shape)<3','or src.size>district_execution_limits(src.shape,metric_frame,execution_scope)[0] or min(src.shape)<3')
change('taper_m=1000., enabled=False, metric_frame=None):','taper_m=1000., enabled=False, metric_frame=None, execution_scope=None):')
split=s.index('def carve_reference_district_feasible(')
before,feasible=s[:split],s[split:]
assert feasible.count('base.size > 262144 or min(base.shape) < 41')==1
s=before+feasible.replace('base.size > 262144 or min(base.shape) < 41','base.size > district_execution_limits(base.shape,metric_frame,execution_scope)[0] or min(base.shape) < 41')
change('district_metric_noise(metric_frame, seed, targets[\'structure_hurst\'])','district_metric_noise(metric_frame, seed, targets[\'structure_hurst\'],execution_scope=execution_scope)')
change('component_generation_cap_unchanged=True)','component_generation_cap_unchanged=execution_scope is None)')
change('def district_metric_noise(frame,seed,hurst):','def district_metric_noise(frame,seed,hurst,*,execution_scope=None):')
change("if frame['H']*frame['W']>262144:","main_cap,chart_cap=district_execution_limits(shape,frame,execution_scope)\n    if frame['H']*frame['W']>main_cap:")
change('if np.prod(chart_shape)>1048576:',"if np.prod(chart_shape)>chart_cap or (execution_scope is not None and list(chart_shape)!=execution_scope['chart_shape']):")
s+='''

def district_execution_limits(shape,frame,scope):
    """Exact approved profile dimensions, not a global cap increase.

    The adapter binds authority and identities. Small scopes permit analytical
    regressions; this producer independently refuses larger/unregistered shapes.
    """
    if scope is None:return 262144,1048576
    if (not isinstance(scope,dict) or set(scope)!={'metric_frame','main_shape','chart_shape'}
            or not isinstance(frame,dict) or scope['metric_frame']!=frame
            or not isinstance(scope['main_shape'],list) or list(shape)!=scope['main_shape']
            or len(shape)!=2 or any(type(x) is not int or x<3 for x in scope['main_shape'])
            or tuple(shape)!=(frame.get('H'),frame.get('W'))
            or not isinstance(scope['chart_shape'],list) or len(scope['chart_shape'])!=2
            or any(type(x) is not int or x<3 for x in scope['chart_shape'])):
        raise ValueError('Exact registered execution scope required')
    n=int(np.prod(shape));m=int(np.prod(scope['chart_shape']))
    if n>11864181 or m>12306987 or m<n:
        raise ValueError('Execution scope exceeds measured inland dimensions')
    return n,m
'''
out=R/'l3_plains_stage_v141.py';assert not out.exists();out.write_bytes(s.encode('utf-8'))
descriptor=R.parents[2]/'ChatGPT/world_model/district_descriptors_v4.py'
d=descriptor.read_text(encoding='utf-8').replace('def generated_metric_summary(height, mask, frame):','def generated_metric_summary(height, mask, frame, *, execution_scope=None):')
d=d.replace('import l3_plains_stage_v139 as plains','import l3_plains_stage_v141 as plains')
d=d.replace('h.size>262144','h.size>plains.district_execution_limits(h.shape,frame,execution_scope)[0]')
out=descriptor.with_name('district_descriptors_v5.py');assert not out.exists();out.write_bytes(d.encode('utf-8'))
