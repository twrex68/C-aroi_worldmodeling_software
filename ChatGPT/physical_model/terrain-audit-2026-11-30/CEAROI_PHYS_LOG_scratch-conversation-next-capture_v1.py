"""Capture exact frozen161 source bodies and complete literal transitions, never run them."""
import csv
import difflib
import hashlib
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

SCOPE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/cscratchscope_r1/out/CEAROI_PHYS_LOG_scratch-conversation-next-scope_v1.json')
PROJECT = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(SCOPE.read_bytes()) == 'aec093e449243a72d3863990f9f6c1124fcf4d68a3a12caf2a85bea6366ad07d'
    scope = json.loads(SCOPE.read_text(encoding='utf-8'))
    assert scope['exact_count'] == 161 and scope['source_bytes'] == 827867
    audit = Path(__file__).parent
    states = set(json.loads((audit / 'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))['full_body_aliases'])
    shared_path = audit / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared_path.open(encoding='utf-8-sig', newline='') as stream:
        shared_rows = list(csv.DictReader(stream))
    selected_hashes = {row['sha256'] for row in scope['records']}
    overlaps = [row for row in shared_rows if row['sha256'] in selected_hashes and row['semantic_review'] in states]
    if overlaps:
        (a.out / 'CEAROI_PHYS_LOG_scratch-conversation-next-overlap_v1.json').write_text(json.dumps(overlaps, indent=2), encoding='utf-8')
        raise ValueError('New complete shared identity overlaps frozen scope; membership preserved for coordination')
    families = {h: f['family'] for f in scope['families'] for h in f['hashes']}
    groups, errors = {}, []
    for source in scope['records']:
        row, attempts = dict(source), []
        digest = row['sha256']
        aliases = sorted(row['aliases'], key=lambda p: (not p.startswith('PROJECT:.claude/worktrees/obligations-registry/'), len(p), p))
        for alias in aliases:
            if not alias.startswith('PROJECT:'):
                continue
            path = PROJECT / alias[8:].replace('\\', '/')
            try:
                raw = path.read_bytes()
            except OSError as error:
                attempts.append(dict(path=str(path), error=str(error)))
                continue
            if len(raw) != row['bytes'] or sha(raw) != digest:
                attempts.append(dict(path=str(path), error='HASH_OR_LENGTH_MISMATCH', bytes=len(raw), sha256=sha(raw)))
                continue
            break
        else:
            errors.append(dict(sha256=digest, attempts=attempts))
            continue
        retained = a.out / ('CEAROI_PHYS_LOG_scratch-conversation-next-source-' + digest + '_v1.txt')
        retained.write_bytes(raw)
        try:
            text = raw.decode('utf-8-sig')
            encoding = 'utf-8-sig'
        except UnicodeDecodeError:
            text = raw.decode('cp1252')
            encoding = 'cp1252'
        normalized = text.replace('\r\r\n', '\n').replace('\r\n', '\n')
        row.update(path=str(path), source_capture_path=str(retained), encoding=encoding,
                   normalized_utf8_sha256=sha(normalized.encode('utf-8')),
                   capture_attempts=attempts, family=families[digest])
        groups.setdefault(row['family'], []).append((row, normalized))
    assert not errors, errors
    sections, identities = [], []
    for family, members in sorted(groups.items()):
        prior = None
        for row, text in sorted(members, key=lambda member: (len(member[1]), member[0]['sha256'])):
            mode, body, baseline = 'FULL_BASELINE', text, None
            if prior:
                old, oldtext = prior
                left, right = oldtext.splitlines(True), text.splitlines(True)
                matcher = difflib.SequenceMatcher(None, left, right)
                reconstructed = []
                for tag, i0, i1, j0, j1 in matcher.get_opcodes():
                    if tag == 'equal':
                        reconstructed.extend(left[i0:i1])
                    elif tag in ('replace', 'insert'):
                        reconstructed.extend(right[j0:j1])
                assert ''.join(reconstructed) == text
                delta = ''.join(difflib.unified_diff(left, right, fromfile=old['sha256'], tofile=row['sha256'], n=5))
                if len(delta) < len(text):
                    mode, body, baseline = 'ALL_LITERAL_SOURCE_DELTAS', delta, old['sha256']
            section = '\nFAMILY ' + family + '\nSOURCE ' + row['sha256'] + ' ' + row['path'] + '\nMODE ' + mode + ' ORDER_SIZE_SHA_NOT_AUTHORITY\n' + body
            sections.append((row['sha256'], section))
            identities.append(dict(row, mode=mode, baseline_sha256=baseline, semantic_review='CAPTURED_NOT_YET_READ'))
            prior = (row, text)
    chunks, sources, chunk, seen = [], [], '', set()
    for digest, section in sections:
        for line in section.splitlines(True):
            if chunk and len(chunk) + len(line) > 15000:
                chunks.append(chunk)
                sources.append(sorted(seen))
                chunk, seen = '', set()
            chunk += line
            seen.add(digest)
    if chunk:
        chunks.append(chunk)
        sources.append(sorted(seen))
    packets = []
    for number, text in enumerate(chunks):
        path = a.out / f'CEAROI_PHYS_LOG_scratch-conversation-next-reading-{number:03d}_v1.txt'
        path.write_text(text, encoding='utf-8')
        packets.append(dict(number=number, path=str(path), bytes=path.stat().st_size,
                            sha256=sha(path.read_bytes()), characters=len(text), sources=sources[number]))
    result = dict(scope=scope['scope'], source_scope=str(SCOPE), source_scope_sha256=sha(SCOPE.read_bytes()),
                  identity_count=161, source_bytes=827867, families=len(groups), identities=identities,
                  fresh_shared_rows=len(shared_rows), fresh_shared_sha256=sha(shared_path.read_bytes()),
                  fresh_complete_shared_overlap=overlaps,
                  packets=packets, characters=sum(map(len, chunks)), errors=errors,
                  normalized_delta_reconstruction_checked=True,
                  raw_exact_source_bytes_retained_separately=True,
                  semantic_state='CAPTURED_NOT_YET_READ', target_imports=0, target_executions=0, world_cells_read=0)
    out = a.out / 'CEAROI_PHYS_LOG_scratch-conversation-next-source-reading-index_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(identities=161, source_bytes=827867, families=len(groups), packets=len(packets),
                          characters=result['characters'], errors=errors, index_sha256=sha(out.read_bytes()))), flush=True)


if __name__ == '__main__':
    dispatch(main)
