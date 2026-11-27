"""Independently reconstruct the emitted northern stage and check the signed bed samples."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

import numpy as np

from world_model.obligations import declared
from world_model.lp_terrain_bindings import LPGeologyMap

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'xp27'))
from current_inputs import BOX, verify_inputs
from navigation import Sources, read_north


def verify(out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', BOX, root=data)
    verify_inputs()
    owners = sorted(HERE.glob('north_r*_owner.result.json'))
    successful = [p for p in owners if json.loads(p.read_bytes())['exit_code'] == 0]
    folder = HERE / successful[-1].name.split('_owner')[0] / 'out'
    record = json.loads((folder/'NORTHERN_SPINE.json').read_bytes())
    asset = folder/'NORTHERN_SPINE.npz'
    assert record['payload_sha256'] == sha256(asset.read_bytes()).hexdigest()
    src = Sources(data)
    reaches, _, depth, origin, _ = read_north(src)
    pools = src.document(dict(path='ChatGPT/world_model/profiles/carrand_intermediate_basins_approval_v1.json',
                              sha256='72d774b0ffa5e9fbf156b7bc13be84c0a9c4081b637d7376cbeca3ad5170b15d'))
    spans = [r for r in pools['proposal'] if r['proposed_character']=='lake basin']
    stats, stages, levels = [], {}, {}
    with np.load(asset, allow_pickle=False) as a:
        pairs = a['control_native_yx']
        assert len(np.unique(pairs, axis=0)) == len(pairs) == record['accepted_native_controls']
        longitudinal = dict(zip(map(tuple,pairs),zip(a['control_stage_m'],a['control_bed_m'])))
        expected = set()
        problems = {tuple(r['native_yx']) for r in record['shared_points'] if r['stage_range_m']>1e-8}
        for i, reach in enumerate(reaches):
            start, end = reach['source'], reach['destination']
            rows = a['reach_id']==i
            p, chain = a['native_yx'][rows], a['chainage_km'][rows]
            stage, bed = a['stage_m'][rows], a['bed_m'][rows]
            np.testing.assert_array_equal(p, reach['course_native_yx'])
            np.testing.assert_array_equal(chain, reach['chainage_km'])
            ds = np.diff(chain)
            run = ds.copy()
            if start == 'carrand':
                for span in spans:
                    left, right = span['guide_start_km'], span['guide_end_km']
                    run -= np.maximum(0., np.minimum(right,chain[1:])-np.maximum(left,chain[:-1]))
                    mask = (chain>=left) & (chain<=right)
                    assert mask.any() and np.ptp(stage[mask])<1e-8
                    levels[str(left)] = float(stage[mask][0])
            fall = (stage[0]-stage[-1]) * run/run.sum()
            np.testing.assert_allclose(stage[0]-stage, np.r_[0.,np.cumsum(fall)], atol=1e-8,rtol=0)
            for name, val, pixel in [(start,stage[0],p[0]),(end,stage[-1],p[-1])]:
                node = (float(val),pixel.tolist())
                assert stages.setdefault(name,node)==node
            reference = depth[tuple((p-origin).T)]
            np.testing.assert_allclose(stage-bed, reference, rtol=0,atol=1e-8,equal_nan=True)
            for point,z,b,protected in zip(map(tuple,p),stage,bed,a['lake_owned'][rows]):
                if protected or point in problems or not np.isfinite(b):
                    assert point not in longitudinal
                    continue
                expected.add(point)
                np.testing.assert_allclose(longitudinal[point],(z,b),rtol=0,atol=1e-8)
            stats.append(dict(source=start,destination=end,stations=len(p),length_km=float(chain[-1]),
                              minimum_depth_m=float(np.nanmin(reference)),max_grade_m_per_km=float(max(-np.diff(stage)/ds)),
                              min_bed_m=float(np.nanmin(bed)),max_bed_m=float(np.nanmax(bed))))
        assert set(longitudinal)==expected
    controls = LPGeologyMap.load().controls
    for name in ('osul','wuran','carrand'):
        reference = controls['named_lakes']['lakes'][name]['design_surface_m']
        np.testing.assert_allclose(stages[name][0],reference,rtol=0,atol=1e-8)
    assert len(levels)==4
    report=dict(payload_sha256=record['payload_sha256'],native_controls=len(pairs),
                unresolved_coincident_positions=len(problems),nodes=stages,flat_pool_levels_m=levels,reaches=stats,
                inland_stations=sum(r['stations'] for r in stats if r['destination']!='falls_head'),
                minimum_inland_centre_depth_m=min(r['minimum_depth_m'] for r in stats if r['destination']!='falls_head'),
                maximum_water_grade_m_per_km=max(r['max_grade_m_per_km'] for r in stats))
    out.mkdir(exist_ok=True,parents=True)
    (out/'NORTHERN_READBACK.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    verify(args.out)
