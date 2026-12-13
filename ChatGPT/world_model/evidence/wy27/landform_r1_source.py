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
from world_model.lp_district_window import INPUTS, SCHEMA
from world_model.lp_ruled_terrain import BLOCK_WIDTH, RuledTerrainPatches
from world_model.obligations import declared
from world_model.safe_io import resolve_asset

HERE = Path(__file__).resolve().parent
XP = HERE.parent/'xp27'
IR = HERE.parent/'ir27/locations_r1/out'
sys.path.insert(0,str(XP))
from current_inputs import digest, read, verify_inputs
from build_patches import REVIEW_SHA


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
