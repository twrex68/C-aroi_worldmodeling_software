"""Read standing rulings for the other direct outlets and test each physical receiving leg."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, parse_place
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import verify_inputs

CASES = (('P11',0),('P9',0),('P12',0),('P14',0),('L5',0),('L4',0),('L4',1),
         ('P6',0),('L1',0),('L3',0),('L7',0),('P1',0),('P4',0),('P7',0))


def lookup(args,data):
    reg = Registry(str(data), str(HERE.parents[1]/'obligations/REGISTRY.json'))
    lookups = {}
    for basin in dict(CASES):
        spec, label = parse_place(reg, basin)
        result = reg.check(spec)
        lookups[basin] = dict(lookup=label, hits=result['hits'], cells=result['cells'],
                              unlocated=result['untested_ids'], unresolved=result['unresolved_route_corridors'])
        assert any(r['obligation_id'] in ('OBL-R127-1-'+basin,'OBL-R128-1-'+basin)
                   for r in result['hits'])
    (args.out/'LOOKUP.json').write_text(json.dumps(lookups,indent=2)+'\n',encoding='utf-8')


def split_lake_ports(data, state):
    """Trace actual face-connected lake water from the P11 mouth to both built outlet banks."""
    from world_model.lp_district_window import INPUTS, grid_window
    folder = HERE.parent/'mr27'
    inventory = folder/'checkpoint/RETENTION.json'
    assert file_identity(inventory)['sha256']=='a100449926be18c7cc5a4d7246ddcf96b5359c9725a4ebe9888e2834b405bcdf'
    journal = folder/'divlow_r1/out/d000/journal/commit-000001.json'
    rel = journal.relative_to(HERE.parents[3]).as_posix()
    verified = {d['path']:d['sha256'] for d in load_json(inventory)['files']}
    assert file_identity(journal)['sha256']==verified[rel]
    previous = load_json(journal)['state']
    assert previous['request']['lake_stage_m']==state['request']['receiver_stage_m']==35.
    ports = np.array([p['lake_shore_yx'] for p in previous['native_shore_contacts']])
    mouths = np.array([p['sea_shore_yx'] for p in previous['native_shore_contacts']])
    inlet = np.array(state['shore_yx'])
    coords=np.vstack((inlet,ports))
    lo,hi = coords.min(axis=0)-96,coords.max(axis=0)+97
    box=[*map(int,lo),*map(int,hi)]
    declared.require_inside('lp',box,root=data)
    path,sha = INPUTS['partition']
    partition=resolve_asset(data,path)
    assert file_identity(partition)['sha256']==sha
    water=(grid_window(partition,'cls',box)==2)&(grid_window(partition,'lake_id',box)==2)
    components,_=ndimage.label(water)
    ids=components[tuple((coords-lo).T)]
    assert ids[0]>0 and (ids==ids[0]).all()
    return dict(connected_by_lake_faces=True, lake_stage_trial_m=35., partition_lake_id=2,
                inlet_yx=inlet.tolist(),outlet_lake_shore_yx=ports.tolist(),
                outlet_sea_yx=mouths.tolist(),connected_water_cells_in_box=int((components==ids[0]).sum()),
                water_native_bbox=box, prior_outlet_journal_sha256=verified[rel])


def load_case(folder):
    journal=load_json(folder/'journal/commit-000001.json')
    blob=resolve_asset(folder/'journal',journal['blob']['path'])
    assert file_identity(blob)=={k:journal['blob'][k] for k in ('bytes','sha256')}
    with np.load(blob,allow_pickle=False) as data:
        return journal['state'], {key:data[key] for key in data.files}


def earlier_overlap(data):
    from world_model.lp_basin_corridor import ROUGH, RANGES
    from world_model.lp_district_window import grid_window
    files=[]
    for src in (ROUGH,RANGES):
        path=resolve_asset(data,src[0])
        assert file_identity(path)['sha256']==src[1]
        files.append(path)
    checks={}
    for i, basin in enumerate(('P11','P9','P12')):
        state, fields=load_case(HERE/f'build_r1/out/{i}f')
        box=state['system_bbox']
        route=fields['raw_route_yx']-box[:2]
        finite=np.isfinite(fields['drainage_elevation_m'])
        rough=grid_window(files[0],'region_id',box)
        ranges=grid_window(files[1],'range_id',box)
        checks[basin]=dict(rough_route_cells=int((rough[tuple(route.T)]!=0).sum()),
                           range_route_cells=int((ranges[tuple(route.T)]!=0).sum()),
                           rough_graded_cells=int((finite&(rough!=0)).sum()),
                           range_graded_cells=int((finite&(ranges!=0)).sum()))
        if basin=='P11':
            checks[basin]['receiving_lake']=split_lake_ports(data,state)
    return checks


def qualify(args,data):
    from world_model.district_carver import execute
    from world_model.lp_basin_corridor import CorridorUnavailable,SCHEMA
    lookup_file = HERE/'places_r1/out/LOOKUP.json'
    places = load_json(lookup_file)
    prior = earlier_overlap(data)
    matches, kept, wet_ports = [], {}, {}
    def build(profile,label):
        req=args.work/(label+'.json')
        req.write_text(json.dumps(profile),encoding='utf-8')
        returned=execute(req,data,args.out/label)
        state,fields=load_case(args.out/label)
        assert state==returned
        return state,fields
    for i,(basin,index) in enumerate(CASES):
        oid,=[r['obligation_id'] for r in places[basin]['hits']
              if r['obligation_id'] in ('OBL-R127-1-'+basin,'OBL-R128-1-'+basin)]
        row=dict(basin=basin,leg_index=index,obligation=oid)
        if basin=='P7':
            matches.append(dict(row,status='BAY_BINDING_REQUIRED',
                                detail='The October arrow identifies a marine proxy. The receiving bay needs a mapped water identity.'))
            continue
        stage={'P11':35.,'P1':35.,'P4':914.4,'L7':1280.16}.get(basin,0.)
        p=dict(schema=SCHEMA,basin=basin,leg_index=index,native_bbox=None,receiver_stage_m=stage,
               grade_m_per_km=.10,side_grade_m_per_km=1.5)
        try:
            state,full=build(p, f'{i}f')
        except CorridorUnavailable as exc:
            matches.append(dict(row,status='TERRAIN_OPERATOR_REQUIRED',detail=str(exc)))
            continue
        box=np.array(state['system_bbox'])
        raw=full['raw_route_yx']
        positions=tuple((raw-box[:2]).T)
        surface=full['drainage_elevation_m']
        wet=full['receiving_water']
        finite=np.isfinite(surface)
        dry=full['admissible_plain']
        assert not (finite&~(wet|dry)).any() and (finite&wet).sum()==1
        assert full['source_basin'][positions][0] and wet[positions][-1] and dry[positions][:-1].all()
        np.testing.assert_array_equal(full['route_elevation_m'],surface[positions])
        assert np.all(np.diff(surface[positions])<0.) and surface[positions][-1]==stage
        assert np.abs(raw[-1]-raw[-2]).sum()==1
        windows=[]
        mid=raw[len(raw)//2]
        for radius,label in ((5,'s'),(12,'l')):
            cut=np.r_[np.maximum(box[:2],mid-radius),np.minimum(box[2:],mid+radius+1)].tolist()
            cropped,fields=build(dict(p,native_bbox=cut),f'{i}{label}')
            assert cropped['native_bbox']==cut and cropped['system_bbox']==box.tolist()
            roi=np.s_[cut[0]-box[0]:cut[2]-box[0],cut[1]-box[1]:cut[3]-box[1]]
            for k,v in full.items():
                expected=v[roi] if k in ('drainage_elevation_m','receiving_water','source_basin','admissible_plain') else v
                np.testing.assert_array_equal(fields[k],expected,strict=True)
            windows.append(cut)
        if basin=='P11':
            wet_ports[basin]=split_lake_ports(data,state)
        name=f'{basin}_{index}'
        y,x=np.nonzero(finite & ~wet)
        kept[name]=(np.sort((y+box[0])*8192+x+box[1]),np.sort(raw[:,0]*8192+raw[:,1]))
        matches.append(dict(row,status='SPLIT_CANDIDATE' if state['source_split_requires_internal_divide'] else 'PASS',
                            full_folder=f'{i}f',source_yx=raw[0].tolist(),shore_yx=raw[-1].tolist(),
                            grade_cells=int(finite.sum()),raw_stations=len(raw), length_km=state['length_km'],
                            receiving_stage_m=stage,two_exact_windows=windows))
    overlaps=[]
    for i,(first,(ground,route)) in enumerate(kept.items()):
        for other,(ground2,route2) in list(kept.items())[i+1:]:
            overlaps.append(dict(first=first,second=other,
                shared_graded_dry_cells=len(np.intersect1d(ground,ground2,assume_unique=True)),
                shared_route_cells=len(np.intersect1d(route,route2,assume_unique=True))))
    report=dict(cases=matches,prior_corridor_screen=prior,receiving_lake_joins=wet_ports,
                pairwise_intersections=overlaps,lookup_sha256=file_identity(lookup_file)['sha256'])
    (args.out/'EXTENDED.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    verify_inputs()
    if args.out.parent.name.startswith('places_'):
        lookup(args,data)
    else:
        qualify(args,data)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('root','work','out'):
        parser.add_argument('--'+k, type=Path, required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
