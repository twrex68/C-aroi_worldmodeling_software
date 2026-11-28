"""Compare the nine remaining registered detail gaps before choosing a local shore fit."""
import math
import os
from pathlib import Path
import sys

import numpy as np
import rasterio

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'fo38'))
from coast_form import fit
from build import HALO, NO, SIZE, previous, tile
from cearoi_native_geom_v1 import NativeTransform
from chart import inverse
from fine import FineGeography, constrain
from regional_support import shelf
from sites import APPROVED, FRAME, MASTER, STORE, dispatch, save, signed_profiles, verify_production_inputs
from world_model.evidence.fo38.build_o893 import connections
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

OUTPUT = 384


def native_extent(key, width, tf, root):
    yy = (key[0]*SIZE + np.arange(-HALO, width+HALO)+.5)[:,None]
    xx = (key[1]*SIZE + np.arange(-HALO, width+HALO)+.5)[None,:]
    lat, lon = inverse(*np.broadcast_arrays(yy,xx))
    y0,x0 = tf.latlon(0,0)
    y1,x1 = tf.latlon(1,1)
    a,b = (lat-y0)/(y1-y0),(lon-x0)/(x1-x0)
    bounds = [math.floor(a.min())-12,math.floor(b.min())-12,math.floor(a.max())+14,math.floor(b.max())+14]
    declared.require_inside('lp',bounds,root=root)
    return bounds


def details(data, affine, geo, master, reviewed, metrics, masks):
    land, district = geo.d110.window(affine, data.shape[1:])
    base = previous(master, affine, data.shape[1:])
    old = previous(reviewed, affine, data.shape[1:])
    support = shelf(STORE, affine, data.shape[1:], master.crs)
    shelf_cells = support[0] != NO
    base[:,shelf_cells] = support[:,shelf_cells]
    constrain(data,base,old,land & ~district,metrics,masks)
    known = data[0] != NO
    missing = land & district & ~known
    return missing, base, old, shelf_cells


def screen(record, site, geo, master, reviewed, root, known):
    key = tuple(site['tile'])
    result = dict(branch=site['branch'], parent=site['parent'], plate=site['plate'], tile=site['tile'],
        recorded_missing=record['cells'], native_fork=site['native_yx'],
        baseline_bounds=native_extent(key, SIZE, geo.tf, root),
        face_bounds=native_extent(key, OUTPUT, geo.tf, root))
    touching = [list(k) for k in sorted(known) if max(abs(k[0]-key[0]),abs(k[1]-key[1])) <= 1]
    result['ordinary_neighbours'] = touching
    previous_clip, why = tile(geo, master, reviewed, key, regional=True)
    if previous_clip is None:
        return dict(**result, status='HANDOFF', ordinary_result=why)
    before, affine, metrics, masks = previous_clip
    prior_gap, _, _, _ = details(before, affine, geo, master, reviewed, metrics, masks)
    result['reproduced_missing'] = int(prior_gap.sum())
    revised, why = fit(geo, master, reviewed, key, OUTPUT, OUTPUT)
    if revised is None:
        return dict(**result, status='HANDOFF', support_result=why)
    data, affine, metrics, masks = revised
    missing, base, _, shelf_cells = details(data, affine, geo, master, reviewed, metrics, masks)
    wet = data[1] != NO
    reached, is_sea = connections(wet, base[1] == 0., masks['native_marine_seed'])
    add = wet & masks['new_coastal_water']
    short = np.s_[:SIZE,:SIZE]
    unfilled = int(missing[short].sum())
    restored = np.argwhere(prior_gap & is_sea[short])
    outward = int((add & is_sea).sum())
    result.update(remaining_core=unfilled, remaining_export=int(missing.sum()), former_gap_now_open_sea=len(restored),
        former_gap_cells=np.argwhere(prior_gap).tolist(), verified_open_sea_support=outward,
        not_connected=int((wet & ~reached).sum()), local_signed_shelf_cells=int(shelf_cells.sum()),
        fixed_previous=int(masks['fixed'].sum()))
    if result['remaining_export'] == result['not_connected'] == 0 and outward > 0 and not touching:
        result['status'] = 'READY'
    else:
        result['status'] = 'HANDOFF'
    return result


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    inputs = load_json(HERE/'INPUTS.json')
    registry = declared.record()['registry_sha256']
    manifest = load_json(STORE/inputs['release'])
    assert manifest['summary']['registry'] == registry
    assert file_identity(STORE/inputs['queue']) == manifest['files'][inputs['queue']]
    catalog = load_json(STORE/inputs['queue'])
    screen_rows = [r for r in catalog['deferred'] if 'unjoined water or missing ground' in r['reason']
        and r['branch'] != inputs['already_recovered']]
    assert len(screen_rows) == inputs['expected_other_detailed_gaps']
    original = load_json(HERE.parent/'fa33/sites_r2/out/SITES.json')
    verify_production_inputs(original)
    plan = {tuple(r['tile']):r for r in original['queue']}
    seen = {tuple(r['tile']) for r in catalog['completed']}
    profile = signed_profiles()
    geo = FineGeography(root,profile)
    result = dict(status='RUNNING', registry=registry, queue=inputs['queue'], regional_release=inputs['release'], sites=[])
    outcome = args.out/'SURVEY.json'
    with rasterio.open(STORE/MASTER) as master, rasterio.open(load_json(APPROVED)['terrain']) as reviewed:
        for r in sorted(screen_rows, key=lambda item: item['cells']):
            site = plan[tuple(r['tile'])]
            try:
                row = screen(r,site,geo,master,reviewed,root,seen)
            except ValueError as exc:
                row = dict(branch=site['branch'], tile=site['tile'], status='CONSTRUCTION_REFUSAL', reason=str(exc))
            result['sites'].append(row)
            save(outcome,result)
    ready = [r for r in result['sites'] if r['status'] == 'READY']
    ready.sort(key=lambda r: (-r['former_gap_now_open_sea']/max(r['reproduced_missing'],1),r['recorded_missing']))
    result.update(status='PASS', selection=[r['branch'] for r in ready])
    save(outcome,result)


if __name__ == '__main__':
    dispatch(main)
