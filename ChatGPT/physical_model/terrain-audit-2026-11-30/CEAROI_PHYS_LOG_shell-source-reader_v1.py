"""Capture complete shell sources and compact complete literal transitions for reading."""
import difflib
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122')
MAIN = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    scope_path = BASE / 'shellscope_r1/out/CEAROI_PHYS_LOG_shell-source-scope_v1.json'
    scope = json.loads(scope_path.read_text(encoding='utf-8'))
    assert scope['identities'] == 401
    bodies = {}
    records = []
    errors = []
    sections = []
    for row in sorted(scope['selected'], key=lambda r: (r['bytes'] or 0, r['sha256'])):
        paths = [Path(row['path'])] if row['path'] else []
        for alias in row['aliases']:
            root, rel = alias.split(':', 1)
            paths.append((MAIN if root == 'PROJECT' else Path('F:/LP-terrain')) / rel)
        for path in dict.fromkeys(paths):
            try:
                raw = path.read_bytes()
            except OSError:
                continue
            if len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']:
                break
        else:
            errors.append(dict(sha256=row['sha256'], state='FROZEN_SOURCE_NOT_RECOVERED'))
            continue
        custody = a.out / ('CEAROI_PHYS_LOG_shell-original-' + row['sha256'] + '_v1.txt')
        custody.write_bytes(raw)
        body = raw.decode('utf-8-sig').replace('\r\r\n', '\n').replace('\r\n', '\n')
        lines = body.splitlines(True)
        candidates = sorted(bodies, key=lambda h: (-difflib.SequenceMatcher(None, bodies[h], lines).quick_ratio(), h))[:6]
        best = (len(body), None, body)
        for baseline in candidates:
            previous = bodies[baseline]
            delta = ''.join(difflib.unified_diff(previous, lines, fromfile=baseline, tofile=row['sha256'], n=4))
            if len(delta) < best[0]:
                best = (len(delta), baseline, delta)
        _, baseline, reading = best
        if baseline is not None:
            # Independently check complete literal reconstruction, never just an AST or template match.
            proof = list(difflib.ndiff(bodies[baseline], lines))
            assert list(difflib.restore(proof, 1)) == bodies[baseline]
            assert list(difflib.restore(proof, 2)) == lines
        bodies[row['sha256']] = lines
        mode = 'FULL_BASELINE' if baseline is None else 'ALL_LITERAL_SOURCE_DELTAS'
        sections.append((row['sha256'], '\nSOURCE ' + row['sha256'] + ' ' + str(path) +
                         '\nMODE ' + mode + ' READING_ORDER_NOT_CHRONOLOGY_OR_AUTHORITY\n' + reading))
        records.append(dict(row, captured_from=str(path), retained_original=str(custody),
                            mode=mode, baseline_sha256=baseline, reading_state='CAPTURED_NOT_YET_READ'))
    chunks = []
    chunk_ids = []
    text = ''
    ids = set()
    for sha, section in sections:
        for line in section.splitlines(True):
            if text and len(text) + len(line) > 14000:
                chunks.append(text)
                chunk_ids.append(sorted(ids))
                text = ''
                ids = set()
            text += line
            ids.add(sha)
    if text:
        chunks.append(text)
        chunk_ids.append(sorted(ids))
    packets = []
    for n, text in enumerate(chunks):
        path = a.out / ('CEAROI_PHYS_LOG_shell-source-reading-%03d_v1.txt' % n)
        path.write_text(text, encoding='utf-8')
        packets.append(dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), sources=chunk_ids[n]))
    result = dict(scope_path=str(scope_path), scope_sha256=hashlib.sha256(scope_path.read_bytes()).hexdigest(),
                  identities=len(records), records=records, errors=errors, packets=packets,
                  reading_characters=sum(map(len, chunks)), semantic_promotions=0,
                  target_imports=0, target_executions=0, world_cells_read=0,
                  selection='Shortest full body or complete literal delta against one earlier captured exact body, not semantic equivalence.')
    (a.out / 'CEAROI_PHYS_LOG_shell-source-reading-index_v1.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    assert len(records) == 401 and not errors
    print(json.dumps(dict(identities=len(records), packets=len(packets), reading_characters=result['reading_characters'])))


if __name__ == '__main__':
    dispatch(main)
