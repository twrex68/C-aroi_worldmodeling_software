"""Bind the author's retention instruction and exact estuary design approval."""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT/'ChatGPT/world_model'
P = PKG/'profiles'
E = PKG/'evidence'


def read(path):
    return json.loads(path.read_bytes().decode('utf-8'))


def ref(path):
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size)


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')


def append(path, value):
    path.write_bytes(path.read_bytes()+value.encode('utf-8'))


audit = read(E/'carrand_data_preservation_v1.json')
assert audit['passed'] and not audit['failures']
policy = dict(schema='carrand-data-retention-v1', author_instruction='Make sure as we are building the terrain we are preserving the data and arrays.',
    rules=[
        'Keep original shared inputs read-only at their existing paths.',
        'Use unique generation directories and exclusive publication for new controls, arrays, plates and receipts; never replace earlier completed generations.',
        'Retain superseded, failed and interrupted evidence with its status, source/config snapshots and input/output hashes. A failed attempt is not accepted terrain.',
        'Preserve numerical arrays separately from display images, including masks, coordinate registration, water/bed identities, parameter and source provenance.',
        'Retain each published recovery checkpoint. New long-running producer versions must use an immutable checkpoint journal or versioned step files; a rolling latest-state pointer is not the sole retained state.',
        'Before promoting a generation, rerun the preservation audit with the previous catalogue and verify that prior retained assets still exist with identical bytes. Publish the next catalogue without overwriting the previous one.',
        'No deletion, cleanup or bulk relocation is authorized by ordinary terrain progress; keep the earlier paused retention-triage operation separate.',
        'Keep large arrays as managed assets and commit small manifests, source and audit records. Git commits and hashes do not constitute an independent backup.'
    ], implementation_status='Standing producer/release requirement. Existing D46 rolling checkpoints are retained as currently saved; older overwritten intra-run states cannot be reconstructed. A successor is required before further long growth runs.',
    current_audit=ref(E/'carrand_data_preservation_v1.json'), independent_backup_verified=False,
    backup_scope='No new backup device, remote copy or cleanup is configured by this instruction.')
save(P/'carrand_data_retention_v1.json', policy)
review_path = E/'carrand_estuary_review_v3.work/CARRAND_ESTUARY_REVIEW_v3.json'
review = read(review_path)
approval = dict(schema='carrand-estuary-bed-author-approval-v1', author_reply='approved on channel design', approved=True,
    scope='The displayed estuary channel-and-shelf design north of the approved Falls: curving deeper channel, shallow margins and seaward deepening on plate v3.',
    review=ref(review_path), payload=review['payload'], plate=review['plate'], verification=ref(E/'carrand_estuary_verified_v1.json'),
    design_approved=True, terrain_adopted=False, hydrology_computed=False,
    implementation_standing='Continue integrating this accepted concept. Final joins, fine banks, tides, flowing water levels, salinity and discharge remain to be resolved; no implicit change to prior Falls/island/lake approvals.')
