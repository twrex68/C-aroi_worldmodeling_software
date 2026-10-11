"""Record approved consumer integration and immutable growth evidence."""
import hashlib
import json
import re
from pathlib import Path

R = Path(__file__).resolve().parents[3]
W = R / 'ChatGPT/world_model'
P, E = W / 'profiles', W / 'evidence'
T = R / 'ChatGPT/model_update_review_20261009'


def read(p):
    return json.loads(p.read_bytes().decode('utf-8'))


def ref(p):
    return dict(path=p.relative_to(R).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest(), bytes=p.stat().st_size)


def save(p, value):
    with p.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')


def append(p, value):
    p.write_bytes(p.read_bytes() + value.encode('utf-8'))


grid = read(E / 'carrand_estuary_consumer_full_v1.json')
edge = read(E / 'carrand_falls_edge_verified_v1.json')
coverage = read(E / 'carrand_estuary_coverage_v2.json')
reference = read(E / 'saral_immutable_reference_v1.json')
resumed = read(E / 'saral_immutable_resume_v1.json')
preservation = read(E / 'carrand_data_preservation_v3.json')
assert all(r['passed'] for r in (grid, edge, coverage, reference, resumed, preservation))
c = read(P / 'carrand_system_contract_v55.json')
c['supersedes'] = ref(P / 'carrand_system_contract_v55.json')
c['status'] = 'Approved estuary and joining bed integrated with original coastline and exact fine terrain priority. Five native/fine coast sampling gaps repaired. All lake and island centres preserved. Immutable actual-driver core recovery verified. Full terrain and hydrology remain unfinished.'
c['estuary_terrain_integration'] = dict(
    manifest=ref(P / 'carrand_saral_terrain_v16.json'),
    reader=ref(T / 'tools/carrand_saral_terrain_reader_v13.py'),
    native_support=ref(E / 'carrand_estuary_native_support_v1.work/CARRAND_ESTUARY_NATIVE_SUPPORT_v1.json'),
    coarse_grid_verification=ref(E / 'carrand_estuary_consumer_full_v1.json'),
    coast_edge_verification=ref(E / 'carrand_falls_edge_verified_v1.json'),
    exhaustive_centre_verification=ref(E / 'carrand_estuary_coverage_v2.json'),
    grid_measurements=grid['result']['measurements'],
    edge_measurements=edge['result']['measurements'],
    lake_centres=coverage['result']['total_lake_centres'],
    fine_island_land_centres=coverage['result']['total_island_land_centres'],
    resolved_upstream_points=edge['result']['resolved_grid_points'],
    estuary_feature_id=7,
    water_reference='Mean sea zero design reference, separately flagged. It is not a solved flowing/tidal water surface.',
    scope='Exact authored coarse-node replay, unchanged accepted native lake/fine island centres, and same-native-cell coastal sampling repair. No change to source arrays, accepted coast/fronts/beds or individual lake levels. Unsampled subcell continuity and complete production stages remain unproven.',
    full_terrain_chain_proven=False, hydrology_computed=False)
c['current_terrain_reader'] = c['estuary_terrain_integration']['manifest']
c['previous_fresh_saral_driver_integration'] = c['fresh_saral_driver_integration']
d = dict(c['fresh_saral_driver_integration'])
d.update(candidate=ref(T / 'terrain_candidates_v2/l3_mountain_lem_v47_saral.py'),
         state=ref(T / 'tools/saral_driver_growth_state_v2.py'),
         reference=ref(E / 'saral_immutable_reference_v1.json'),
         planned_interruption=ref(E / 'saral_immutable_interrupt_v1.json'),
         resumed=ref(E / 'saral_immutable_resume_v1.json'),
         immutable_history=dict(steps=[r['done'] for r in reference['result']['journal']['checkpoints']],
                                interrupted_steps=[25, 50, 75], copied_early_commits_unchanged=True,
                                exact_float64_recovery=True, changed_signature_refused=True,
                                scope='Actual registered 81 x 222 Saral core growth/resampling; not whole-component fitting or full-chain recovery. Historical D46 rolling runs remain unchanged.'))
