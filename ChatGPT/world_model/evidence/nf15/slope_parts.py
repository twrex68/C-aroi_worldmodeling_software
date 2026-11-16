"""nf15 diagnostic: where does the constructor's slope shortfall come from? Reads probe_r4 only.

The constructor asked for a median hillslope gradient equal to the slope target (2.31 degrees) and the
referee measured 1.55. This splits the measured cells by constructor class and reports each class's
share and plain central-difference slope, so the cause is measured before anything is changed.
"""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
try:
    import numpy as np
    import l3_plains_stage_v147 as producer
    rep=json.loads((D/'probe_r4/out/REPORT.json').read_text(encoding='utf-8'));cfg=json.loads((E/'bf14/baseline_r1/out/CONFIG.json').read_text(encoding='utf-8-sig'))
    with np.load(D/'probe_r4/out/FIELDS.npz') as f:F={k:f[k] for k in f.files}
    z=F['height_m'].astype(float);mask=F['measurement_mask'];_,g=producer.district_latlon_geometry(cfg['frame'],z.shape)
    dy,dx=np.gradient(z);deg=np.degrees(np.arctan(np.hypot(dy/(g['gyy']*1000.),dx/(g['gxx']*1000.))))
    knee=rep['constructor']['rollover_knee_m'];travel=F['hillslope_travel_m'];hill=F['hillslope_cells']
    classes=dict(channel_or_root=~hill,hillslope_below_knee=hill&(travel<=knee)&~F['capped'],hillslope_rolled=hill&(travel>knee)&~F['capped'],capped=F['capped'])
    q=lambda v:None if v.size==0 else dict(p10=float(np.quantile(v,.1)),p50=float(np.median(v)),p90=float(np.quantile(v,.9)))
    out=dict(passed=True,target_slope_p50_deg=cfg['targets']['slope_p50_deg'],target_slope_p90_deg=cfg['targets']['slope_p90_deg'],
        referee=rep['final_morphology']['metrics'],central_difference_all=q(deg[mask]),measured_cells=int(mask.sum()),
        classes={k:dict(share=float((m&mask).sum()/mask.sum()),slope_deg=q(deg[m&mask])) for k,m in classes.items()},
        travel_over_budget=q((travel/rep['constructor']['hillslope_budget_m'])[hill&mask]))
    # Slope the constructor asked for at each hillslope cell, before roll-over: target times the lognormal factor of the noise.
    noise,_=producer.district_metric_noise(cfg['frame'],cfg['seed'],cfg['targets']['structure_hurst'])
    asked=np.degrees(np.arctan(rep['constructor']['hillslope_slope']*np.exp(rep['constructor']['hillslope_log_sigma']*noise)))
    out['asked_hillslope_slope_deg']=q(asked[hill&mask]);out['noise_on_measured_hillslopes']=dict(mean=float(noise[hill&mask].mean()),median=float(np.median(noise[hill&mask])),std=float(noise[hill&mask].std()))
    out['realised_over_asked_below_knee']=q((deg/asked)[classes['hillslope_below_knee']&mask])
    (a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
