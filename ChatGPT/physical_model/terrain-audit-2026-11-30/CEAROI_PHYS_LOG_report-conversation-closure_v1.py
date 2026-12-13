"""Owned documentary custody closure only; no targets, arrays, imports or terrain."""
import hashlib
import json
from pathlib import Path
import re
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

HERE = Path(__file__).parent
ROSTER = HERE / 'CEAROI_PHYS_LOG_report-conversation-roster_v1.json'
EXPECTED = 'e0f2a687e3f431b8f74f7073b6494aba0bae489d9fdda4d68ea5e54ceb7f831d'
NOTES = HERE / 'CEAROI_PHYS_LOG_report-conversation-reading-progress_v1.md'


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main(a):
    gate = declared.record()
    assert gate['declaration']['no_world_region']
    assert sha(ROSTER.read_bytes()) == EXPECTED
    roster = json.loads(ROSTER.read_text(encoding='utf-8'))
    assert roster['count'] == 108 and roster['source_bytes'] == 599654
    capture = Path(roster['capture'])
    assert sha(capture.read_bytes()) == roster['capture_sha256']
    notes = {}
    for line_number, line in enumerate(NOTES.read_text(encoding='utf-8-sig').splitlines(), 1):
        match = re.match(r'- (\d{3}):\s*(.*)', line)
        if match:
            number = int(match.group(1))
            assert number not in notes
            notes[number] = (line_number, match.group(2))
    assert set(notes) == set(range(32, 140))
    rows = []
    for record in roster['records']:
        number = record['number']
        path = Path(record['path'])
        copy = Path(record['retained_original'])
        original = path.read_bytes()
        retained = copy.read_bytes()
        assert original == retained
        assert len(original) == record['bytes'] and sha(original) == record['sha256']
        assert not record['credential_url_redactions']
        line, claims = notes[number]
        rows.append(dict(number=number, path=str(path), sha256=record['sha256'],
                         bytes=len(original), aliases=record['aliases'],
                         retained_original=str(copy), source_and_retained_fresh_exact=True,
                         semantic_review='COMPLETE_DOCUMENT_BODY_READ',
                         manual_notes_path=str(NOTES), manual_notes_line=line,
                         documentary_claims_chronology_and_limits=claims,
                         historical_execution='DOCUMENTARY_CLAIM_ONLY_NOT_RECOMPUTED_HERE',
                         current_authority='REQUIRES_PRIMARY_AND_LATER_RULING_CONTEXT',
                         cited_artifacts_followed=False, linked_world_arrays_opened=False))
    assert len(rows) == 108 and len({r['sha256'] for r in rows}) == 108
    assert sum(r['bytes'] for r in rows) == 599654
    result = dict(schema='report-conversation-document-semantic-coverage-v1', count=108,
                  unique_sha256=108, source_bytes=599654, range_inclusive=[32, 139],
                  roster_path=str(ROSTER), roster_sha256=EXPECTED,
                  original_capture_path=str(capture), original_capture_sha256=roster['capture_sha256'],
                  manual_notes_path=str(NOTES), manual_notes_sha256=sha(NOTES.read_bytes()),
                  metadata_worker_path=str(Path(__file__)), metadata_worker_sha256=sha(Path(__file__).read_bytes()),
                  declaration=gate['declaration'], records=rows,
                  truncation_recovery=dict(report042='Complete ordered lines1-105,106-210,211-315,316-end reread',
                                           report078='Complete D4 through before D6 reread',
                                           report130='Complete writer-error section through owner-total table reread'),
                  preparation_attribution='Earlier direct stdlib metadata freeze; not owned-worker time',
                  closure_attribution='This declared owned worker only verifies custody and manual-note linkage; it does not perform semantic review automatically',
                  model_targets_imported=False, model_targets_executed=False,
                  linked_arrays_opened=False, terrain_generated=False, source_or_canon_modified=False,
                  scope_limit='Only frozen REPORT032-139 bodies; no cited source/receipt/array/code completeness or primary acceptance/current fitness established by these documents alone')
    out = a.out / 'CEAROI_PHYS_LOG_report-conversation-source-coverage_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=108, source_bytes=599654, coverage_bytes=out.stat().st_size,
                          coverage_sha256=sha(out.read_bytes()), manual_notes_sha256=result['manual_notes_sha256'])), flush=True)


if __name__ == '__main__':
    dispatch(main)
