"""Measure the physical gap to each locked parent and check other same-rank paths within that family."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
import os
from pathlib import Path
import tempfile
import traceback

import numpy as np

from build import CONTROL, FRAME, HERE, POLICY, save, ship, zipped
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


def foot(points, starts, ends):
    # Both child endpoints against all candidate parent segments in the same native frame.
    delta = ends - starts
    length2 = np.einsum('ij,ij->i', delta, delta)
    offsets = points[:, None, :] - starts
    along = np.divide(np.einsum('pij,ij->pi', offsets, delta), length2,
                      out=np.zeros(offsets.shape[:2]), where=length2 > 0).clip(0, 1)
    projected = starts + along[:, :, None] * delta
    distance = np.linalg.norm(projected - points[:, None, :], axis=2)
    return distance, projected, along


def segments(path):
    if len(path) == 1:
        return path, path
    return path[:-1], path[1:]


def percentiles(values):
    q = np.percentile(values, [0, 50, 90, 95, 99, 100])
    return dict(zip(('min','median','p90','p95','p99','max'), q.tolist()))


def run(args):
    root_dir = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=root_dir)
    policy = load_json(POLICY)
    store = Path(policy['destination'])
    net = load_json(store/'restart/fjords/s13/network.json')
    transform = NativeTransform.from_json(root_dir/FRAME)
    assert net['source_sha256'] == file_identity(root_dir/CONTROL)['sha256']
    with np.load(store/'drainage/fjords/s13/parent-roots.npz') as arrays:
        parent = arrays['parent_index']
        root = arrays['root_index']
    paths, roles, names, discrepancies = [], [], [], {}
    groups = defaultdict(list)
    for chunk in net['chunks']:
        base = store / f"drainage/fjords/s13/chunks/{chunk['first']:06d}"
        with gzip.open(base/'attributes.json.gz', 'rt', encoding='utf-8') as f:
            attrs = json.load(f)
        with np.load(base/'geometry.npz') as z:
            geom = z['native_yx']
            offsets = z['feature_offsets']
            first = z['first_endpoint_to_parent_native_cells']
            last = z['last_endpoint_to_parent_native_cells']
        for j, feat in enumerate(attrs):
            i = chunk['first'] + j
            paths.append(geom[offsets[j]:offsets[j+1]])
            names.append(feat['id'])
            roles.append(feat['order'])
            groups[(int(root[i]), feat['order'])].append(i)
            best = min(first[j], last[j])
            if parent[i] >= 0 and best > 1:
                discrepancies[i] = best
    assert len(discrepancies) == 4440
    group_segments = {}
    for key, members in groups.items():
        left, right, owner = [], [], []
        for i in members:
            a,b = segments(paths[i])
            left.append(a)
            right.append(b)
            owner.append(np.full(len(a), i, dtype=np.int32))
        group_segments[key] = np.concatenate(left), np.concatenate(right), np.concatenate(owner)
    result, buckets, close_alt = [], defaultdict(list), Counter()
    for i, archived in discrepancies.items():
        target = int(parent[i])
        endpoints = paths[i][[0, -1]]
        starts, stops = segments(paths[target])
        distances, snapped, along = foot(endpoints, starts, stops)
        ep,k = np.unravel_index(distances.argmin(), distances.shape)
        separation = float(distances[ep,k])
        assert np.isclose(separation, archived, atol=1e-10, rtol=0)
        child = endpoints[ep]
        dest = snapped[ep,k]
        midlat = transform.latlon(*(0.5*(child+dest)))[0]
        scale = np.asarray(transform.step_km(midlat))
        km = float(np.linalg.norm((child-dest)*scale))
        a,b,owner = group_segments[(int(root[i]), roles[target])]
        # Self, assigned parent, and descendants can never be independent competing upstream receivers.
        possible = (owner != i) & (owner != target)
        descendants = parent[owner]
        while np.any(descendants >= 0):
            possible &= descendants != i
            active = descendants >= 0
            descendants[active] = parent[descendants[active]]
        # Bounding boxes give exact rejection for a one-pixel closed neighborhood about either endpoint.
        low,high = np.minimum(a,b), np.maximum(a,b)
        within = np.zeros(len(a), dtype=bool)
        for point in endpoints:
            within |= ((low <= point+1) & (high >= point-1)).all(axis=1)
        mask = possible & within
        alternatives = []
        if mask.any():
            measured,_,_ = foot(endpoints, a[mask], b[mask])
            alt_ids = np.unique(owner[mask][measured.min(axis=0)<=1])
            alternatives = [names[j] for j in alt_ids]
        if alternatives:
            close_alt[roles[i]] += 1
        buckets[roles[i]].append((separation, km))
        result.append(dict(child=names[i], parent=names[target], root=names[int(root[i])], role=roles[i],
            closest_child_endpoint='first' if ep == 0 else 'last', child_endpoint_native_yx=child.tolist(),
            parent_segment=int(k), fraction=float(along[ep,k]), parent_target_native_yx=dest.tolist(),
            gap_native_pixels=separation, local_gap_km=km, same_family_same_parent_order_within_one_pixel=alternatives))
    table = {}
    for name, rows in buckets.items():
        pix, km = np.array(rows).T
        table[name] = dict(links=len(rows),native_distance=percentiles(pix),physical_distance_km=percentiles(km),
                           by_pixel_gap_1to2_2to5_5to10_over10=np.histogram(pix, bins=[1,2,5,10,np.inf])[0].tolist(),
                           close_alternative_same_family_links=close_alt[name])
    summary = dict(status='PASS', discrepancy_count=len(result), by_order=table,
        physical_distance_km=percentiles([r['local_gap_km'] for r in result]),
        alternative_links=sum(close_alt.values()),source_sha256=net['source_sha256'],
        explanation='Targets retain the assigned parent and closest point on its unmodified polyline. The kilometer gap is the local-metric length between these endpoints. A one-native-pixel separation is only a diagnostic threshold. Alternative geometries have the same root and assigned parent order, and cannot be descendants. They are not reassignment instructions.')
    with tempfile.TemporaryDirectory(dir=args.work) as t:
        folder=Path(t)
        payload=folder/'joins.json.gz'
        receipt=folder/'diagnostic.json'
        zipped(payload,result)
        save(receipt,summary)
        outcome=ship('lp-fjord-network-join-gaps-v1',{'drainage/fjords/s13/parent-gap-targets.json.gz':payload,
            'restart/fjords/s13/parent-gap-diagnostics.json':receipt},dict(parent_gap_targets=len(result)),policy,args.work)
    with gzip.open(store/'drainage/fjords/s13/parent-gap-targets.json.gz','rt',encoding='utf-8') as f:
        assert json.load(f)==result
    assert load_json(store/'restart/fjords/s13/parent-gap-diagnostics.json')==summary
    save(args.out/'GAPS.json',dict(**summary,release=outcome['release'],sha256=outcome['release_sha256']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
