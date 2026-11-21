"""Read-only repeat of the original cutoff window. Emit observations, including mismatches."""
import argparse
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def repeat(root):
    from l3_plains_stage_v152 import district_latlon_geometry

    evidence = root / 'ChatGPT/world_model/evidence'
    ledger_path = evidence / 'LP_R04_20261025/repair25_approved_cycle_20261101.json'
    retention_path = root / 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
    ledger = read(ledger_path)
    start, end = map(datetime.fromisoformat, ('2026-11-17T06:25:32+00:00', '2026-11-21T04:49:30+00:00'))
    def in_window(receipt):
        return start < datetime.fromisoformat(receipt['written_utc']) <= end
    rows = {}
    ledger_index = Counter(str(Path(row['result']).resolve()) for row in ledger['owners'] if row.get('result'))
    entries = {str(Path(row['result']).resolve()): row for row in ledger['owners'] if row.get('result')}
    balance = read(evidence / 'sm17/checkpoint/before_ledger.json')['production_focused_plan_20261106']['allowance_replacement_20261108']['close_20261109']['new_output_bytes_remaining']
    manifests = {}
    for name in 'sm17 hy17 hp17 rl17 lv18 lt18 lq18 lb19 lf20'.split():
        folder = evidence / name
        check = read(folder / 'checkpoint/CHECKPOINT.json')
        inventory = read(folder / 'checkpoint/RETENTION.json')
        discrepancies = []
        for record in inventory['files']:
            file = root / record['path']
            if not file.is_file() or file.stat().st_size != record['bytes'] or sha(file) != record['sha256']:
                discrepancies.append(record['path'])
        manifests[name] = dict(files=len(inventory['files']), discrepancies=discrepancies)
        results = list(folder.glob('*_owner.result.json'))
        assert len(results) == len(list(folder.glob('*_owner.start.json'))) == check['owners']
        seconds = []
        failures = []
        caps = Counter()
        for path in results:
            receipt = read(path)
            opening = read(Path(receipt['start_record']))
            assert in_window(receipt) and receipt['accounting']['active_processes'] == 0
            assert ledger_index[str(path)] == 1 and entries[str(path)]['seconds'] == receipt['elapsed_seconds']
            assert receipt['elapsed_seconds'] <= opening['limits']['wall_seconds']
            caps[receipt['accounting']['applied_memory_limit_bytes']] += 1
            seconds.append(receipt['elapsed_seconds'])
            if receipt['exit_code'] != 0:
                failures.append(path.name)
        balance += {'rl17': 700000000, 'lv18': 3000000000}.get(name, 0) - check['new_payload_bytes']
        assert balance == check['remaining_output_bytes']
        rows[name] = dict(owners=len(results), seconds=sum(seconds), nonzero=sorted(failures),
                          caps_bytes=caps, bytes=check['new_payload_bytes'], balance=balance)
    prev = root / 'ChatGPT/terrain_progress_audit_20261116/check_r3_owner.result.json'
    assert in_window(read(prev))
    extra = dict(receipt=prev.name, seconds=read(prev)['elapsed_seconds'], ledger_rows=ledger_index[str(prev)],
                 accounted_bytes=read(prev.parent / 'AUDIT_ACCOUNTING.json')['total_retained_bytes'])
    close = evidence / 'lf20/checkpoint'
    overhead = dict(inventory=(close/'RETENTION.json').stat().st_size, summary=(close/'CHECKPOINT.json').stat().st_size,
                    ledger_growth=ledger_path.stat().st_size-(close/'before_ledger.json').stat().st_size,
                    retention_growth=retention_path.stat().st_size-(close/'before_retention.json').stat().st_size)
    payload = sum(item['bytes'] for item in read(close/'RETENTION.json')['files'])
    assert payload + sum(overhead.values()) == rows['lf20']['bytes']
    registry_delta = read(retention_path)['new_payload_bytes_since_audit'] - read(evidence/'sm17/checkpoint/before_retention.json')['new_payload_bytes_since_audit']
    assert sum(row['bytes'] for row in rows.values()) == registry_delta

    source = root / 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v1.json'
    registered = read(source)
    ranges = registered['referee_ranges']
    bank = read(root / registered['lineage']['bank']['path'])
    for key, bounds in ranges.items():
        values = [v for row in bank['examples'].values() for v in row['conditioning_ranges'][key]['parts'].values()]
        assert [min(values), max(values)] == bounds
    for item in [e['frame'] for e in registered['examples'].values()] + list(registered['lineage']['measurement_code']) + [registered['lineage'][k] for k in ('calibration','verification','bank')]:
        assert sha(root / item['path']) == item['sha256']
    def failures(row, bounds):
        return [key for key, (lo, hi) in bounds.items() if not lo <= row[key] <= hi]
    baseline = []
    for stage in ('probe_r3','probe_r6'):
        for row in read(evidence/f'lb19/{stage}/out/REPORT.json')['rows']:
            if 'failed' in row:
                baseline.append(dict(stage=stage, case=row['case'], seed=row['seed'], refusal=row['failed'].splitlines()[-1]))
                continue
            baseline.append(dict(stage=stage, case=row['case'], seed=row['seed'], variant=row.get('variant','mid'),
                                 outside=failures(row['referee'],ranges), values={k:row['referee'][k] for k in ranges}))
    probe = read(evidence/'lf20/probe_r1/out/REPORT.json')
    assert sha(source) == probe['registered_profile_sha256']
    gates = []
    for row in probe['rows']:
        outside = failures(row['referee'], ranges)
        assert (not outside) == row['gate_passed']
        gates.append(dict(case=row['case'], seed=row['seed'], texture=row['texture'], outside=outside))
    by_case = {(r['case'],r['seed']):r for r in probe['rows'] if r['texture'] == .2}
    for other in read(evidence/'lf20/probe_r2/out/REPORT.json')['rows']:
        assert other['referee'] == by_case[other['case'],other['seed']]['referee']
    cfg = read(evidence/'bf14/baseline_r1/out/CONFIG.json')['frame']
    shape = (509,509)
    frame = dict(cfg,H=509,W=509,lon_w=84.,dlon_deg=.99*cfg['dlon_deg'])
    _, metric = district_latlon_geometry(frame,shape)
    # lf20's analytic base loses 0.0015 m per row and per column. Solve in the native km basis.
    g = np.stack([metric[k][:,0] for k in ('gyy','gxy','gyx','gxx')],axis=-1).reshape(-1,2,2)
    gradient = np.linalg.solve(g,np.full((509,2,1),-.0015)).squeeze(-1)
    fall = np.linalg.norm(gradient,axis=1)

    candidate = evidence/'rl17/candidate_r1/out'
    state = read(candidate/'REPORT.json')
    witness = read(evidence/'rl17/verify_r1/out/VERIFY.json')
    blob = read(candidate/'journal/commit-000001.json')['blob']
    path = candidate/'journal'/blob['path']
    assert sha(path) == blob['sha256'] == witness['candidate_blob_sha256']
    assert sha(candidate/'REPORT.json') == witness['candidate_report_sha256']
    request = read(root/state['profile']['authority']['request']['path'])
    with np.load(path,allow_pickle=False) as f:
        z, base = f['height_m'], f['baseline_m']
        fixed = f['authored_fixed'] | f['context_fixed']
        ports = f['outlets']
        with np.load(root/request['controls']['path'],allow_pickle=False) as controls:
            assert all(np.array_equal(f[k],controls[k]) for k in ('authored_fixed','context_fixed','outlets'))
        with np.load(root/request['support']['path'],allow_pickle=False) as support:
            assert np.array_equal(base,support['baseline_m'])
        assert np.all(np.isfinite(z)) and np.array_equal(z[fixed],base[fixed])
        assert np.all(z >= f['lower_m']) and np.all(z <= f['upper_m'])
        # Finite strict descent must terminate. Test every nonport against all eight neighbors.
        h,w = z.shape
        reachable = ports.copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dx or dy:
                    y0,y1 = max(0,-dy),min(h,h-dy)
                    x0,x1 = max(0,-dx),min(w,w-dx)
                    reachable[y0:y1,x0:x1] |= z[y0:y1,x0:x1] > z[y0+dy:y1+dy,x0+dx:x1+dx]
        assert reachable.all()
        terrain = dict(shape=z.shape, cells=z.size, changed_from_coarse=int(np.count_nonzero(z != base)),
                       fixed=int(fixed.sum()), ports=int(ports.sum()), unserved=int((~reachable).sum()),
                       fields=len(f.files), blob_bytes=path.stat().st_size, outside=failures(witness['referee'],witness['ranges']))
    support = read(evidence/'sm17/probe_r2/out/REPORT.json')['sources']
    hypsometry = read(evidence/'hy17/verify_r1/out/VERIFY.json')['datasets']
    return dict(rounds=rows, inventories=manifests, previous_audit_owner=extra,
                registry_delta=registry_delta, lf20_metadata=overhead, lf20_inventory_payload=payload,
                baseline=baseline, gates=gates, witness=terrain, nominal_plane_gradient_m_per_km=[fall.min(),fall.max()],
                floor_counts={k:v['support']['complete_floor_cells'] for k,v in support.items()},
                complete_1km={k:v['1000_0']['complete_windows'] for k,v in hypsometry.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for key in ('root','out','work'):
        parser.add_argument('--'+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir()
    args.work.mkdir()
    try:
        observations = repeat(args.root)
        (args.out/'OBSERVATIONS.json').write_text(json.dumps(observations,indent=2)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
