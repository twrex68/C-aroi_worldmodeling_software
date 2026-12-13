"""Source-only all-alias scratch scope freeze; capture one bounded family batch."""
import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

ROOT = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
WW = ROOT / '.claude/worktrees/obligations-registry'
A = WW / 'ChatGPT/physical_model/terrain-audit-2026-11-30'
FE = Path('F:/LP-terrain/ChatGPT/world_model/evidence')
CAT = FE / 'au120/combined_r1/out/CEAROI_PHYS_LOG_source-groups_v1.csv'
FILES = CAT.with_name('CEAROI_PHYS_LOG_file-inventory_v1.csv')
SHARED = A / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
LEGACY = FE / 'au120/legacysource_r1/out/CEAROI_PHYS_LOG_legacy-model-source-scope_v1.json'
LINKED = A / 'CEAROI_PHYS_LOG_linked-payload-source-coverage_v1.json'
FULL = {'COMPLETE_BASELINE_AND_ALL_LINE_DIFF_READ', 'COMPLETE_EXECUTABLE_BODY_READ',
        'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ', 'COMPLETE_LITERAL_BODY_READ',
        'COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ', 'COMPLETE_SOURCE_BODY_READ',
        'DIRECT_BODY_REVIEW', 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ',
        'FULL_LITERAL_BASELINE_AND_ALL_DELTAS_READ', 'FULL_LITERAL_SOURCE_BODY_READ',
        'OPERATION_BASELINE_AND_TRANSITIONS_READ', 'OPERATIVE_BASELINE_AND_REPLACEMENTS_READ'}
