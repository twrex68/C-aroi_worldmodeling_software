"""Measure where increasing discharge first consumes a trial upstream speed allowance."""
import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np
from world_model.lp_waterway import build_sections, load_course, MAX_ROWS
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'xp27'))
from current_inputs import BOX, verify_inputs
from navigation import Sources


def run(out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',BOX,root=data)
    verify_inputs()
    sources = Sources(data)
    boat = sources.document(dict(path='ChatGPT/world_model/evidence/pc27/REFERENCE_BOAT.json',
                            sha256='1b9e2ee342553d20cfdd162c9b9802b46aa228a0ed0e9bc49e73a998d968a5f1'))
    trial = boat['proposed_operating_case']
    speed_limit = (trial['through_water_cruise_km_h']-trial['minimum_upstream_progress_km_h'])/3.6
    assert speed_limit > 0
    course = load_course(data)
    n = int(np.ceil(course.chainage_m[-1]/50))+1
    area, chain = np.empty(n),np.empty(n)
    for first in range(0,n,MAX_ROWS):
        stop = min(n,first+MAX_ROWS)
        fields = build_sections(course,first,stop)
        depths = fields['stage_m']-fields['bed_m']
        wet = fields['wet']
        centre = len(fields['offset_m'])//2
        # Stay in the centre-connected water, excluding islands and isolated lake pixels.
        joined = wet.copy()
        joined[:,centre:] = np.logical_and.accumulate(wet[:,centre:],axis=1)
        joined[:,centre::-1] = np.logical_and.accumulate(wet[:,centre::-1],axis=1)
        assert joined[:,centre].all()
        pairs = joined[:,:-1] & joined[:,1:]
        assert np.isfinite(depths[joined]).all() and (depths[joined] > 0).all()
        means = (depths[:,:-1]+depths[:,1:])*.5
        area[first:stop] = np.sum(np.where(pairs, means, 0.) * np.diff(fields['offset_m']),axis=1)
        chain[first:stop] = fields['chainage_m']
    assert (area > 0).all() and np.all(np.diff(chain)>0)
    # This screen concerns section-average velocity. A local fairway current can differ.
    capacity = area*speed_limit
    i = int(np.argmin(capacity))
    limiting_average = capacity[i]/area
    assert np.isclose(max(limiting_average),speed_limit)
    out.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(out/'FLOW_SECTION_AREAS.npz',chainage_m=chain,section_area_m2=area)
    result = dict(stations=n,minimum_resolved_area_m2=float(area[i]),limiting_chainage_km=float(chain[i]/1000),
                  through_water_trial_km_h=trial['through_water_cruise_km_h'],
                  upstream_progress_trial_km_h=trial['minimum_upstream_progress_km_h'],
                  maximum_opposing_current_trial_m_s=speed_limit,
                  discharge_at_limiting_trial_mean_current_m3_s=float(capacity[i]),
                  method='Trapezoidal wetted area between adjacent, centre-connected sample centres 50 m apart. Partial bank intervals are excluded. Q = A times section-average velocity. The calculated flow is a screening threshold for the trial speed; tributary inflow, seasonal discharge, local velocity and vessel response still require the hydraulics build.')
    (out/'CARGO_FLOW.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',required=True,type=Path)
    args,_=parser.parse_known_args()
    run(args.out)
