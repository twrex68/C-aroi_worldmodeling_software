"""Find the gentle continuous water-surface grades allowed by the retained inland guide lengths."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy.optimize import linprog

from prepare_inputs import BOX, MODEL, PROFILE, digest, read, verify_inputs
from world_model.obligations import declared


def constrained_design():
    declared.require_inside('lp',BOX,root=Path(os.environ['CEAROI_ROOT']))
    verify_inputs()
    files=[
        MODEL/'evidence/carrand_pool_profile_study_v1.work/CARRAND_POOL_PROFILE_STUDY_v1.json',
        MODEL/'profiles/carrand_intermediate_basins_approval_v1.json',
        MODEL/'evidence/saral_connection_design_v3.work/SARAL_CONNECTION_PLANFORM_v3.json']
    expected=['dfc4ddcb18491a38bf3c6c3a46bdf7b202bff756106c74e4c05196b00d46b27a',
              '72d774b0ffa5e9fbf156b7bc13be84c0a9c4081b637d7376cbeca3ad5170b15d',
              '8b07a9407e9a54047bf05d287a34c9bbde9fefa9084e5cffafbe313f4bf14bcf']
    assert [digest(p) for p in files]==expected
    guides,basins,saral=map(read,files)
    flats=[(r['guide_start_km'],r['guide_end_km']) for r in basins['proposal'] if r['proposed_character']=='lake basin']
    assert len(flats)==4 and all(0<=a<b for a,b in flats)
    assert all(b<=c for (_,b),(c,_) in zip(flats,flats[1:]))
    reaches=[(r['source'],r['destination'],np.asarray(r['chainage_km']),r['length_km']) for r in guides['reaches']]
    length=saral['features'][0]['length_km']
    assert saral['source_lake'].lower().endswith('saral') and saral['destination_lake'].lower().endswith('carrand')
    assert np.isclose(length,guides['saral_course_km'],rtol=1e-8)
    reaches.append(('saral','carrand',np.array([0.,length]),length))
    fixed={k:r['design_surface_m'] for k,r in read(PROFILE)['lakes'].items()}
    fixed['falls_head']=guides['design_hypotheses']['nominal_falls_head_m']
    junctions=['wuran_osul_confluence','carrand_main_confluence']
    distance={}
    for start,end,s,length in reaches:
        assert abs(s[0])<1e-6 and abs(s[-1]-length)<1e-5 and np.all(np.diff(s)>0)
        flowing=s.copy()
        if start=='carrand':
            for a,b in flats:
                flowing-=np.clip(s-a,0.,b-a)
        assert np.min(np.diff(flowing)) >= -1.e-8 and flowing[-1]>0
        distance[start]=flowing
    # Unknowns are the common water levels at the two confluences and the
    # greatest grade anywhere upstream of the Falls head. All six links flow
    # in their approved direction and meet their neighbors at exactly one stage.
    A,b=[],[]
    for start,end,_,length in reaches:
        delta=np.array([int(start==key)-int(end==key) for key in junctions]+[0.],float)
        offset=fixed.get(start,0.)-fixed.get(end,0.)
        A.append(-delta)
        b.append(offset)
        delta[-1]=-distance[start][-1]
        A.append(delta)
        b.append(-offset)
    def solve(limit=None):
        return linprog([0.,0.,1.],A_ub=A,b_ub=b,bounds=[(None,None),(None,None),(0,limit)],method='highs')
    optimum=solve()
    assert optimum.success
    highest=float(optimum.x[-1])
    # Independent lower-bound certificate on this network: each fixed upstream
    # body must lose its head difference over its available flowing distance.
    paths={
        'osul':['osul','wuran_osul_confluence','carrand_main_confluence'],
        'wuran':['wuran','wuran_osul_confluence','carrand_main_confluence'],
        'carrand':['carrand','carrand_main_confluence'],
        'saral':['saral']}
    bounds={k:(fixed[k]-fixed['carrand' if k=='saral' else 'falls_head'])/
                 sum(distance[s][-1] for s in segment) for k,segment in paths.items()}
    assert np.isclose(max(bounds.values()),highest,atol=1.e-8,rtol=0)
    assert solve(highest*.999).status==2
    nodes=dict(fixed,**dict(zip(junctions,map(float,optimum.x[:2]))))
    result=[]
    for start,end,s,length in reaches:
        df=distance[start]
        grade=(nodes[start]-nodes[end])/df[-1]
        surface=nodes[start]-df*grade
        assert np.isclose(surface[-1],nodes[end]) and np.min(-np.diff(surface)) >= -1e-8
        assert np.max(-np.diff(surface)/np.diff(s))<=highest+1e-8
        if start=='carrand':
            for a,b in flats:
                wet=(s>=a)&(s<=b)
                assert wet.any() and np.ptp(surface[wet])<1e-9
        result.append(dict(upstream=start,downstream=end,course_km=length,flowing_km=float(df[-1]),
            possible_stage_start_m=nodes[start],possible_stage_end_m=nodes[end],flowing_grade_m_per_km=float(grade)))
    return dict(scope='Length-based feasibility of a continuous water surface on the existing guides. The two junction levels are numerical examples. Actual depths, local currents, locks, vessel performance and powered passage have not been modelled.',
                inputs={p.name:h for p,h in zip(files,expected)},profile_sha256=digest(PROFILE),
                optimum_max_water_grade_m_per_km=highest,limiting_path=max(bounds,key=bounds.get),
                analytic_lower_bounds_m_per_km=bounds,downstream_falls_excluded=True,flat_intermediate_pools=4,
                reaches=result,navigability_physically_verified=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        (args.out/'GRADES.json').write_text(json.dumps(constrained_design(),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
