"""Verify the shared water surface, wet bed and two-ship turning area at all five nodes."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

import numpy as np
from world_model.lp_north_waterway import lake_approach, load_north
from world_model.obligations import declared
from check import (BOX, HERE, angular_join, chart_footprint, complete_readback, completed_owner, read,
                   read_journal, sample_lakes, shore_report, signed_inputs, source_fields, verify_inputs)


def fitted_stage(evaluator, f, lakes):
    y,x=f['native_y'], f['native_x']
    ids,_,levels=sample_lakes(y,x,lakes)
    return np.where(f['wet'],np.where(ids!=0,levels,evaluator.evaluate(y,x)),np.nan)


def run(args):
    data=Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',BOX,root=data)
    manifest=verify_inputs()
    inputs=signed_inputs(data)
    routes,_,depth,_,transform,lakes,passing,earlier,spine,_=inputs
    report=complete_readback(inputs,shore_report(inputs),manifest,composed=True)
    courses=load_north(data)
    evaluator=courses[0].common_stage
    for course in courses:
        assert course.common_stage is evaluator
        if course.name[0] in lakes:
            assert lake_approach(course).common_stage is evaluator
    core_pad=[]
    for i,course in enumerate(courses):
        mask=spine['reach_id']==i
        levels=evaluator.evaluate(*spine['native_yx'][mask].T)
        residual=abs(levels-spine['stage_m'][mask])
        assert residual.max()<1e-7,'Signed native reach station changed'
        core_pad.append(dict(leg=i,signed_stations=len(levels),maximum_stage_difference_m=float(residual.max())))
    build=completed_owner('BUILD.json')
    shore=completed_owner('SHORE_BUILD.json')
    joins=completed_owner('JOINS.json')
    before=read(HERE/'check_r1/out/CHECK.json')
    old={r['leg']:r for r in before['reach_checks']}
    for r in report['reach_checks']:
        i=r['leg']
        assert r['stations']==old[i]['stations'] and r['rows_failing_two_ship_trial']==0
        assert not r['folded_quads'] and not r['nonlocal_150m_approaches']
        assert r['minimum_5m_passing_width_m']==old[i]['minimum_5m_passing_width_m']
    charts=read(joins/'JOINS.json')
    incident={}
    code_hash=sha256((HERE.parents[1]/'lp_north_confluence.py').read_bytes()).hexdigest()
    for r in read(build/'BUILD.json')['strips']:
        label=r['label']
        if label[0] not in ('f','t'):
            continue
        f,state=read_journal(build/label,r['request'])
        assert state['code']['lp_north_confluence.py']==code_hash
        np.testing.assert_allclose(f['stage_m'],fitted_stage(evaluator,f,lakes),atol=1e-8,rtol=0,equal_nan=True)
        i=r['request']['reach']
        name=routes[i]['source' if label[0]=='f' else 'destination']
        incident.setdefault(name,[]).append(f)
    for r in read(shore/'SHORE_BUILD.json')['approaches']:
        f,state=read_journal(shore/r['label'],r['request'])
        assert state['code']['lp_north_confluence.py']==code_hash
        np.testing.assert_allclose(f['stage_m'],fitted_stage(evaluator,f,lakes),atol=1e-8,rtol=0,equal_nan=True)
        incident[r['lake']].append(f)
    value=np.nan_to_num(depth,nan=0.)
    support=np.isfinite(depth).astype(float)
    scanned=[]
    for row in charts['nodes']:
        full,state=read_journal(joins/row['label'])
        small,sub=read_journal(joins/row['crop'])
        assert state['code']['lp_north_confluence.py']==code_hash and sub['code']==state['code']
        name=state['node']
        stage,node=earlier['nodes'][name]
        np.testing.assert_array_equal(state['node_yx'],node)
        retained={}
        for key in ('east_m','north_m'):
            coord=full[key]
            assert np.all(np.diff(coord)==50.) and coord[0]<=-150 and coord[-1]>=150
            retained[key]=np.flatnonzero(np.isin(coord,small[key]))
            np.testing.assert_array_equal(coord[retained[key]],small[key])
        cut=np.ix_(retained['north_m'],retained['east_m'])
        for key in ('native_y','native_x','wet','named_lake_id','stage_m','bed_m'):
            np.testing.assert_array_equal(full[key][cut],small[key],strict=True)
        # The fitted surface must be queryable identically from every incident
        # reach. Verify each grid vertex against the fitted height and compare
        # its bed with an independent interpolation of signed native soundings.
        y,x=full['native_y'],full['native_x']
        wet,d,_,ids=source_fields(inputs,y,x,stage,value,support)
        np.testing.assert_array_equal(full['wet'],wet)
        np.testing.assert_array_equal(full['named_lake_id'],ids)
        np.testing.assert_allclose(full['stage_m'],fitted_stage(evaluator,full,lakes),
                                   atol=1e-8,rtol=0,equal_nan=True)
        np.testing.assert_allclose(full['stage_m']-full['bed_m'],d,atol=3e-8,rtol=0,equal_nan=True)
        certified=chart_footprint(full,node,stage,transform,passing)
        grid=dict(full,offset_m=full['east_m'])
        probes=angular_join(node,[*incident[name],grid],transform,passing)
        assert probes['entirely_covered_and_deeper_than_trial']
        assert probes['maximum_overlap_water_stage_difference_m']<1e-7
        scanned.append(dict(node=name,accepted_stage_m=stage,grid_coverage=certified,
                            with_geographic_grid=probes,before=before['turn_checks'][name]))
    assert len(scanned)==5
    report.update(join_checks=scanned,source_agreement_at_guide_stations=core_pad,geographic_turn_owner=joins.parent.name)
    (args.out/'CHECK.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('root','out','work'):
        p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
