"""Make the author's named medium package govern terrain/hydrology AND marine refresh."""
from pathlib import Path
from datetime import datetime
from urllib.parse import unquote
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'ChatGPT/bathymetry_creation_instructions_20260925'
OUT = BASE / 'package_provenance_v3'
sys.path.insert(0, str(ROOT / 'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV

if OUT.exists():
    raise SystemExit('Refused: package_provenance_v3 already exists')

medium = '../s12v2%20audit/medium_handoff_v1/'
governing = (
    '**Governing instructions and process for the medium terrain/hydrology update and marine refresh:** '
    f'use [Claude starting instructions for the Cëaroi medium update]({medium}CLAUDE_START_HERE.md), '
    f'read [HANDOFF_PLAN.md]({medium}HANDOFF_PLAN.md) in full, '
    f'follow [AUTHOR_REQUEST.txt]({medium}AUTHOR_REQUEST.txt) for the exact author direction and clarifications, '
    f'and use [SOURCE_MAP.md]({medium}SOURCE_MAP.md) for implementation entry points. '
    'The author explicitly designates this package for **both** the medium terrain/hydrology work '
    'and its associated marine refresh after stitch and bathymetry creation. '
    'Follow its representative pilots, distinction between author requirements and proposed calibration, '
    'logical worker packages, independent reviewer and single integrator, measured compute pre-flight, '
    'one affected full evolution tile before scaling, valid-checkpoint reuse, per-stage and final gates, '
    'preservation, and final branch/river/marine handoff. '
    'The bathymetry dependency and rebuild instructions supplement that process; they do not replace it '
    'or authorize a separate marine-refresh procedure. Where summaries differ, follow the exact author '
    'requirements and this designated package under the current ruling chain and physical-model master prompt.'
)

edits = {}
start = BASE / 'CLAUDE_START_HERE.md'
text = start.read_text(encoding='utf-8')
anchor = '## The order of work\n'
assert text.count(anchor) == 1
edits[start] = text.replace(anchor, governing + '\n\n' + anchor)

instructions = BASE / 'BATHYMETRY_CREATION_INSTRUCTIONS.md'
text = instructions.read_text(encoding='utf-8')
anchor = '## 10a. Reconnect the later medium update without rebuilding everything\n'
assert text.count(anchor) == 1
edits[instructions] = text.replace(anchor, anchor + '\n' + governing + '\n')

stitch = ROOT / 'ChatGPT/world_stitch_instructions_20260925/WORLD_STITCH_INSTRUCTIONS.md'
text = stitch.read_text(encoding='utf-8')
anchor = 'Prepared 2026-09-25 for the final atlas build.'
assert text.count(anchor) == 1
edits[stitch] = text.replace(anchor, governing + '\n\n' + anchor)

contract_path = BASE / 'PROTECTION_AND_BUILD_CONTRACT.json'
contract = json.loads(contract_path.read_text(encoding='utf-8'))
contract['schema'] = 'cearoi_protected_fine_bathymetry_instruction_contract_v3'
contract['medium_update_interface'].update({
    'governing_start_instructions': 'ChatGPT/s12v2 audit/medium_handoff_v1/CLAUDE_START_HERE.md',
    'governing_process_plan': 'ChatGPT/s12v2 audit/medium_handoff_v1/HANDOFF_PLAN.md',
    'exact_author_direction': 'ChatGPT/s12v2 audit/medium_handoff_v1/AUTHOR_REQUEST.txt',
    'implementation_source_map': 'ChatGPT/s12v2 audit/medium_handoff_v1/SOURCE_MAP.md',
    'governs': ['medium_terrain_hydrology_update', 'associated_marine_refresh'],
    'bathymetry_dependency_instructions_role': 'supplement_designated_medium_process_not_replace_it',
    'required_process': ['representative_pilots', 'author_requirements_distinct_from_pilot_choices',
        'logical_worker_packages', 'independent_reviewer_and_single_integrator',
        'measured_compute_preflight', 'one_affected_full_evolution_tile_before_scaling',
        'valid_checkpoint_reuse', 'stage_and_final_gates', 'preservation', 'branch_river_marine_handoff']
})
edits[contract_path] = json.dumps(contract, indent=2, ensure_ascii=False) + '\n'

links = []
for path, content in edits.items():
    if path.suffix != '.md':
        continue
    for a, b in re.findall(r'\]\((?:<([^>]+)>|([^\s)]+))\)', content):
        target = a or b
        if target.startswith(('http://', 'https://')):
            continue
        resolved = Path(unquote(target.split('#')[0]))
        if not resolved.is_absolute():
            resolved = path.parent / resolved
        assert resolved.is_file(), f'Broken link: {path}: {target}'
        links.append({'document': PV.rel(path), 'target': target})

sources = [ROOT / ('ChatGPT/s12v2 audit/medium_handoff_v1/' + name)
    for name in ['CLAUDE_START_HERE.md', 'HANDOFF_PLAN.md', 'AUTHOR_REQUEST.txt', 'SOURCE_MAP.md']]
assert all(p.is_file() for p in sources)
OUT.mkdir()
backups = OUT / 'before'
snapshots = OUT / 'after'
backups.mkdir()
snapshots.mkdir()
records = []
for i, path in enumerate(edits):
    old = path.read_bytes()
    before = backups / f'{i:02d}{path.suffix}'
    before.write_bytes(old)
    assert PV.sha256(before) == PV.sha256(path)
    records.append({'path': PV.rel(path), 'previous_sha256': PV.sha256(before),
        'backup': before.relative_to(OUT).as_posix()})
for i, (path, content) in enumerate(edits.items()):
    path.write_text(content, encoding='utf-8')
    after = snapshots / f'{i:02d}{path.suffix}'
    after.write_bytes(path.read_bytes())
    assert PV.sha256(after) == PV.sha256(path)
    records[i].update({'sha256': PV.sha256(path), 'snapshot': after.relative_to(OUT).as_posix()})
source_records = []
for i, path in enumerate(sources):
    copy = snapshots / f'source_{i:02d}{path.suffix}'
    copy.write_bytes(path.read_bytes())
    source_records.append({'path': PV.rel(path), 'sha256': PV.sha256(copy), 'snapshot': copy.relative_to(OUT).as_posix()})
manifest = {'created': datetime.now().astimezone().isoformat(), 'status': 'documentation_clarification_only',
    'authority': 'Author explicitly designated the pasted Claude medium-update instructions and process for the medium terrain/hydrology update and marine refresh',
    'previous_package': 'package_provenance_v2', 'deliverables': records, 'governing_sources': source_records,
    'checks': {'local_links_valid': len(links), 'contract_json_valid': True,
        'both_phases_explicitly_governed': True, 'originals_preserved': True, 'model_run': False},
    'links': links}
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
PV.write_provenance(OUT, {
    'why': {'authority': 'Author explicit medium-process reference request; R73-1',
        'reason': manifest['authority'], 'requested_by': 'author via Codex'},
    'run': {'command': sys.argv, 'cwd': str(Path.cwd()), 'return_code': 0},
    'code': PV.code_record(Path(__file__)), 'inputs': source_records,
    'freeze': None, 'seeds': {}, 'parameters': {'model_run': False},
    'environment': PV.environment(), 'outputs': PV.files_of(OUT), 'producer_report': manifest})
print(json.dumps({'updated_documents_and_contract': len(edits), 'local_links_verified': len(links),
    'governing_sources': len(sources), 'package': PV.rel(OUT)}))