save(P/'carrand_estuary_bed_approval_v1.json', approval)
v = read(P/'carrand_system_contract_v52.json')
v['supersedes'] = ref(P/'carrand_system_contract_v52.json')
v['status'] = 'Estuary channel design v3 approved. All existing saved pilot arrays/checkpoints/plates catalogued; retain original and superseded generations. Continue terrain integration; full terrain and hydrology remain unfinished.'
v['data_retention'] = dict(policy=ref(P/'carrand_data_retention_v1.json'), audit=ref(E/'carrand_data_preservation_v1.json'))
v['resolved_visual_decisions'].append(dict(v['pending_visual_decision'], status='approved', author_reply=approval['author_reply'], approval=ref(P/'carrand_estuary_bed_approval_v1.json')))
v['pending_visual_decision'] = None
v['estuary_bed_design'].update(approved=True, approval=ref(P/'carrand_estuary_bed_approval_v1.json'))
v['blockers'][8] = 'Estuary channel-and-shelf concept v3 approved. Final receiving joins, fine banks, tidal tailwater and whole-system hydraulics remain.'
v['next_work'] = [
    'Integrate approved estuary v3 with the exact existing Falls, islands and coastline. Diagnose final joins explicitly; do not imply a solved water surface.',
    'Retain every existing generation and checkpoint under the preservation policy; verify the preceding catalogue before release. Use immutable checkpoint history before further long growth runs.',
    *v['next_work'][2:]
]
save(P/'carrand_system_contract_v53.json', v)
url='C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/'
para=f'**Current Saral integration:** The author approved the estuary channel design shown on plate v3. [Contract v53](<{url}profiles/carrand_system_contract_v53.json>) binds that exact approval and the [data-retention policy](<{url}profiles/carrand_data_retention_v1.json>). The preservation audit finds 267 array containers, 63 checkpoint blobs and 63 plates present, with all 356 existing hash bindings matching and two original inputs unchanged. Continue exact bed/shore joins and the remaining source, protection and terrain stages. Full terrain and hydrology remain unfinished; no new visual decision is pending.'
retention=f'**Data preservation:** Keep all original inputs and versioned generated arrays, checkpoints, failed/superseded attempts and source/configuration provenance. [Retention policy v1](<{url}profiles/carrand_data_retention_v1.json>) and [integrity catalogue v1](<{url}evidence/carrand_data_preservation_v1.json>) govern continuation. Verify prior saved bytes before each delivery. Arrays are managed local assets outside Git; this is preservation and integrity verification, not a verified independent backup.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=PKG/name; text=path.read_bytes().decode('utf-8')
    text,count=re.subn(r'\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:para,text,count=1)
    assert count==1
    if name in ('README.md','HANDOFF_CARRAND_PILOT.md'):
        text=text.replace(para,para+'\r\n\r\n'+retention,1)
    path.write_bytes(text.encode('utf-8'))
append(PKG/'RUN_CONTROL.md',f'\n\n## Terrain data retention, 11 October 2026\n\n{retention}\n\nFuture long-running terrain producers must retain every published checkpoint in an immutable journal or versioned step files. Existing D46 stores a rolling latest state within each run; its separate reference/interruption/resume work directories are preserved, but earlier overwritten steps are not claimed as retained. Update and verify the successor before launching another long growth run. No cleanup or archive relocation is authorized.\n')
append(PKG/'SARAL_INTEGRATION_AUDIT_2026-10-11.md','''

## SI-71: explicit preservation instruction and fresh integrity inventory

The author requests preservation of the data and arrays throughout construction. The standing retention profile records original-input immutability, distinct generation directories, failed/superseded evidence, numerical payloads plus registration, source/configuration identity, immutable future checkpoint history and prior-catalogue comparison before delivery. This strengthens an existing retention obligation; it does not authorize disk cleanup or moves.

The read-only streaming audit catalogues all 393 saved array/checkpoint/image assets under world_model/evidence: 267 NPY/NPZ containers, 63 BIN checkpoint blobs and 63 PNG plates, totaling 173,359,653 bytes. All 356 assets with existing hash references match at least one recorded identity. The other 37 receive an inventory hash, which alone does not prove their earlier integrity. Array headers are inspected without materializing arrays; full numerical semantics and ZIP payload CRC are not part of this audit. Two original estuary inputs (the native partition and reference elevation) match their recorded hashes. Older world archives and external libraries were not freshly scanned. This is local retention/integrity evidence, not an independent backup.

D46 currently replaces its latest checkpoint within a run. The separate interrupted step-75 and reference/resumed step-220 work directories remain saved; overwritten intermediate steps cannot be recovered by cataloguing. Before another long growth run, use an immutable checkpoint successor. No current array was edited, moved or deleted. Read-only filename lookup misses were corrected with inventory.

## SI-72: estuary channel design approved

The author replies "approved on channel design". Approval v1 binds the exact estuary review v3 image, control, float64 payload and independent verification. Contract v53 resolves the pending decision and resumes terrain integration. The accepted design is the displayed curved deeper channel, shallow shelves and gradual seaward deepening. It does not establish final joins, fine banks, a new flowing water surface, tides, salinity or hydraulic results. Earlier Falls/island/lake/Saral approvals remain in force. The immutable original proposal still correctly records its status at creation; the separate approval supplies the later decision.
''')
append(ROOT/'AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md',f'\n\n## Preserve terrain data; estuary channel design approved, 11 October 2026\n\nThe author: **"Make sure as we are building the terrain we are preserving the data and arrays."** [Retention policy v1](<{url}profiles/carrand_data_retention_v1.json>) makes that continuing requirement explicit, with the first fresh integrity catalogue and the limits of local storage recorded in audit SI-71. No deletion or bulk relocation is authorized.\n\nThe author then replies **"approved on channel design"**. [Estuary approval v1](<{url}profiles/carrand_estuary_bed_approval_v1.json>) binds the exact v3 channel-and-shelf design. [Contract v53](<{url}profiles/carrand_system_contract_v53.json>) resolves the review and continues physical integration. Full terrain and hydrology remain unfinished (SI-72).\n')
print('Preservation policy, estuary approval, contract v53 and audit SI-71–72 recorded.')
