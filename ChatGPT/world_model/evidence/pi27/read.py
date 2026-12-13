"""Rebuild native source, strait, coastline and downhill checks independently of the P9 constructor."""
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_basin_corridor import RANGES
from world_model.lp_district_window import INPUTS, grid_window
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import load_json
from build import HERE, inputs, load_output, main

sys.path.insert(0,str(HERE.parent/'tf27'))
from check_feeders import downhill, terminals


def read(args):
    data = Path(os.environ['CEAROI_ROOT'])
    inputs(data)
    finished = max(HERE.glob('build_r*/out/BUILD.json'),key=lambda p:int(p.parents[1].name.rsplit('_r',1)[1])).parent
    results = []
    for trial in load_json(finished/'BUILD.json'):
        state, fields = load_output(finished/trial['folder'])
        box = state['native_bbox']
        declared.require_inside('lp',box,root=data)
        origin = np.array(box[:2])
        z = fields['surface_m']
        land = np.isfinite(z)
        route = fields['raw_route_yx'] - origin
        route_index = np.ravel_multi_index(route.T,z.shape)
        cls = grid_window(data/INPUTS['partition'][0],'cls',box)
        lake = grid_window(data/INPUTS['partition'][0],'lake_id',box)
        sea = (cls == 0) & (lake == 0)
        ranges = grid_window(data/RANGES[0],'range_id',box)
        np.testing.assert_array_equal(fields['original_ocean'],sea)
        np.testing.assert_array_equal(fields['range_mask'],ranges>0)
        tr = NativeTransform.from_json(data/TRANSFORM)
        lat, _ = tr.latlon((box[0]+box[2]-1)/2, (box[1]+box[3]-1)/2)
        points = np.argwhere(ranges==11)*np.asarray(tr.mean_step_km(lat))
        _, _, vt = np.linalg.svd(points - points.mean(axis=0), full_matrices=False)
        assert abs(np.dot(vt[0],state['range_axis_yx'])) > 1.-1.e-12
        assert not (land & (fields['r124_interior'] | (ranges>0) | np.isin(cls,[4,5,6]) | (lake>0))).any()
        updated_wet = sea.copy()
        updated_wet[land] = z[land] <= 0.
        np.testing.assert_array_equal(updated_wet,sea)
        ocean_ids,_ = ndimage.label(sea)
        receiver_id = ocean_ids[tuple(route[-1])]
        witness = np.asarray(state['ruled_leg']['ledger_point_yx']) - origin
        assert receiver_id > 0 and ocean_ids[tuple(witness)] == receiver_id
        component = ocean_ids == receiver_id
        sides = [label for label,edge in [('north',component[0]),('south',component[-1]),
                         ('east',component[:,-1]),('west',component[:,0])] if edge.any()]
        assert sides and route[-1,1] > route[0,1]
        assert sea[tuple(route.T)].sum() == 1 and not sea[tuple(route[-2])] and np.abs(route[-2]-route[-1]).sum()==1
        labels_rel = 'v3_new_world/modeling/intermediates/rf1/basin_inventory2_20261004_w1_lp/lp_depression_labels.npz'
        with np.load(data/labels_rel,allow_pickle=False) as file:
            labels = file['labels'][box[0]:box[2],box[1]:box[3]]
        # The independent original basin identity is the signed P9 inventory label.
        np.testing.assert_array_equal(fields['source_basin'],labels==11543)
        assert labels[tuple(route[0])] == 11543
        remainder = (labels==11543) & ~land
        assert np.all((fields['r124_interior'] | (ranges>0))[remainder])
        receiver,_=downhill(z,box,NativeTransform.from_json(data/TRANSFORM))
        end=terminals(receiver)
        assert (end[land.ravel()]==route_index[-1]).all()
        np.testing.assert_array_equal(receiver[route_index[:-1]],route_index[1:])
        assert np.all(np.diff(z.ravel()[route_index])<0.) and z.ravel()[route_index][-1]==0.
        exterior = fields['rough_outside_valley']
        np.testing.assert_array_equal(z[exterior],fields['background_m'][exterior])
        assert np.all(z[land] <= fields['background_m'][land]+1.e-9)
        core = exterior & (fields['membership']>.5)
        assert core.any()
        rises = z[core] - fields['plain_datum_m'][core]
        assert rises.min()>0.
        results.append(dict(trial_relief_m=trial['trial_relief_m'],length_km=state['length_km'],
            raw_stations=len(route),finite_cells=int(land.sum()),source_basin_cells=int(fields['source_basin'].sum()),
            source_basin_cells_in_surface=int(np.sum(land & fields['source_basin'])),rough_route_cells=state['rough_route_cells'],
            source_height_m=float(z.ravel()[route_index[0]]),mouth_height_m=float(z.ravel()[route_index[-1]]),
            source_yx=state['source_yx'],mouth_yx=state['shore_yx'],ocean_edges=sides,
            connected_ocean_cells_in_window=int(component.sum()),changed_wet_dry_cells=0,
            protected_range_cells_in_window=int((ranges>0).sum()),range_ids_in_window=np.unique(ranges[ranges>0]).tolist(),
            remaining_source_cells=int(remainder.sum()),remaining_by_class={int(k):int((remainder & (cls==k)).sum()) for k in np.unique(cls[remainder])},
            native_mask_sha256=hashlib.sha256(np.packbits(sea).tobytes()).hexdigest(),
            unintended_sinks=0,extra_wet_contacts=int((land&sea).sum())-1,exterior_hill_cells=int(exterior.sum()),
            exterior_median_rise_m=float(np.median(rises)),p90_exterior_rise_m=float(np.percentile(rises,90)),
            largest_valley_cut_m=float(np.nanmax(fields['background_m']-z)),exact_tiles=trial['tiles']))
    assert results[0]['source_yx']==results[1]['source_yx'] and results[0]['mouth_yx']==results[1]['mouth_yx']
    assert results[1]['exterior_median_rise_m']>results[0]['exterior_median_rise_m']
    (args.out/'READBACK.json').write_text(json.dumps(dict(status='PASS',build=finished.parent.name,cases=results),indent=2)+'\n',encoding='utf-8')


