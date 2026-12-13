"""Fit the dry plain reaches of the authored LP rivers between their exact mapped controls."""
import argparse
import hashlib
import json
import os
import traceback
from pathlib import Path

import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model import lp_mega_rivers as ink, lp_river_meanders as rivers
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent
ROOT = HERE.parents[3]
FINE_STEP = 50.
MIN_REACH = 5000.


def intervals(distance, allowed):
    """Use complete eligible runs. Retreat two fine stations from an internal boundary."""
    changes = np.diff(np.r_[False, allowed, False].astype(np.int8))
    result = []
    for a, stop in zip(np.flatnonzero(changes == 1), np.flatnonzero(changes == -1), strict=True):
        first = int(a + (2 if a else 0))
        last = int(stop - 1 - (2 if stop < len(allowed) else 0))
        if first < last and distance[last] - distance[first] >= MIN_REACH:
            result.append((first, last))
    return result


def clip_vertices(guide, measure, lo, hi):
    if lo == 0 and hi == measure[-1]:
        return guide
    ends = np.column_stack([np.interp([lo, hi], measure, col) for col in guide.T])
    return np.vstack((ends[0], guide[(lo < measure) & (measure < hi)], ends[1]))


def fit_all(out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=data)
    assert file_identity(data/rivers.TRANSFORM)['sha256'] == rivers.TRANSFORM_SHA
    assert file_identity(ROOT/ink.REFERENCE['path'])['sha256'] == ink.REFERENCE['sha256']
    transform = NativeTransform.from_json(data/rivers.TRANSFORM)
    graph = load_json(ROOT/ink.REFERENCE['path'])
    signed_outlets = {key for lake in graph['divergent_lakes'] for outlet in lake['outlets'] for key in outlet['edge_ids']}
    parts = []
    records = []
    for source in graph['edges']:
        edge, approach = ink.fitting_edge(ROOT, source)
        guide = np.asarray(edge['native_yx'], dtype=float)
        arc = rivers.chain(guide, transform)
        summary = dict(edge=edge['id'], system=edge['system_id'], source_length_m=float(arc[-1]),
                       direction=edge['flow'], intervals=[], exclusions=[])
        records.append(summary)
        if edge['id'] in signed_outlets:
            summary['signed_outlet_controls'] = 'releases/northeastern-lake-complete-water-grade-controls-v1.json'
            continue
        origin = np.maximum(0, np.floor(guide.min(axis=0)).astype(int)-32)
        end = np.minimum(graph['native_shape'], np.ceil(guide.max(axis=0)).astype(int)+33)
        box = [*map(int, origin), *map(int, end)]
        valid, high, inputs = rivers.terrain_context(data, box, protect_rift_rim=approach is not None)
        summary.update(box=box, geography=inputs, approach=approach)
        s, nominal = rivers.stations(guide, transform)
        yx = np.floor(nominal-origin+.5).astype(int)
        # Keep enough margin for smoothing at protected class boundaries.
        permitted = valid[tuple(yx.T)]
        if not permitted.all():
            safe = ndimage.binary_erosion(valid, structure=np.ones((3, 3), bool))
            permitted = safe[tuple(yx.T)]
        selected = intervals(s, permitted)
        for a, b in selected:
            lo, hi = float(s[a]), float(s[b])
            clipped = clip_vertices(guide, arc, lo, hi)
            local = dict(edge, native_yx=clipped.tolist())
            try:
                values, measures = rivers.fit(local, graph, transform, valid, high, origin, 600., 27, fit_tight_turns=True)
            except rivers.ContractError as exc:
                summary['exclusions'].append(dict(start_m=lo, end_m=hi, reason=str(exc)))
                continue
            position = len(parts)
            parts.append(values)
            summary['intervals'].append(dict(part=position, guide_start_m=lo, guide_end_m=hi,
                         first=clipped[0].tolist(), last=clipped[-1].tolist(), stations=len(values['chainage_m']), **measures))
    assert parts and len(records) == 19 and len({r['system'] for r in records}) == 7
    lengths = [len(p['chainage_m']) for p in parts]
    path = out/'plain-river-courses-50m.npz'
    np.savez_compressed(path, native_yx=np.concatenate([p['native_yx'] for p in parts]),
                        chainage_m=np.concatenate([p['chainage_m'] for p in parts]),
                        offsets=np.r_[0, np.cumsum(lengths)])
    doc = dict(registry=declared.record()['registry_sha256'], graph=ink.REFERENCE, step_m=FINE_STEP,
               code={p.name:file_identity(p)['sha256'] for p in [Path(__file__),Path(rivers.__file__),Path(ink.__file__)]},
               file=file_identity(path), edges=records)
    (out/'COURSES.json').write_text(json.dumps(doc, indent=2, allow_nan=False)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True, type=Path)
    args, _ = parser.parse_known_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        fit_all(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