c['fresh_saral_driver_integration'] = d
c['data_retention']['previous_audit'] = c['data_retention']['audit']
c['data_retention']['audit'] = ref(E / 'carrand_data_preservation_v3.json')
c['data_retention']['immutable_growth_successor'] = d['candidate']
c['blockers'][3] = 'Actual native/resampled D47 convergence and immutable checkpoint recovery are proven on the registered Saral core. Extend runtime-bound production completion, full-component fit state and recovery, complete source coverage and later stages; raw core growth is not finished terrain.'
c['blockers'][8] = 'Approved estuary/local joining bed now use the original native coastline and exact fine terrain priority. Five upstream sampling gaps are repaired using their own native-cell water/bed values. Fine subcell interfaces, tailwater/tides and hydraulic behavior remain unproven.'
c['blockers'][11] = 'Current source and actual D47 core growth/recovery are verified. Range-wide fit statistics, accepted late-stage valley carry, full coverage and downstream consumers remain; raw growth changes unheld grade heights and must not be adopted as the accepted grading.'
c['next_work'] = [
    'Use actual reader v13 / manifest v16 for subsequent current-water/bed queries. Preserve all named-lake, fine-island, upstream Falls and native coastline priorities. Resolve any new unsupported query by source evidence, never a generic sea-level fill.',
    *c['next_work'][4:],
    'Use D47 immutable journals for further actual core growth. Expand whole-component and later-stage recovery separately; do not modify historical D45/D46 generations.',
    'Before the next delivery compare all retained assets against preservation catalogue v3. Preserve failed, superseded and partial outputs and source/configuration snapshots.']
save(P / 'carrand_system_contract_v56.json', c)

u = 'C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/'
para = f'**Current Saral integration:** [Contract v56](<{u}profiles/carrand_system_contract_v56.json>) binds the approved estuary/local joining bed through reader v13 / manifest v16. All 86,411 design-grid queries replay correctly, with five upstream sampling gaps repaired within their original wet native cells. Every one of the 1,296,128 named-lake centres and 164,934 fine island land centres retains its accepted values. Actual D47 core growth now preserves all nine immutable checkpoints and resumes bit-exactly from step 75 to convergence at 220. Preservation catalogue v3 confirms all 401 previous assets unchanged (432 assets now retained). No visual decision is pending. Full component fits, source/consumer migration, later terrain stages and hydrology remain unfinished.'
for name in ('README.md', 'HANDOFF_CARRAND_PILOT.md', 'CARRAND_INPUT_CONTRACT.md', 'CARRAND_RELIEF_METHOD.md'):
    p = W / name
    text = p.read_bytes().decode('utf-8')
    text, count = re.subn(r'\*\*Current Saral integration:\*\*[^\r\n]*', lambda _: para, text, count=1)
    assert count == 1
    text = text.replace('[integrity catalogue v2]', '[integrity catalogue v3]').replace('evidence/carrand_data_preservation_v2.json>', 'evidence/carrand_data_preservation_v3.json>')
    p.write_bytes(text.encode('utf-8'))

append(W / 'RUN_CONTROL.md', f'''

## Immutable actual-driver checkpoint successor, 11 October 2026

The opt-in D47 candidate uses `saral_driver_growth_state_v2.py` and the existing tested `CheckpointStore` to preserve every published float64 growth state in a content-addressed, contiguous signed journal. Each state includes original pits, full convergence history and numerical diagnostics. The signature includes the scientific inputs, engine/adapter sources, chunk policy and relevant runtime versions. Recovery validates the complete journal and refuses changed signatures or a legacy rolling checkpoint; it never silently starts over.

On the actual registered 81 x 222 Saral core, [reference](<{u}evidence/saral_immutable_reference_v1.json>), [planned interruption](<{u}evidence/saral_immutable_interrupt_v1.json>) and [resume](<{u}evidence/saral_immutable_resume_v1.json>) retain states 25/50/75/100/125/150/175/200/220. The stop at 75 exits 86 intentionally. Resume copies its immutable journal into a fresh generation; the three copied records/blobs remain byte-identical and the final terrain, float64 state, pits, history, numerical records and convergence equal the uninterrupted run. The accepted 807 fixed bank/water cells remain exact. This proves core growth/resampling recovery, not whole-component fits, later stages, a host power-loss guarantee or full-chain restart. D45/D46 original evidence remains unchanged.

[Preservation catalogue v3](<{u}evidence/carrand_data_preservation_v3.json>) supersedes v2 for the next comparison: all 401 former assets unchanged; 432 current assets, including 84 checkpoint blobs and 282 NPY/NPZ containers. The two bound original inputs match. Large binary assets remain managed local files outside Git; independent backup has not been verified. All subsequent production steps must retain their own immutable intermediate state and obey the existing one-CPU / 256 MiB / 120 s serial policy.
''')

