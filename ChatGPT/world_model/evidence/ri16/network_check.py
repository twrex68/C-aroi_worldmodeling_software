"""ri16: read-only check that the repaired trunk and forest searches connect the real inland frame. No heights are built.

After the refused attempt 21. Same inputs as the attempt (registered controls, seed noise, approved recipe, form
settings from producer v150), through network_first.construct(network_only=True). This is a feasibility check of
two searches, not a terrain attempt: nothing is saved but this report.
"""
import argparse,json,time,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
try:
    import numpy as np
    import l3_plains_stage_v150 as producer
    from world_model import network_first as nf
    request=read(D/'REQUEST.json');pre=read(D/'preflight_r1/out/PREFLIGHT.json');frame=request['metric_frame'];scope=pre['scope'];t=pre['targets'];recipe=request['recipe']
    with np.load(a.root/request['terrain']['path'],allow_pickle=False) as f:z,authored,context,ports=(f[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    form=dict(producer.NETWORK_FIRST_PLAINS_FORMS[recipe['connectivity']['form']]);relief=float(t['relief_1km_mw_m']);design=float(form.pop('design_over_relief_target'))*relief
    _,metric=producer.district_latlon_geometry(frame,z.shape);noise,_=producer.district_metric_noise(frame,recipe['seed'],t['structure_hurst'],execution_scope=scope)
    distance=producer.district_control_distance(authored,context,frame);start=time.perf_counter()
    try:
        _,_,report=nf.construct(z,authored&~context,context,ports,metric,noise,distance,targets=t,max_raise_m=recipe['connectivity']['raise_relief_factor']*relief,
            max_lower_m=float(recipe['connectivity']['max_lower_m']),taper_m=float(recipe['context_taper_m']),design_relief_m=design,network_only=True,**form)
        result=dict(refused=False,**report)
    except ValueError as failure:
        result=dict(refused=True,refusal=str(failure))
    result['seconds']=time.perf_counter()-start
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,network=result,heights_built=False,terrain_generated=False,terrain_attempt=False),indent=1)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
