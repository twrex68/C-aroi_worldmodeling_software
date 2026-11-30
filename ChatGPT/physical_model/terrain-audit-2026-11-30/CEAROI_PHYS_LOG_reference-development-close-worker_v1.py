"""Audit-only exact custody closure for the fixed 138 already-read sources."""
import collections
import difflib
import hashlib
import json
import re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path(__file__).parent
INDEX = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/refcapture_r1/out/CEAROI_PHYS_LOG_reference-development-source-reading-index_v1.json')
SCOPE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/refscope_r1/out/CEAROI_PHYS_LOG_reference-development-source-scope_v1.json')
NOTES = A / 'CEAROI_PHYS_LOG_reference-development-reading-progress_v1.md'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(INDEX.read_bytes()) == '82bdbbcbbad079e4fe878ca4422a025f335a36aadbf1753d3193500e0bcd4a8f'
    assert sha(SCOPE.read_bytes()) == 'b819d3256b601619d40c2af9712d31439177a8f2f9ad94aa70c0fbc2ec2a28d2'
    index = json.loads(INDEX.read_text(encoding='utf-8'))
    scope = json.loads(SCOPE.read_text(encoding='utf-8'))
    assert index['identity_count'] == 138 and len(index['packets']) == 51
    assert {r['sha256'] for r in index['identities']} == {r['sha256'] for r in scope['chunks'][0]['records']}
    notes = NOTES.read_text(encoding='utf-8')
    note_lines = notes.splitlines()
    texts, sections, records, missing = {}, [], [], []
    source_hashes = {r['sha256'] for r in index['identities']}
    for r in index['identities']:
        h = r['sha256']
        raw = Path(r['source_capture_path']).read_bytes()
        current = Path(r['path']).read_bytes()
        assert sha(raw) == h and sha(current) == h and len(raw) == r['bytes'] and current == raw, h
        text = raw.decode(r['encoding']).replace('\r\r\n', '\n').replace('\r\n', '\n')
        assert sha(text.encode('utf-8')) == r['normalized_utf8_sha256'], h
        baseline = r['baseline_sha256']
        if r['mode'] == 'FULL_BASELINE':
            assert baseline is None
            body = text
            state = 'COMPLETE_SOURCE_BODY_READ'
        else:
            assert r['mode'] == 'ALL_LITERAL_SOURCE_DELTAS' and baseline in texts
            prior = texts[baseline]
            left, right = prior.splitlines(True), text.splitlines(True)
            rebuilt = []
            for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, left, right).get_opcodes():
                if tag == 'equal':
                    rebuilt.extend(left[i0:i1])
                elif tag in ('replace', 'insert'):
                    rebuilt.extend(right[j0:j1])
            assert ''.join(rebuilt) == text
            body = ''.join(difflib.unified_diff(left, right, fromfile=baseline, tofile=h, n=5))
            state = 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ'
        texts[h] = text
        sections.append('\nFAMILY ' + r['family'] + '\nSOURCE ' + h + ' ' + r['path'] + '\nMODE ' + r['mode'] + ' ORDER_SIZE_SHA_NOT_AUTHORITY\n' + body)
        matches = []
        for n, line in enumerate(note_lines, 1):
            for token in re.findall(r'(?<![0-9a-f])[0-9a-f]{7,64}(?![0-9a-f])', line):
                if h.startswith(token) and sum(v.startswith(token) for v in source_hashes) == 1:
                    matches.append(dict(line=n, unique_exact_prefix=token))
        lines = sorted({m['line'] for m in matches})
        if not lines:
            missing.append(h)
        records.append(dict(r, semantic_review=state, review_state=state,
                            review_note=str(NOTES), review_note_lines=lines, note_prefix_matches=matches,
                            packet_numbers=[p['number'] for p in index['packets'] if h in p['sources']],
                            current_and_retained_exact=True,
                            body_review_claim='Human literal reading recorded separately; custody assertions do not imply execution or approval.'))
    assert not missing, ('NO_UNIQUE_MANUAL_NOTE', missing)
    packet_texts = []
    for n, p in enumerate(index['packets']):
        assert p['number'] == n
        raw = Path(p['path']).read_bytes()
        assert len(raw) == p['bytes'] and sha(raw) == p['sha256']
        text = Path(p['path']).read_text(encoding='utf-8')
        assert len(text) == p['characters']
        packet_texts.append(text)
    assert ''.join(packet_texts) == ''.join(sections), 'LITERAL_STREAM_DIFFERS'
    result = dict(schema='exact-reference-development-source-body-coverage-v1',
                  scope='Fixed five-reference-development-context 138 source identities; no transitive expansion.',
                  index=str(INDEX), index_sha256=sha(INDEX.read_bytes()),
                  source_scope=str(SCOPE), source_scope_sha256=sha(SCOPE.read_bytes()),
                  identity_count=len(records), family_count=index['families'], source_bytes=sum(r['bytes'] for r in records),
                  counts=dict(collections.Counter(r['review_state'] for r in records)),
                  review_note=str(NOTES), review_note_sha256=sha(NOTES.read_bytes()),
                  packets=index['packets'], packet_count=51, characters=sum(p['characters'] for p in index['packets']),
                  normalized_literal_stream_sha256=sha(''.join(sections).encode('utf-8')),
                  all_raw_and_current_sources_exact=True, all_packets_fresh_exact=True,
                  all_literal_baselines_and_deltas_reconstructed=True, all_manual_note_prefixes_present=True,
                  records=records, errors=[],
                  target_imports=0, target_executions=0, world_cells_read=0, new_authority=False,
                  shared_csv_modified=False, historical_run_or_morphology_acceptance_inferred=False)
    dest = a.out / 'CEAROI_PHYS_LOG_reference-development-source-coverage_v1.json'
    dest.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=True, identities=len(records), counts=result['counts'], source_bytes=result['source_bytes'],
                          packets=51, coverage=str(dest), sha256=sha(dest.read_bytes()))), flush=True)


if __name__ == '__main__':
    dispatch(main)