append(W / 'SARAL_INTEGRATION_AUDIT_2026-10-11.md', '''

## SI-78: native coastline and approved estuary consumer

The native support producer streams the original partition classification and lake IDs over the registered estuary bounds, applies only the already approved removed-barrier patch, and saves a separate immutable NPZ/control pair. Estuary reader v1 interpolates the accepted joined bed only over supported wet donors, gates queries by the original native wet mask, and snaps spherical round trips within 1e-8 of an authored grid node for exact replay. Combined reader v12 preserves prior lake/river/Falls/island and accepted land-control priority. The estuary receives separate feature ID 7 and a mean-sea-reference flag; zero remains a design datum, not a hydraulic/tidal solution.

The first 2,010-point pilot wrote its query array, then failed strict JSON publication because the five unsupported bed diagnostics were NaN. This was a normal Python ValueError/exit 1, not a resource or native fault. Its partial array and failed receipt remain. Verifier v2 writes JSON null for unsupported values and replaces two literal-true checks with actual feature/reference assertions; all six checks pass (574 estuary samples, 1,436 unchanged). Verifier v3 then queries all 86,411 nodes: 24,843 estuary samples and 61,568 unchanged prior results, with exact authored bed replay and actual native-wet gating. The five upstream points remain separate at this stage.

## SI-79: upstream source diagnosis and same-native-cell coast repair

Exhaustive coverage v1 preserves all 1,296,128 named-lake centres and 164,934 fine island land centres. It also saves source context around the five upstream points. Each is original native water, outside the northern profile's supplied field, and inside the Falls fine grid, but its nearest fine centre samples dry land. The Falls producer samples native coast at fine centres; arbitrary-point rounding can cross the native-cell edge. This is a sampling-support artifact, not a missing sea-level channel or an author geometry decision.

Edge reader v1 searches the 3 x 3 neighbouring fine centres only when an otherwise unclaimed point is original native water and inside the saved fine-grid footprint. It selects the nearest wet donor in the same original native cell, copies that donor's exact water/bed pair, and refuses accepted land-control overlap. Combined reader v13 / manifest v16 retains prior terrain and approved estuary precedence. Four corrected points retain their approximately 400 m upstream water and one retains approximately 250 m; all retain Falls feature ID 5. No source array, front, coastline or accepted bed value changes.

All eight edge checks pass: the other 86,406 design-grid results remain exact; the intended five points are repaired. Of 3,624 fine coastal corner probes, 1,127 exercise the extension, every donor belongs to the same original wet cell, and no dry native cell is flooded. Maximum donor distance is 0.1579987784 km and no native-wet probe remains unsupported. These are stated probe results, not a proof of every possible subcell interface. Coverage v2 repeats the exhaustive named-lake and fine-island checks after the code change; all fourteen checks pass with no estuary or edge claims on those accepted centres.

## SI-80: immutable growth checkpoint implementation and actual recovery

Opt-in driver D47 changes D46's growth-state adapter to v2 while preserving its scientific growth operations. The adapter publishes every bounded float64 state to the existing tested immutable CheckpointStore instead of replacing a latest NPZ. It binds input arrays/parameters, engine and adapter source hashes, chunk policy and relevant runtime versions. Records are contiguous, content-addressed and checked on recovery; changed signatures and legacy rolling state are refused. Historical D45/D46 sources and arrays remain unchanged. The candidate source was AST-checked before any bound execution.

The actual 81 x 222 Saral source core converges at step 220, exactly matching the earlier raw-growth delivery and all 807 fixed cells. Reference v1 retains nine readable, complete states at 25/50/75/100/125/150/175/200/220; every history is an exact prefix of the final numerical history. Interrupt v1 intentionally exits 86 after retaining 25/50/75. Resume v1 copies that journal into a new generation, preserves all three copied commits and blobs byte-for-byte, and produces identical native terrain, float64 state, original pits, history, numerical records, signature and stop state. Ten reference and nineteen resume checks pass. Differences between independent run envelopes can include timing metadata; their compressed-file bytes are not claimed identical. Reference took 10.597 s, intentional interruption 4.384 s, resume 7.148 s. This is actual core growth/resampling evidence, not complete component fitting or full-chain recovery.

## SI-81: preservation, delivery limits and continuation

Catalogue v3 stream-hashes all saved pilot assets and compares every v2 entry: all 401 prior files remain with identical bytes. It inventories 432 assets totaling 181,358,917 bytes: 282 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All 429 pre-existing bindings match; three formerly unbound diagnostic/partial arrays receive catalogue identities. Both bound original inputs match. Failed and superseded generations are retained. Older world archives and independent backup are not newly verified. Git tracks the code, controls and evidence metadata; it does not back up these ignored binary arrays.

All numerical jobs are single-attempt serial runs under the unchanged one-CPU / 256 MiB / 120 s policy and have zero active processes on return. A normal-sandbox helper setup error prevented two read-only commands from starting; the scoped authorized read path succeeded. No numerical job was retried, no process tree remained active, and no source asset was overwritten, relocated or deleted.

Contract v56 records completed consumer integration, the five-point repair, exhaustive accepted-centre preservation and immutable core checkpoint recovery. No visual question remains. Next use reader v13 / manifest v16 to migrate the six obsolete seal-ring contacts only inside justified receiving corridors, verify the twelve potential lone-stamp contacts and 148 actual raster joins, then complete whole-component fits, late valley carry, dry-shore constraints, fine islands and later terrain stages. Subcell coastal/estuary interfaces, full-chain recovery and physical tailwater/catchment/forcing/ledger work remain open. Do not treat raw core growth as the final approved valley terrain.
''')
print('Recorded contract v56 and audit SI-78 through SI-81')
