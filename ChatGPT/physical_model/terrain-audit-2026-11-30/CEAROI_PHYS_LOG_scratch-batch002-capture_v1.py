"""Capture only the frozen corrected scratch batch002 source bytes, never execute targets."""
import csv
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

ROOT = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
A = ROOT / '.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30'
SCOPE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json')
FAMILY = A / 'CEAROI_PHYS_LOG_scratch-family-reconciliation_v1.json'
FULL = {'COMPLETE_BASELINE_AND_ALL_LINE_DIFF_READ', 'COMPLETE_EXECUTABLE_BODY_READ',
        'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ', 'COMPLETE_LITERAL_BODY_READ',
        'COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ', 'COMPLETE_SOURCE_BODY_READ',
        'DIRECT_BODY_REVIEW', 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ',
        'FULL_LITERAL_BASELINE_AND_ALL_DELTAS_READ', 'FULL_LITERAL_SOURCE_BODY_READ',
        'OPERATION_BASELINE_AND_TRANSITIONS_READ', 'OPERATIVE_BASELINE_AND_REPLACEMENTS_READ'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(SCOPE.read_bytes()) == 'b76fda84cc42826c1b4bc8dd540b60b2c3b06dce5f97159e47a171bff3cbcb06'
    scope = json.loads(SCOPE.read_text(encoding='utf-8-sig'))
    reconciliation = json.loads(FAMILY.read_text(encoding='utf-8-sig'))
    selected = reconciliation['corrected_batches'][2]
    hashes = selected['hashes']
    assert len(hashes) == len(set(hashes)) == selected['identities'] == 100
    assert selected['source_bytes'] == 528606
    groups = {h: f['family'] for f in reconciliation['corrected_families'] for h in f['hashes']}
    pending = {r['sha256']: r for r in scope['pending']}
    records = [dict(pending[h], family=groups[h]) for h in hashes]
    assert sum(r['bytes'] for r in records) == 528606
    for f in reconciliation['corrected_families']:
        if set(f['hashes']) & set(hashes):
            assert set(f['hashes']) <= set(hashes), f
    shared_path = A / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared_path.open(encoding='utf-8-sig', newline='') as stream:
        shared = list(csv.DictReader(stream))
    overlaps = [dict(source=str(shared_path), sha256=r['sha256'], state=r['semantic_review'])
                for r in shared if r['sha256'] in hashes and r['semantic_review'] in FULL]
    checked = []
    names = ('legacy-conversation', 'legacy-model-lineage', 'world-tests-conversation',
             'world-tests-lineage', 'linked-payload')
    for name in names:
        path = A / f'CEAROI_PHYS_LOG_{name}-source-coverage_v1.json'
        assert path.exists(), path
        doc = json.loads(path.read_text(encoding='utf-8-sig'))
        rows = doc if isinstance(doc, list) else doc.get('records', doc.get('identities', []))
        checked.append(dict(path=str(path), sha256=sha(path.read_bytes()), records=len(rows)))
        overlaps += [dict(source=str(path), sha256=r['sha256'], state=r.get('semantic_review', r.get('source_state')))
                     for r in rows if r.get('sha256') in hashes]
    report = dict(scope_path=str(SCOPE), scope_sha256=sha(SCOPE.read_bytes()),
                  family_map_path=str(FAMILY), family_map_sha256=sha(FAMILY.read_bytes()),
                  index=2, identities=100, source_bytes=528606, families=len({r['family'] for r in records}),
                  shared_snapshot_sha256=sha(shared_path.read_bytes()), shared_rows=len(shared),
                  late_maps_checked=checked, prior_exact_overlap=overlaps,
                  records=records, target_imports=0, target_executions=0, world_cells_read=0,
                  semantic_review='FROZEN_NOT_YET_BODY_READ')
    if overlaps:
        (a.out/'CEAROI_PHYS_LOG_scratch-batch002-overlap_v1.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        raise ValueError('Frozen membership overlaps later reviewed maps; report retained, membership not changed')
    part, touched, packets = '', [], []
    def flush():
        nonlocal part, touched
        path = a.out / f'CEAROI_PHYS_LOG_scratch-batch002-reading-{len(packets):03d}_v1.txt'
        path.write_text(part, encoding='utf-8', newline='\n')
        packets.append(dict(index=len(packets), path=str(path), bytes=path.stat().st_size,
                            characters=len(part), sha256=sha(path.read_bytes()), source_hashes=sorted(set(touched))))
        part, touched = '', []
    for record in records:
        attempts = []
        aliases = sorted(record['aliases'], key=lambda s: (not s.startswith('PROJECT:.claude/worktrees/obligations-registry/'), len(s), s))
        for alias in aliases:
            if not alias.startswith('PROJECT:'):
                continue
            path = ROOT / alias[len('PROJECT:'):].replace('\\', '/')
            try:
                raw = path.read_bytes()
            except OSError as exc:
                attempts.append(dict(path=str(path), error=str(exc)))
                continue
            if sha(raw) == record['sha256']:
                break
            attempts.append(dict(path=str(path), error='EXACT_HASH_MISMATCH', actual_sha256=sha(raw)))
        else:
            raise ValueError('Exact frozen source unavailable: ' + record['sha256'])
        assert len(raw) == record['bytes']
        try:
            text = raw.decode('utf-8-sig'); encoding = 'utf-8-sig'
        except UnicodeDecodeError:
            text = raw.decode('cp1252'); encoding = 'cp1252'
        custody = a.out / f"CEAROI_PHYS_LOG_scratch-batch002-source-{record['sha256']}_v1.txt"
        custody.write_bytes(raw)
        record.update(path=str(path), source_capture_path=str(custody), encoding=encoding,
                      capture_attempts=attempts, semantic_review='CAPTURED_PENDING_BODY_REVIEW')
        block = '\nSOURCE ' + record['sha256'] + ' ' + str(path) + '\nFAMILY ' + record['family'] + '\nMODE FULL_SOURCE_BODY\n' + text + '\n'
        while block:
            take = min(len(block), 15000-len(part))
            part += block[:take]; block = block[take:]; touched.append(record['sha256'])
            if len(part) == 15000:
                flush()
    if part:
        flush()
    report.update(packets=packets, reading_characters=sum(p['characters'] for p in packets),
                  packet_count=len(packets), all_source_bytes_preserved=True)
    out = a.out/'CEAROI_PHYS_LOG_scratch-batch002-roster_v1.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(roster=str(out), roster_sha256=sha(out.read_bytes()), identities=100,
                          source_bytes=528606, families=report['families'], packets=len(packets),
                          reading_characters=report['reading_characters'], prior_exact_overlap=0,
                          target_imports=0, target_executions=0, world_cells_read=0)))


if __name__ == '__main__':
    dispatch(main)
