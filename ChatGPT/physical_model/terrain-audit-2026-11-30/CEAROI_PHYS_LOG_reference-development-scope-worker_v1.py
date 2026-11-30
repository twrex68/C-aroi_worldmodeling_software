"""Freeze parent-authorized reference-development evidence contexts; source metadata only."""
import collections
import csv
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path(__file__).resolve().parent
BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence')
SOURCE = BASE/'au120/combined_r1/out/CEAROI_PHYS_LOG_source-groups_v1.csv'
FILES = BASE/'au120/combined_r1/out/CEAROI_PHYS_LOG_file-inventory_v1.csv'
CONTEXTS = {'ChatGPT/world_model/evidence/'+x for x in
            ('rb55', 'tw56', 'tw56g', 'he56', 'fo59')}
VENDOR_PARTS = {'.venv', 'venv', 'env', '.env', 'site-packages', 'dist-packages',
                'node_modules', 'vendor', 'vendors', 'third_party', 'third-party',
                '__pypackages__', 'pythonlibs', '__pycache__', '.numba_cache', 'numba_cache'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def match(alias):
    root, rel = alias.split(':', 1)
    rel = re.sub(r'^\.claude/worktrees/[^/]+/', '', rel.replace('\\', '/'))
    parts = rel.split('/')
    if 'evidence' not in parts:
        return None
    n = parts.index('evidence')
    context = '/'.join(parts[:n+2])
    if context not in CONTEXTS:
        return None
    p = PurePosixPath(rel)
    vendor = sorted(set(x.casefold() for x in parts[n+2:-1]) & VENDOR_PARTS)
    if p.suffix.casefold() in ('.nbi', '.nbc'):
        vendor.append('NUMBA_CACHE_FILE_SUFFIX')
    meaningful = not ('/code_store/' in '/'+rel or
                      re.fullmatch('[a-fA-F0-9]{32,128}', p.stem) or
                      not re.search('[A-Za-z]', p.stem))
    return dict(alias=alias, normalized_alias=root+':'+rel, context=context,
                basename=p.name, family=re.sub(r'[_-][vr]\d+(?=[_.-]|$)', '', p.name, flags=re.I),
                vendor_directory_tokens=vendor, meaningful_filename=meaningful)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    csv.field_size_limit(33554432)
    shared = A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    before = sha(shared)
    with shared.open(encoding='utf-8-sig', newline='') as f:
        team = list(csv.DictReader(f))
    assert len(team) >= 6221
    excludes = collections.defaultdict(list)
    for r in team:
        excludes[r['sha256']].append('SHARED:'+r['semantic_review'])
    scratch = BASE/'au121/code_r33/out/CEAROI_PHYS_LOG_scratch-source-scope_v1.json'
    s = json.loads(scratch.read_text(encoding='utf-8-sig'))
    assert len(s['pending']) == 1094
    for r in s['pending']:
        excludes[r['sha256']].append('FROZEN1094_SCRATCH')
    shell = BASE/'au122/shellcapture_r1/out/CEAROI_PHYS_LOG_shell-source-reading-index_v1.json'
    s = json.loads(shell.read_text(encoding='utf-8-sig'))
    assert s['identities'] == 401
    for r in s['records']:
        excludes[r['sha256']].append('ASSIGNED401_SHELL')
    five = BASE/'au120/fivecontextscope_r1/out/CEAROI_PHYS_LOG_five-context-source-scope_v1.json'
    assert sha(five) == '48626b49da4fcd3220a2f843a0e04c2ba207198dedc06f6615fbcfaafec890e0'
    s = json.loads(five.read_text(encoding='utf-8-sig'))
    assert len(s['chunks'][0]['records']) == 153
    for r in s['chunks'][0]['records']:
        excludes[r['sha256']].append('RESERVED_FIVE_CONTEXT153')
    s11 = A/'CEAROI_PHYS_LOG_s11-source-coverage_v1.json'
    s = json.loads(s11.read_text(encoding='utf-8-sig'))
    assert len(s['records']) == 19
    for r in s['records']:
        excludes[r['sha256']].append('ROOT_COMPLETE_S11_19')
    extra_inputs = [A/'CEAROI_PHYS_LOG_recent-round-source-coverage_v1.json',
                    A/'CEAROI_PHYS_LOG_opaque-small-source-coverage_v1.json']
    for p in extra_inputs:
        rows = json.loads(p.read_text(encoding='utf-8-sig'))['records']
        for r in rows:
            excludes[r['sha256']].append('EXACT_APPROVED_COHORT:'+p.name)
    selected, excluded_aliases = [], []
    with SOURCE.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            aliases = json.loads(r['all_locations'])
            matches = [v for alias in aliases if (v := match(alias))]
            if not matches:
                continue
            allowed = []
            for m in matches:
                reasons = []
                if m['vendor_directory_tokens']:
                    reasons.append('DEPENDENCY_ENVIRONMENT_OR_VENDOR_DIRECTORY_PATH_SCOPE_EXCLUSION')
                if not m['meaningful_filename']:
                    reasons.append('HASH_ONLY_OR_NONMEANINGFUL_FILENAME_DOES_NOT_SELECT_COHORT')
                if reasons:
                    excluded_aliases.append(dict(sha256=r['sha256'], **m, reasons=reasons,
                                                 semantic_role_inferred=False))
                else:
                    allowed.append(m)
            if allowed:
                selected.append(dict(sha256=r['sha256'], aliases=aliases,
                                     matching_meaningful_aliases=allowed,
                                     exclusion_reasons=excludes.get(r['sha256'], [])))
    hashes = {r['sha256'] for r in selected}
    sizes = collections.defaultdict(set)
    with FILES.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            if r['sha256'] in hashes:
                sizes[r['sha256']].add(int(r['bytes']))
    assert all(len(sizes[h]) == 1 for h in hashes)
    parent = {}
    def find(k):
        parent.setdefault(k, k)
        if parent[k] != k:
            parent[k] = find(parent[k])
        return parent[k]
    for r in selected:
        keys = sorted({v['context']+'/'+v['family'] for v in r['matching_meaningful_aliases']})
        for k in keys:
            parent[find(k)] = find(keys[0])
        r['all_family_candidates'] = keys
        r['bytes'] = next(iter(sizes[r['sha256']]))
    families = collections.defaultdict(list)
    for r in selected:
        r['assignment_family'] = find(r['all_family_candidates'][0])
        families[r['assignment_family']].append(r)
    pending = [r for r in selected if not r['exclusion_reasons']]
    chunks, current, total = [], [], 0
    for family, rs in sorted(families.items()):
        todo = sorted((r for r in rs if not r['exclusion_reasons']), key=lambda r:(r['bytes'], r['sha256']))
        if not todo:
            continue
        count_bytes = sum(r['bytes'] for r in todo)
        assert len(todo) <= 250 and count_bytes <= 4000000, ('SINGLE_FAMILY_EXCEEDS_CAP', family)
        if current and (len(current)+len(todo) > 250 or total+count_bytes > 4000000):
            chunks.append(current)
            current, total = [], 0
        current.extend(todo)
        total += count_bytes
    if current:
        chunks.append(current)
    chunk_rows = []
    for n, rs in enumerate(chunks):
        keys = sorted({r['assignment_family'] for r in rs})
        chunk_rows.append(dict(number=n, identities=len(rs), source_bytes=sum(r['bytes'] for r in rs),
                               families=keys, records=rs,
                               complete_predecessor_family_context=[dict(family=k, members=families[k]) for k in keys]))
    result = dict(scope='PARENT_EXACT_FIVE_REFERENCE_DEVELOPMENT_CONTEXTS_NO_TRANSITIVE_EXPANSION',
                  contexts=sorted(CONTEXTS), all_selected=selected,
                  original_selected_identities=len(selected), original_selected_bytes=sum(r['bytes'] for r in selected),
                  pending_identities=len(pending), pending_bytes=sum(r['bytes'] for r in pending),
                  excluded_predecessors=len(selected)-len(pending),
                  excluded_alias_roster=excluded_aliases, vendor_path_tokens=sorted(VENDOR_PARTS),
                  exclusion_policy='Path-scope dependency/environment/vendor exclusions only, not semantic harmlessness. Hash-only names do not select cohort; exact aliases retained.',
                  chunk_cap=dict(identities=250, bytes=4000000, whole_family_preserving=True),
                  chunks=chunk_rows, first_chunk_only_authorized=True,
                  shared_rows=len(team), shared_sha256=before,
                  inputs=[dict(path=str(p), sha256=sha(p)) for p in (SOURCE, FILES, shared, scratch, shell, five, s11, *extra_inputs)],
                  source_body_reads=0, target_imports=0, target_executions=0,
                  world_cells_read=0, semantic_promotions=0)
    assert sha(shared) == before
    dest = a.out/'CEAROI_PHYS_LOG_reference-development-source-scope_v1.json'
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(scope_sha256=sha(dest), selected=len(selected), pending=len(pending),
                          pending_bytes=result['pending_bytes'], excluded_aliases=len(excluded_aliases),
                          chunks=[dict(number=c['number'], identities=c['identities'], source_bytes=c['source_bytes'], families=len(c['families'])) for c in chunk_rows],
                          shared_rows=len(team), shared_sha256=before)), flush=True)


if __name__ == '__main__':
    dispatch(main)

