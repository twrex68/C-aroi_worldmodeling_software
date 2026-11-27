"""Extract complete terrain-derived networks at three scales from the signed valley trials."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.completion import canonical_bytes
from world_model.lake_divergence import SHAPES, TRANSFORMS, checked, require
from world_model.lake_tributaries import DEFAULT_THRESHOLDS_KM2, build_tributaries
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / 'mr27'
sys.path.insert(0, str(PRIOR))
from current_inputs import verify_inputs

RETENTION_SHA256 = 'a100449926be18c7cc5a4d7246ddcf96b5359c9725a4ebe9888e2834b405bcdf'
SOURCE_REVISION = 'fa235503dc8c04de83ddd4269e580a057ee1d8de'
CASES = (('d000', 'lp', 35.), ('d001', 'lp', 105.),
         ('d100', 'arisca_ulthwain', 35.), ('d101', 'arisca_ulthwain', 105.))


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    for sheet, shape in SHAPES.items():
        declared.require_inside(sheet, [0, 0, *shape], root=data)
    bindings = verify_inputs()
    retention = PRIOR / 'checkpoint/RETENTION.json'
    require(file_identity(retention)['sha256'] == RETENTION_SHA256, 'Changed source-round retention')
    retained = {r['path']: r for r in load_json(retention)['files']}

    def retained_identity(path):
        rel = path.relative_to(args.root).as_posix()
        identity = file_identity(path)
        entry = retained[rel]
        require(all(identity[k] == entry[k] for k in ('bytes', 'sha256')), 'Changed source file: ' + rel)
        return dict(path=rel, sha256=identity['sha256'])

    result = dict(schema='terrain-feeder-networks-v1', authority='D-112',
                  source_revision=SOURCE_REVISION, source_retention_sha256=RETENTION_SHA256,
                  source_registry_sha256=bindings['registry_sha256'],
                  code={p.name:file_identity(p)['sha256'] for p in
                        (HERE.parents[1]/'lake_tributaries.py', HERE.parents[1]/'lake_divergence.py',
                         Path(__file__).resolve())},
                  row_order='native y, x', contributing_area_unit='km2',
                  area_basis='Finite eligible dry land outside the existing main channels, counted to first contact. '
                             'Native affine footprints integrated on the registered sphere.',
                  thresholds_km2=list(DEFAULT_THRESHOLDS_KM2),
                  threshold_basis='Engineering stream-initiation sensitivity, 250, 1000 and 5000 square kilometres.',
                  path_encoding='For threshold index i, partition t{i}_path_node by t{i}_path_offsets. '
                                'Each member indexes node_yx in upstream-to-downstream order. Follow the last '
                                'receiver_yx into the next reach or the exact channel or coast cell. '
                                'All distinct last dry cells and deliveries before thresholding are also saved.',
                  cases=[])
    for case, sheet, stage in CASES:
        folder = PRIOR / 'divlow_r1/out' / case / 'journal'
        journal_path = folder / 'commit-000001.json'
        journal_ref = retained_identity(journal_path)
        journal = load_json(journal_path)
        state = journal['state']
        request = state['request']
        require(journal['signature'] == sha256(canonical_bytes(state)).hexdigest(),
                'Invalid terrain state signature')
        require(request['sheet'] == sheet and request['lake_stage_m'] == stage
                and request['stage_basis'] == 'engineering_trial' and request['native_bbox'] is None
                and state['native_bbox'] == state['system_bbox'] and state['status'] == 'BOUNDED_NATIVE_TRIAL'
                and state['water_stage_at_every_sea_mouth_m'] == 0.
                and state['transform']['sha256'] == TRANSFORMS[sheet]
                and bindings['files'][request['network']['path']] == request['network']['sha256'],
                'Expected a complete registered 35 or 105 m outlet trial')
        declared.require_inside(sheet, state['native_bbox'], root=data)
        blob = journal['blob']
        asset = resolve_asset(folder, blob['path'])
        blob_ref = retained_identity(asset)
        require(blob_ref['sha256'] == blob['sha256'] and asset.stat().st_size == blob['bytes'],
                'Terrain payload disagrees with its journal')
        transform = NativeTransform.from_json(checked(data, state['transform']))
        with np.load(asset, allow_pickle=False) as fields:
            arrays, report = build_tributaries(fields, state['native_bbox'], transform)
        target = args.out / (case + '.npz')
        np.savez_compressed(target, **arrays)
        result['cases'].append(dict(case=case, sheet=sheet, water_body=request['water_body'],
                                    lake_stage_trial_m=stage, native_bbox=state['native_bbox'],
                                    transform=state['transform'], journal=journal_ref, source_blob=blob_ref,
                                    archive=dict(path=target.name, sha256=file_identity(target)['sha256']),
                                    **report))
    (args.out / 'FEEDERS.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n',
                                            encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root', 'work', 'out'):
        parser.add_argument('--' + key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
