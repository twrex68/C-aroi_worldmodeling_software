"""Source-defined fine-grid shapes and live-array lower bounds for final tiles.

This does not launch erosion and the lower bound is not a peak estimate.
"""
import ast
import json
import sys
import types
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def original_geometry_function(source):
    tree = ast.parse(source)
    matches = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'geom_from_affine']
    assert len(matches) == 1 and matches[0].lineno == 85
    ns = dict(np=np)
    exec(compile(ast.Module(body=matches, type_ignores=[]), '<original affine geometry>', 'exec'), ns)
    return ns['geom_from_affine']


def original_plan_function(source, geom):
    tree = ast.parse(source)
    matches = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == '_iso33_plan']
    assert len(matches) == 1 and matches[0].lineno == 1170
    ns = dict(np=np, json=json, E5=types.SimpleNamespace(geom_from_affine=geom),
              ISO_MIN=1.25, ISO_INV=0.8, ISO33_CHUNK_PX=4000000)
    exec(compile(ast.Module(body=matches, type_ignores=[]), '<bound v48 iso plan>', 'exec'), ns)
    return ns['_iso33_plan']


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    tiles = load_json(bound(cfg['inputs']['final_tile_map']))
    proof = load_json(bound(cfg['inputs']['final_domain_verified']))
    witness = load_json(bound(cfg['inputs']['memory_witness']))
    assert all(x['passed'] for x in (tiles, proof, witness))
    assert tiles['final_domain_independently_verified']
    native_bpc = witness['retained_native_bytes_per_cell']
    model_bpc = witness['retained_model_bytes_per_cell']
    assert (native_bpc, model_bpc) == (56, 200)
    driver = bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8')
    engine = bound(cfg['inputs']['engine_source']).read_text(encoding='utf-8')
    plan = original_plan_function(driver, original_geometry_function(engine))
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    sheet = SGEO.sheet_geom('lp', 7572, 8192)
    prior_geom = load_json(bound(cfg['inputs']['geometry_control']))
    assert np.array_equal(np.asarray(sheet.J), np.asarray(prior_geom['jacobian']))
    assert [sheet.c0, sheet.cy, sheet.cx] == prior_geom['lat_affine']
    assert sheet.dlat_km == prior_geom['ns_km'] and sheet.dlon_km == prior_geom['ew_km_equator']
    rows = []
    for tile in tiles['affected_tile_boxes']:
        bbox = tile['bbox']
        h, w = bbox[1]-bbox[0], bbox[3]-bbox[2]
        original = plan(bbox, (0, 0), (sheet.c0, sheet.cy, sheet.cx),
                        sheet.J, (sheet.dlat_km, sheet.dlon_km), 'fine')
        fiso = original['fiso']
        if fiso >= 1.25 and h >= 16:
            mh, mw = max(8, int(round(h*fiso))), w
            branch = 'rows_up'
        elif fiso >= 1.25 and w >= 16:
            mh, mw = h, max(8, int(round(w/fiso)))
            branch = 'cols_down'
        else:
            mh, mw = original['model_hw']
            branch = original['axis'] or 'native'
        native_cells = h*w
        model_cells = mh*mw
        lower = native_bpc*native_cells + model_bpc*model_cells
        rows.append(dict(tile_id=tile['tile_id'], bbox=bbox,
                         native_shape=[h, w], model_shape=[mh, mw],
                         fiso=float(fiso), branch=branch,
                         native_cells=native_cells, model_cells=model_cells,
                         pre_sediment_live_array_lower_bound_bytes=lower))
    rows.sort(key=lambda row: (-row['pre_sediment_live_array_lower_bound_bytes'], row['tile_id']))
    assert len(rows) == tiles['affected_tiles']
    dest = report.parent / 'CARRAND_FINAL_DRIVER_TILE_PREFLIGHT_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
                              affected_tiles=len(rows),
                              original_geometry_and_iso_planner_used=True,
                              retained_native_bytes_per_cell=native_bpc,
                              retained_model_bytes_per_cell=model_bpc,
                              largest_live_array_lower_bound_bytes=rows[0]['pre_sediment_live_array_lower_bound_bytes'],
                              lower_bound_exceeds_approved_memory_tiles=sum(
                                  row['pre_sediment_live_array_lower_bound_bytes'] > 12_000_000_000 for row in rows),
                              tiles=rows,
                              full_solver_peak_measured=False,
                              output_and_runtime_admissible=False,
                              current_raw_complement_complete=False,
                              whole_fits_complete=False,
                              scope='Exact source-defined fine-grid shape and live-array lower bound only; no erosion job admitted.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
