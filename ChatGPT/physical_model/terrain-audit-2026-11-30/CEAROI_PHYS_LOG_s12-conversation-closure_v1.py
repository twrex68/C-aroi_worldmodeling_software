"""Bind completed manual source reading to exact frozen identities; stdlib only.

No audited target is imported or executed. No source/data payload is modified.
"""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).parent
PACKETS = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/patchersplit_r1/out')
ROSTER = PACKETS / 'CEAROI_PHYS_LOG_s12-conversation_evidence-roster_v1.json'
EXPECTED = '8b3af7338c4fc166f3305cf795cabb5766d34070bf8e7567535bc66c334f0fd7'
NOTES = HERE / 'CEAROI_PHYS_LOG_s12-conversation-reading-progress_v1.md'


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def role(name):
    # Manual roles assigned after the literal bodies, including payloads, were read.
    if name.startswith('make_source_support'):
        return 'Verified-source custody, import, support geometry or raw-route adapter generator'
    if name.startswith('make_uplift_field'):
        return 'Uplift/start/ceiling field producer source transformation'
    if name.startswith('make_world_island'):
        return 'Island layout, field or shoreline source transformation'
    if name.startswith('make_tracked_run'):
        return 'Execution/provenance tracker source transformation'
    if name.startswith('make_tributary_inventory'):
        return 'Complete tributary support inventory source transformation'
    if name.startswith('make_transition'):
        return 'Retained-context transition preparation, fitting or review source transformation'
    if name.startswith('make_target') or name.startswith('make_whole'):
        return 'Reference context preparation, accounting or same-scale review source transformation'
    if name.startswith('record_') or name == 'write_range_atlas_doc_v1.py':
        return 'Historical authority/proposal document writer with module-entry writes'
    if name == 'patch_shore_feather_v1_gate_c4c8.py':
        return 'In-place source mutator with module-entry writes'
    if name.endswith('.sh'):
        return 'Executable scratch orchestration with subprocess/cleanup/overwrite effects'
    if name in ('step1_mapping.py', 'step4_native_masks.py'):
        return 'Source-art registration or proposed-mask extraction script'
    if name in ('render_phys.py', 'v3_summary.py'):
        return 'Saved-output display or report aggregation script'
    if name in ('make_spike_grade_v2.py', 'make_stitch_rechecks_v3.py'):
        return 'Field grading or connectivity-gate source transformation'
    return 'Numerical, morphology, routing or rendering diagnostic/test source'


def main():
    assert sha(ROSTER.read_bytes()) == EXPECTED
    roster = json.loads(ROSTER.read_text(encoding='utf-8'))
    identities = roster['identities']
    assert len(identities) == 126 and len(roster['families']) == 67
    assert len({x['sha256'] for x in identities}) == 126
    assert all(x['mode'] == 'FULL_BASELINE' for x in identities)
    lines = NOTES.read_text(encoding='utf-8').splitlines()
    manual = {}
    for number, line in enumerate(lines, 1):
        if not line.startswith('- '):
            continue
        match = re.match(r'- ([^,]+), SHA([0-9a-f]{8})\.\.\.:\s*(.*)', line)
        assert match, (number, line[:100])
        name, prefix, description = match.groups()
        if re.fullmatch(r'v\d+', name):
            name = 'make_source_support_' + name
        if not name.endswith(('.py', '.sh')):
            name += '.py'
        assert name not in manual, name
        manual[name] = (number, prefix, description)
    assert len(manual) == 126
    assert set(manual) == {Path(x['path']).name for x in identities}
    packets = []
    for number in range(50):
        path = PACKETS / f'CEAROI_PHYS_LOG_s12-conversation_evidence-reading-{number:03d}_v1.txt'
        blob = path.read_bytes()
        packets.append(dict(index=number, path=str(path), sha256=sha(blob), bytes=len(blob),
                            semantic_review='COMPLETE_LITERAL_BODY_READ_IN_ORDER_WITH_SPLIT_BODY_CONTINUATIONS',
                            source_sha256=roster['block_sources'][number]))
    rows = []
    for index, item in enumerate(identities):
        path = Path(item['path'])
        blob = path.read_bytes()
        assert len(blob) == item['bytes'] and sha(blob) == item['sha256'], str(path)
        line, prefix, description = manual[path.name]
        assert item['sha256'].startswith(prefix), path.name
        packet_ids = [p['index'] for p in packets if item['sha256'] in p['source_sha256']]
        assert packet_ids
        rows.append(dict(index=index, sha256=item['sha256'], path=str(path), bytes=len(blob),
                         family=item['family'], aliases=item['original']['all_aliases'],
                         semantic_review='COMPLETE_LITERAL_BODY_READ', mode='FULL_BASELINE',
                         manual_role=role(path.name), manual_operations_and_limits=description,
                         manual_notes_path=str(NOTES), manual_notes_line=line, packet_indices=packet_ids,
                         source_data_versions_status='LITERAL_REFERENCES_READ_IN_CONTEXT_DATA_PAYLOADS_NOT_OPENED',
                         historical_run_attribution='SOURCE_SEMANTICS_ONLY_NOT_NEW_RUNTIME_OR_PRIMARY_APPROVAL_VERIFICATION',
                         current_authority='NOT_ESTABLISHED_BY_SOURCE_READING',
                         target_imported=False, target_executed=False))
    result = dict(schema='s12-conversation-source-semantic-coverage-v1',
                  count=126, unique_sha256=126, families=67, full_literal_bodies=126,
                  exact_baseline_all_literal_deltas=0, packets=50,
                  source_bytes=sum(x['bytes'] for x in rows),
                  reading_characters=roster['reading_characters'], roster_path=str(ROSTER),
                  roster_sha256=EXPECTED, manual_notes_path=str(NOTES),
                  manual_notes_sha256=sha(NOTES.read_bytes()), packet_custody=packets,
                  records=rows, audited_targets_imported=False, audited_targets_executed=False,
                  terrain_generated=False, source_or_canon_modified=False,
                  scope_limit='Exact frozen126 bodies only; no transitive dependency expansion, external-payload closure or broader-project completeness claim.')
    out = HERE / 'CEAROI_PHYS_LOG_s12-conversation-source-coverage_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=126, families=67, source_bytes=result['source_bytes'],
                          coverage_bytes=out.stat().st_size, coverage_sha256=sha(out.read_bytes()),
                          notes_sha256=result['manual_notes_sha256'])))


if __name__ == '__main__':
    main()
