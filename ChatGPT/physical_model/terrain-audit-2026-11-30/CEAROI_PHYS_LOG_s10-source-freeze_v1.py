"""Documentation-only all-alias cohort freeze and lossless source capture."""
import csv
import hashlib
import json
import re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

ROOT = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
WW = ROOT / '.claude/worktrees/obligations-registry'
A = WW / 'ChatGPT/physical_model/terrain-audit-2026-11-30'
FE = Path('F:/LP-terrain/ChatGPT/world_model/evidence')
CAT = FE / 'au120/combined_r1/out/CEAROI_PHYS_LOG_source-groups_v1.csv'
SHARED = A / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
S12 = FE / 'au120/patcherext_r1/out/CEAROI_PHYS_LOG_s12-patcher-extension-scope_v1.json'
DIRECT = FE / 'au120/directsource_r1/out/CEAROI_PHYS_LOG_direct-v3-source-scope_v1.json'
FULL = {'COMPLETE_BASELINE_AND_ALL_LINE_DIFF_READ', 'COMPLETE_EXECUTABLE_BODY_READ',
        'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ', 'COMPLETE_LITERAL_BODY_READ',
        'COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ', 'COMPLETE_SOURCE_BODY_READ',
        'DIRECT_BODY_REVIEW', 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ',
        'FULL_LITERAL_BASELINE_AND_ALL_DELTAS_READ', 'FULL_LITERAL_SOURCE_BODY_READ',
        'OPERATION_BASELINE_AND_TRANSITIONS_READ', 'OPERATIVE_BASELINE_AND_REPLACEMENTS_READ'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def alias_relative(alias):
    value = alias.replace('\\', '/').casefold()
    if not value.startswith('project:'):
        return None
    value = value[len('project:'):]
    return re.sub(r'^\.claude/worktrees/[^/]+/', '', value)


def real_path(alias):
    assert alias.startswith('PROJECT:'), alias
    return ROOT / alias[len('PROJECT:'):].replace('\\', '/')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    csv.field_size_limit(16 * 1024 * 1024)
    with SHARED.open(encoding='utf-8-sig', newline='') as f:
        shared = list(csv.DictReader(f))
    full = {r['sha256'] for r in shared if r['semantic_review'] in FULL}
    assigned_s12 = json.loads(S12.read_text(encoding='utf-8-sig'))['pending']
    assigned_direct = json.loads(DIRECT.read_text(encoding='utf-8-sig'))['pending']
    s12 = {r['sha256'] for r in assigned_s12}
    direct = {r['sha256'] for r in assigned_direct}
    assert len(s12) == 417 and len(direct) == 212
    assert s12 <= full, 'The completed three S12 maps have not all reached the shared exact union'
    selected = []
    with CAT.open(encoding='utf-8-sig', newline='') as f:
        for group in csv.DictReader(f):
            aliases = json.loads(group['all_locations'])
            matching = [s for s in aliases if (alias_relative(s) or '').startswith('v3_new_world/modeling/scripts/_s10_patchers/')]
            if matching:
                selected.append(dict(sha256=group['sha256'], aliases=aliases,
                                     matching_s10_aliases=matching,
                                     normalized_matching_aliases=sorted({alias_relative(s) for s in matching})))
    known = []
    assigned = []
    pending = []
    for record in selected:
        digest = record['sha256']
        if digest in full:
            known.append(record)
        elif digest in s12 or digest in direct:
            assigned.append(record)
        else:
            pending.append(record)
    packet_texts = []
    packet_sources = []
    current = ''
    current_sources = []
    for record in sorted(pending, key=lambda r: (r['normalized_matching_aliases'][0], r['sha256'])):
        aliases = sorted(record['aliases'], key=lambda s: (not s.startswith('PROJECT:.claude/worktrees/obligations-registry/'),
                                                           not s.startswith('PROJECT:v3_new_world/'), len(s), s))
        failures = []
        for alias in aliases:
            if not alias.startswith('PROJECT:'):
                continue
            path = real_path(alias)
            try:
                raw = path.read_bytes()
            except OSError as exc:
                failures.append(dict(path=str(path), error=str(exc)))
                continue
            if sha(raw) != record['sha256']:
                failures.append(dict(path=str(path), error='EXACT_HASH_MISMATCH', actual_sha256=sha(raw)))
                continue
            break
        else:
            record.update(state='SOURCE_UNAVAILABLE', capture_errors=failures)
            continue
        encoding = 'utf-8-sig'
        try:
            text = raw.decode(encoding)
        except UnicodeDecodeError:
            encoding = 'cp1252'
            text = raw.decode(encoding)
        record.update(path=str(path), bytes=len(raw), encoding=encoding,
                      source_capture_path=str(a.out / f'CEAROI_PHYS_LOG_s10-source-{record["sha256"]}_v1.txt'),
                      semantic_review='CAPTURED_PENDING_BODY_REVIEW', capture_errors=failures,
                      family=re.sub(r'_v\d+(?=\.[^.]+$)', '_vN', Path(record['normalized_matching_aliases'][0]).name))
        Path(record['source_capture_path']).write_bytes(raw)
        block = ('\nSOURCE ' + record['sha256'] + ' ' + str(path) + '\nMODE FULL_SOURCE_BODY\n' + text + '\n')
        while block:
            available = 15000 - len(current)
            take = min(len(block), available)
            current += block[:take]
            block = block[take:]
            current_sources.append(record['sha256'])
            if len(current) == 15000:
                packet_texts.append(current)
                packet_sources.append(sorted(set(current_sources)))
                current = ''
                current_sources = []
    if current:
        packet_texts.append(current)
        packet_sources.append(sorted(set(current_sources)))
    packets = []
    for i, text in enumerate(packet_texts):
        path = a.out / f'CEAROI_PHYS_LOG_s10-reading-{i:03d}_v1.txt'
        path.write_text(text, encoding='utf-8', newline='\n')
        packets.append(dict(index=i, path=str(path), sha256=sha(path.read_bytes()),
                            characters=len(text), source_hashes=packet_sources[i]))
    result = dict(schema='cearoi-frozen-source-reading-cohort-v1', scope='Every normalized PROJECT alias under v3_new_world/modeling/scripts/_s10_patchers, all subdirectories',
                  normalization='Slash and case normalized; one leading .claude/worktrees/<name>/ removed. Embedded source_snapshot paths are not root aliases.',
                  shared_cutoff_sha256=sha(SHARED.read_bytes()),
                  source_groups_sha256=sha(CAT.read_bytes()),
                  exclusion_policy=dict(full_states=sorted(FULL), all_assigned_s12=417, all_assigned_direct=212),
                  counts=dict(all_alias_selected=len(selected), prior_full=len(known), excluded_assigned=len(assigned),
                              pending=len(pending), captured=sum('path' in r for r in pending),
                              bytes=sum(r.get('bytes', 0) for r in pending),
                              reading_packets=len(packets), reading_characters=sum(len(t) for t in packet_texts),
                              completed_assigned_s12_exact_union=len(s12 & full)),
                  all_selected=selected, prior_full=known, excluded_assigned=assigned, pending=pending, packets=packets,
                  source_only=True, targets_imported=0, targets_executed=0, world_cells_read=0,
                  semantic_promotions=0)
    dest = a.out / 'CEAROI_PHYS_LOG_s10-source-scope_v1.json'
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(scope_path=str(dest), scope_sha256=sha(dest.read_bytes()), counts=result['counts'],
                          source_only=True, semantic_promotions=0)))


if __name__ == '__main__':
    dispatch(main)