LIMITED = {'EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW', 'THIN_DISPATCH_BODY_REVIEW', 'EXACT_THIN_DISPATCH_BODY_REVIEW'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def normalized(alias):
    s = alias.replace('\\', '/').casefold()
    if not s.startswith('project:'):
        return ''
    return re.sub(r'^\.claude/worktrees/[^/]+/', '', s[len('project:'):])


def family(name):
    # Retain dates and semantic suffixes; only explicit numbered version/revision tokens vary.
    return re.sub(r'([_-])[vr]\d+(?=[_.-]|$)', r'\1VN', name)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    csv.field_size_limit(16 * 1024 * 1024)
    with SHARED.open(encoding='utf-8-sig', newline='') as f:
        shared = list(csv.DictReader(f))
    assert len(shared) == 4321
    reviewed = {r['sha256'] for r in shared if r['semantic_review'] in FULL | LIMITED}
    legacy_doc = json.loads(LEGACY.read_text(encoding='utf-8-sig'))
    legacy = {r['sha256'] for r in legacy_doc['pending']}
    assert len(legacy) == 82
    linked_doc = json.loads(LINKED.read_text(encoding='utf-8-sig'))
    linked_records = linked_doc if isinstance(linked_doc, list) else linked_doc.get('records', linked_doc.get('identities'))
    linked = {r['sha256'] for r in linked_records}
    assert len(linked) == 3
    sizes = defaultdict(set)
    with FILES.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            if r['sha256']:
                sizes[r['sha256']].add(int(r['bytes']))
    selected = []
    with CAT.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            aliases = json.loads(r['all_locations'])
            matching = [s for s in aliases if normalized(s).startswith('v3_new_world/modeling/scripts/_scratch/')]
            if not matching:
                continue
            normalized_aliases = sorted({normalized(s) for s in matching})
            assert len(sizes[r['sha256']]) == 1, r['sha256']
            selected.append(dict(sha256=r['sha256'], bytes=next(iter(sizes[r['sha256']])),
                                 aliases=aliases, matching_scratch_aliases=matching,
                                 normalized_matching_aliases=normalized_aliases,
                                 family=family(normalized_aliases[0].split('/_scratch/', 1)[1])))
    prior = [r for r in selected if r['sha256'] in reviewed]
    assigned = [r for r in selected if r['sha256'] not in reviewed and r['sha256'] in legacy | linked]
    pending = [r for r in selected if r['sha256'] not in reviewed | legacy | linked]
    groups = defaultdict(list)
    for r in pending:
        groups[r['family']].append(r)
    batches = []
    current = []
    current_bytes = 0
    for key in sorted(groups):
        members = sorted(groups[key], key=lambda r: (r['normalized_matching_aliases'][0], r['sha256']))
        nbytes = sum(r['bytes'] for r in members)
        if current and (len(current) + len(members) > 150 or current_bytes + nbytes > 950000):
            batches.append(current)
            current = []
            current_bytes = 0
        current.extend(members)
        current_bytes += nbytes
    if current:
        batches.append(current)
    batch_summaries = []
    for i, batch in enumerate(batches):
        byte_count = sum(r['bytes'] for r in batch)
        batch_summaries.append(dict(index=i, identities=len(batch), families=len({r['family'] for r in batch}),
                                    first_family=batch[0]['family'], last_family=batch[-1]['family'],
                                    source_bytes=byte_count, hashes=[r['sha256'] for r in batch],
                                    oversized_atomic_family=(len(batch) > 150 or byte_count > 950000)))
        for r in batch:
            r['frozen_batch'] = i
    assert batches and not batch_summaries[0]['oversized_atomic_family'], batch_summaries[:1]
    chunks = []
    chunk_hashes = []
    part = ''
    hashes = []
    for r in batches[0]:
        attempts = []
        aliases = sorted(r['aliases'], key=lambda s: (not s.startswith('PROJECT:.claude/worktrees/obligations-registry/'),
                                                       not s.startswith('PROJECT:v3_new_world/'), len(s), s))
        for alias in aliases:
            if not alias.startswith('PROJECT:'):
                continue
            path = ROOT / alias[len('PROJECT:'):].replace('\\', '/')
            try:
                raw = path.read_bytes()
            except OSError as exc:
                attempts.append(dict(path=str(path), error=str(exc)))
                continue
            if sha(raw) == r['sha256']:
                break
            attempts.append(dict(path=str(path), error='EXACT_HASH_MISMATCH', actual_sha256=sha(raw)))
        else:
            raise ValueError('Frozen first-batch source unavailable: ' + r['sha256'])
        assert len(raw) == r['bytes']
        try:
            text = raw.decode('utf-8-sig')
            encoding = 'utf-8-sig'
        except UnicodeDecodeError:
            text = raw.decode('cp1252')
            encoding = 'cp1252'
        custody = a.out / ('CEAROI_PHYS_LOG_scratch-source-' + r['sha256'] + '_v1.txt')
        custody.write_bytes(raw)
        r.update(path=str(path), source_capture_path=str(custody), encoding=encoding,
                 capture_attempts=attempts, semantic_review='CAPTURED_PENDING_BODY_REVIEW')
        block = '\nSOURCE ' + r['sha256'] + ' ' + str(path) + '\nFAMILY ' + r['family'] + '\nMODE FULL_SOURCE_BODY\n' + text + '\n'
        while block:
            take = min(len(block), 15000 - len(part))
            part += block[:take]
            block = block[take:]
            hashes.append(r['sha256'])
            if len(part) == 15000:
                chunks.append(part)
                chunk_hashes.append(sorted(set(hashes)))
                part = ''
                hashes = []
    if part:
        chunks.append(part)
        chunk_hashes.append(sorted(set(hashes)))
    packets = []
    for i, chunk in enumerate(chunks):
        p = a.out / f'CEAROI_PHYS_LOG_scratch-batch000-reading-{i:03d}_v1.txt'
        p.write_text(chunk, encoding='utf-8', newline='\n')
        packets.append(dict(index=i, path=str(p), sha256=sha(p.read_bytes()),
                            characters=len(chunk), source_hashes=chunk_hashes[i]))
    result = dict(schema='cearoi-all-alias-frozen-source-cohort-v1',
                  scope='All normalized PROJECT aliases under v3_new_world/modeling/scripts/_scratch, every subdirectory',
                  alias_normalization='Slash/case normalized; one leading .claude/worktrees/<name>/ stripped. Embedded snapshot paths are not root aliases.',
                  shared_cutoff=dict(path=str(SHARED), sha256=sha(SHARED.read_bytes()), rows=len(shared)),
                  legacy_exclusion=dict(path=str(LEGACY), sha256=sha(LEGACY.read_bytes()), exact_hashes=82),
                  linked_exclusion=dict(path=str(LINKED), sha256=sha(LINKED.read_bytes()), exact_hashes=3),
                  source_groups_sha256=sha(CAT.read_bytes()), file_inventory_sha256=sha(FILES.read_bytes()),
                  counts=dict(all_selected=len(selected), prior_full_or_limited=len(prior), excluded_assigned=len(assigned),
                              pending=len(pending), pending_bytes=sum(r['bytes'] for r in pending),
                              pending_families=len(groups), batches=len(batches),
                              first_batch_identities=len(batches[0]), first_batch_source_bytes=sum(r['bytes'] for r in batches[0]),
                              first_batch_families=batch_summaries[0]['families'],
                              first_batch_reading_characters=sum(len(c) for c in chunks), first_batch_packets=len(packets)),
                  all_selected=selected, prior_reviewed=prior, excluded_assigned=assigned, pending=pending,
                  batches=batch_summaries, first_batch=batches[0], packets=packets,
                  scientific_role='UNPROVEN_UNTIL_ACTUAL_BODY_READING', semantic_promotions=0,
                  target_imports=0, target_executions=0, world_cells_read=0)
    dest = a.out / 'CEAROI_PHYS_LOG_scratch-source-scope_v1.json'
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(scope_path=str(dest), scope_sha256=sha(dest.read_bytes()), counts=result['counts'],
                          first_batch=batch_summaries[0], semantic_promotions=0)))


if __name__ == '__main__':
    dispatch(main)
