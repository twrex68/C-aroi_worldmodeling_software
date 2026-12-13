"""Build the southern Riftlands contact weights, or verify their native journal readback."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np

from cearoi_native_geom_v1 import NativeTransform
from world_model import lp_rift_edge as edge
from world_model.district_carver import execute
from world_model.lp_district_window import SCHEMA
from world_model.lp_ruled_terrain import RuledTerrainPatches
from world_model.obligations import declared
from world_model.safe_io import resolve_asset

HERE = Path(__file__).resolve().parent
XP = HERE.parent/'xp27'
IR = HERE.parent/'ir27/locations_r1/out'
sys.path.insert(0,str(XP))
from current_inputs import digest, read, verify_inputs
from build_patches import REVIEW_SHA
from verify_entry import journal


PATCH = XP/'patches_r1/out/PATCHES.json'
PATCH_SHA = '184af56333f6ae4cc4733174b3dce8ed4ad2ca4a296b48c8f1b3e35a5d0cee18'
TRANSFORM = 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
TRANSFORM_SHA = 'c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
BOX = [3336,5256,3480,5400]


def build(root, native):
    assert digest(PATCH) == PATCH_SHA and digest(IR/'LOCATIONS.json') == REVIEW_SHA
    review = next(r for r in read(IR/'LOCATIONS.json')['locations'] if r['block'] == list(edge.BLOCK))
    path = IR/review['file']
    assert path.name == 'b35_55.npz' and digest(path) == review['file_sha256'] and review['bbox'] == BOX
    patches = read(PATCH)
    RuledTerrainPatches(patches)
    record = next(b for b in patches['blocks'] if (b['block_y'],b['block_x']) == edge.BLOCK)
    assert record['source_crop_sha256'] == review['file_sha256'] and record['form_code'] == 4
    transform_path = resolve_asset(native,TRANSFORM)
    assert digest(transform_path) == TRANSFORM_SHA
    transform = NativeTransform.from_json(transform_path)
    # The native LP axes are orthogonal. This discretization must be requalified for rotated grids.
    jac = transform.jacobian()
    assert jac[0,1] == jac[1,0] == 0
    with np.load(path,allow_pickle=False) as crop:
        mask,ctx = crop['remaining'],crop['context']
        np.testing.assert_array_equal(crop['bbox'],BOX)
        top,left = BOX[:2]
        y,x = np.indices(mask.shape)
        dy,dx = transform.step_km(transform.latlon(y+top,x+left)[0])
        floor = ctx == 16
        plain = (ctx == 4) | (ctx == 5)
        assert np.all(crop['dry'][mask]) and np.all(crop['geology_bits'][mask] == 0)
        assert np.all(crop['partition_class'][mask] == 12)
        assert np.all(crop['named_lake'][mask] == 0) and not np.any(crop['adjoining_plain_weights'][mask])
        yy,xx = np.nonzero(mask)
        edges = {}
        for name,(sy,sx) in zip(('north','east','south','west'),edge.STEPS,strict=True):
            outside = ~mask[yy+sy,xx+sx]
            iy,ix = yy[outside]+sy,xx[outside]+sx
            assert (floor[iy,ix] | plain[iy,ix]).all()
            np.testing.assert_array_equal(floor[iy,ix],(crop['geology_bits'][iy,ix] & 4) != 0)
            edges[name] = dict(rift=int(floor[iy,ix].sum()),plain=int(plain[iy,ix].sum()))
        assert sum(r['rift'] for r in edges.values()) == 160 and sum(r['plain'] for r in edges.values()) == 168
        weights = edge.harmonic_plain_share(mask,floor,plain,dy,dx)
    assert len(weights) == record['cells'] == 3081
    return dict(schema='lp-rift-edge-plain-share-v1',authority='D-111',block=list(edge.BLOCK),
                weight_scale=edge.SCALE,rows=record['rows'],plain_share=weights.tolist(),
                boundary_faces=edges,review_crop_sha256=review['file_sha256'],patch_sha256=PATCH_SHA,
                native_transform_sha256=TRANSFORM_SHA,source_registry_sha256=declared.record()['registry_sha256'],
                rule='Physical face-weighted harmonic interpolation from the detailed rift to adjoining plains. '
                     'Zero denotes rift-margin relief, one denotes adjoining plain relief. This is a mixing '
                     'coefficient for the approved dry side. The rift floor supplies no elevation to this blend.')


def main(args):
    native = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',BOX,root=native)
    verify_inputs()
    args.out.mkdir(exist_ok=True,parents=True)
    if args.out.parent.name.startswith('landform_'):
        document = build(args.root,native)
        (args.out/'RIFT_EDGE.json').write_bytes((json.dumps(document,separators=(',',':'))+'\n').encode())
    elif args.out.parent.name.startswith('landcheck_'):
        check(args,native)
    else:
        raise ValueError('Expected a named landform or landcheck owner')


def check(args,native):
    control = read(resolve_asset(args.root,edge.REFERENCE['path']))
    checkpoint = XP/'checkpoint/RETENTION.json'
    assert digest(checkpoint) == '47c674da2e22f18ea0bd9663dd2790a15fb90501165ad353e109a7e5dc358342'
    retained = {r['path']:r['sha256'] for r in read(checkpoint)['files']}
    parent = {}
    for index, name in enumerate(('b35_55','b35_55_inner')):
        old = XP/'entry_r1/out'/name/'journal/commit-000001.json'
        assert digest(old) == retained[old.relative_to(args.root).as_posix()]
        previous,before,payload = journal(old)
        assert digest(payload) == retained[payload.relative_to(args.root).as_posix()]
        request = previous['request']
        assert request['schema'] == SCHEMA and request['operation'] == 'bind'
        box = request['native_bbox']
        declared.require_inside('lp',box,root=native)
        request_path = args.work/(name+'.json')
        request_path.write_text(json.dumps(request),encoding='utf-8')
        state = execute(request_path,native,args.out/name)
        saved,now,_ = journal(args.out/name/'journal/commit-000001.json')
        assert saved == state and state['geography']['rift_edge_plain_share'] == edge.REFERENCE
        assert set(now) == set(before) | {'rift_edge_plain_share'}
        for field,data in before.items():
            np.testing.assert_array_equal(now[field],data,strict=True)
        weight = now['rift_edge_plain_share']
        mask = weight != edge.OUTSIDE
        np.testing.assert_array_equal(mask,before['ruled_terrain_form'] == 4)
        assert weight.dtype == np.uint16 and state['rift_edge_plain_share']['cells'] == int(mask.sum())
        if index == 0:
            assert box == BOX
            parent = now
        else:
            crop = np.s_[box[0]-BOX[0]:box[2]-BOX[0],box[1]-BOX[1]:box[3]-BOX[1]]
            for field in now:
                np.testing.assert_array_equal(now[field],parent[field][crop],strict=True)
    # Check each balance independently against the surveyed contacts and native metric.
    # A rounded value can differ by one basis point from its rounded neighbours' weighted mean.
    path = IR/'b35_55.npz'
    assert digest(path) == control['review_crop_sha256']
    geo = resolve_asset(native,TRANSFORM)
    assert digest(geo) == TRANSFORM_SHA
    transform = NativeTransform.from_json(geo)
    with np.load(path,allow_pickle=False) as review:
        target, context = review['remaining'],review['context']
        weights = parent['rift_edge_plain_share']
        np.testing.assert_array_equal(target,weights != edge.OUTSIDE)
        assert (review['partition_class'][target] == 12).all() and not parent['rift_floor'][target].any()
        assert not parent['fjord_district'][target].any() and not parent['named_lake_id'][target].any()
        assert int(target.sum()) == 3081
        rows,cols = np.indices(weights.shape)
        lat = transform.latlon(rows+BOX[0],cols+BOX[1])[0]
        h,w = transform.step_km(lat)
        h,w = np.broadcast_arrays(h,w)
        contacts = {0:[],1:[]}
        residual = []
        for y,x in np.argwhere(target):
            numerator = denominator = 0.
            for yy,xx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
                across,along = (w,h) if x == xx else (h,w)
                length = (across[y,x] + across[yy,xx])/2
                if target[yy,xx]:
                    value = int(weights[yy,xx])
                    distance = (along[y,x]+along[yy,xx])/2
                else:
                    kind = int(context[yy,xx])
                    assert kind in (4,5,16) and bool(parent['rift_floor'][yy,xx]) == (kind == 16)
                    side = int(kind != 16)
                    value = side*edge.SCALE
                    contacts[side].append(int(weights[y,x]))
                    distance = along[y,x]/2
                numerator += value*length/distance
                denominator += length/distance
            residual.append(abs(int(weights[y,x])-numerator/denominator))
        assert max(residual) <= 1 and [len(contacts[i]) for i in (0,1)] == [160,168]
        assert np.median(contacts[0]) < np.median(weights[target]) < np.median(contacts[1])
        result = dict(block=list(edge.BLOCK),area_native_cells=int(target.sum()),bbox=BOX,nested_bbox=box,
                      protected_or_outside_cells=int((~target).sum()),unchanged_fields=sorted(before),
                      detailed_rift_cells_unchanged=int(parent['rift_floor'].sum()),
                      source=control['review_crop_sha256'],production_control=edge.REFERENCE,
                      plain_share_p0_p50_p100=np.percentile(weights[target]/edge.SCALE,[0,50,100]).tolist(),
                      median_plain_share_at_rift_faces=float(np.median(contacts[0])/edge.SCALE),
                      median_plain_share_at_plain_faces=float(np.median(contacts[1])/edge.SCALE),
                      rift_contact_faces=len(contacts[0]),plain_contact_faces=len(contacts[1]),
                      maximum_weighted_balance_residual_basis_points=max(residual),
                      all_historical_fields_exact=True,nested_fields_exact=True,heights_written=False)
    (args.out/'LAND_CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    args = parser.parse_args()
    try:
        main(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
