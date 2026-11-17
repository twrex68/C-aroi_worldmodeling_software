"""nf15: find a small analytical fixture that reproduces the real-frame refusal (ri16 attempt 21).

The unit fixture's plane gets a gentle undulation, as the real coarse plain has, and the plains form runs in
floors-follow mode at routing contrast 2. A case reproduces the refusal when the trunk needed the cost-only
search (report key 'search'). Each such case is also run with that fallback disabled, to show it refuses.
"""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy as np
    from scipy import ndimage
    from unittest.mock import patch
    from world_model import network_first as nf
    from world_model.tests import test_network_first as T
    from world_model.tests.test_witness_construction import raw_oracle
    kw=dict(max_raise_m=40.,design_relief_m=30.,channel_relief_share=2/3,channel_profile='saturating',upland_ratio=.65,hillslope_form='graded',floor_mode='surface',cost_contrast=2.)
    rows=[]
    for amplitude in (.5,1.,2.):
        for swell in (11,12,13,14,15,16):
            for seed in (7,8,9):
                parts=list(T.fixture(seed=seed));base=parts[0];authored,context,ports=parts[1:4]
                bump=ndimage.gaussian_filter(np.random.default_rng(swell).standard_normal(base.shape),6.);bump*=amplitude/np.abs(bump).max();bump*=np.clip(ndimage.distance_transform_edt(~context)*50./250.,0,1)   # the fixed collar keeps its plane; the anchor is given the swell's height
                z=(base.astype(float)+bump).astype(np.float32);parts[0]=z
                try:height,stages,report=T.build(tuple(parts),**kw)
                except ValueError as failure:
                    rows.append(dict(amplitude=amplitude,swell=swell,seed=seed,built=False,refusal=str(failure)));continue
                trunk=report['trunks'][0];row=dict(amplitude=amplitude,swell=swell,seed=seed,built=True,fallback='search' in trunk,trunk=trunk,
                    fixed_exact=bool(np.array_equal(height[authored|context],z[authored|context])),drains=bool(raw_oracle(height,ports)==z.size),
                    within_limits=bool(np.all(height<=stages['upper_m']) and np.all(height>=stages['lower_m'])))
                if row['fallback']:
                    try:
                        with patch.object(nf,'_grow',side_effect=ValueError('cost-only search disabled')):T.build(tuple(parts),**kw)
                        row['without_fallback']='built'
                    except ValueError as failure:row['without_fallback']=str(failure)
                rows.append(row)
    hits=[r for r in rows if r.get('fallback')]
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,cases=len(rows),fallback_cases=len(hits),refused_cases=[r for r in rows if not r['built']],first_hits=hits[:6],
        all_built_cases_keep_obligations=all(r['fixed_exact'] and r['drains'] and r['within_limits'] for r in rows if r['built'])),indent=1)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