def source_audit(args):
    from world_model.lp_isthmus_valley import GUIDE
    from build import ROOT
    data = Path(os.environ['CEAROI_ROOT'])
    inputs(data)
    case = HERE/'build_r1/out/0f'
    state, fields = load_output(case)
    box = state['system_bbox']
    declared.require_inside('lp',box,root=data)
    cls = grid_window(data/INPUTS['partition'][0], 'cls', box)
    lakes = grid_window(data/INPUTS['partition'][0], 'lake_id', box)
    _, original = load_output((ROOT/GUIDE).parents[1])
    finite = np.isfinite(fields['surface_m'])
    source = fields['source_basin']
    dry = original['admissible_plain'] & (cls==12) & (lakes==0) & ~fields['range_mask'] & ~fields['r124_interior']
    comp,_ = ndimage.label(dry)
    joined = np.unique(comp[finite & dry])
    ready = dry & np.isin(comp,joined[joined>0])
    ranges = grid_window(data/RANGES[0],'range_id',box)
    result = dict(source_cells=int(source.sum()),built=int((finite&source).sum()),
        outside_built_by_native_class={int(k):int((source & ~finite & (cls==k)).sum()) for k in np.unique(cls[source&~finite])},
        source_range_by_id={int(k):int((source & (ranges==k)).sum()) for k in np.unique(ranges[source])},
        source_r124=int((source&fields['r124_interior']).sum()),source_range_or_r124=int((source&(fields['r124_interior'] | fields['range_mask'])).sum()),
        remaining_admissible_by_terrain=int((source & dry & ~finite).sum()),can_reach_built_on_admissible=int((source & ready & ~finite).sum()),
        remaining_disjoint_admissible=int((source & dry & ~ready).sum()),
        remaining_terrain_categories={})
    for k in np.unique(cls[source&~finite]):
        target=source & ~finite & (cls==k)
        result['remaining_terrain_categories'][int(k)]=dict(total=int(target.sum()),range=int((target&fields['range_mask']).sum()),
            interior_only=int((target & ~fields['range_mask'] & fields['r124_interior']).sum()),
            no_range_or_interior=int((target & ~fields['range_mask'] & ~fields['r124_interior']).sum()))
    (args.out/'SOURCE.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


def diagnose(args):
    import inspect
    from unittest.mock import patch
    from world_model import lp_isthmus_valley as model
    from world_model.contracts import ContractError
    data = Path(os.environ['CEAROI_ROOT'])
    inputs(data)
    check = model.require
    def capture(condition, message):
        if not condition and message.startswith('Extended P9 source'):
            scope = inspect.currentframe().f_back.f_locals
            finite, ends, route = scope['finite'], scope['terminal'], scope['route_ids']
            rec, origin = scope['receiver'], scope['origin']
            wrong = (ends!=route[-1]) & finite.ravel()
            sinks,count = np.unique(ends[wrong],return_counts=True)
            local = np.column_stack(np.unravel_index(sinks,finite.shape))
            report = dict(wrong_sinks=(local+origin).tolist(),wrong_sinks_cells=count.tolist(),
                route_mismatch_indices=np.flatnonzero(rec[route[:-1]]!=route[1:]).tolist(),finite_cells=int(finite.sum()))
            (args.out/'DIAGNOSIS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        check(condition,message)
    with patch.object(model,'require',capture):
        try:
            model.execute_isthmus(dict(schema=model.SCHEMA,summit_relief_trial_m=750.,valley_half_width_km=12.,
                native_bbox=None),data,args.out/'case')
        except ContractError:
            assert (args.out/'DIAGNOSIS.json').is_file()


if __name__=='__main__':
    jobs = {'source':source_audit,'diag':diagnose,'read':read}
    main(lambda args: jobs[args.out.parent.name.split('_')[0]](args))
