"""Install the author's universal Earth-reference lifecycle in the existing chain.
REUSE CHECK: searched scripts/catalog for exemplar, terrain synthesis and DEM seed;
read c1_etopo_windows_v1, c1_dem_anchors_v1, cearoi_carve_families_v2,
s13_complete_v5 and c1_s12_medium_chain_v42. Extend their acquisition/completion/
runner line; no replacement terrain model. This patch changes admission, not heights.
Frozen older versions remain historical evidence, not compliant future launchers.
"""
import ast
import hashlib
import os
from pathlib import Path

EXTENSION = r'''

# AUTHOR 2026-10-31: ALL terrain types/families, including future/unlisted ones,
# START and STOP with 6–12 geographically varied high-fidelity Earth DEM and
# scientific-image examples per SUBCLASS. Use transformed seeds/inspiration, NEVER
# exact Earth copies. Metrics, topology and inspected morphology all matter.
# This validates evidence binding/coverage; it cannot certify visual truth itself.
# Taxonomy is an extensible modelling inventory, NOT a claim that Earth reference
# banks or physical solvers for these subclasses have already been qualified.
# Sources: author's Geographical_feature, Glossary_of_landforms, Geomorphology,
# Orogeny, Drainage_system_(geomorphology), Physiographic_region links (2026-10-31).
EARTH_TERRAIN_SUBCLASSES = {
    'alpine_mountains': ('glaciated_massif', 'carbonate_massif', 'crystalline_massif', 'paraglacial_massif'),
    'andean_mountains': ('volcanic_arc', 'arid_high_plateau_margin', 'humid_dissected_front', 'glaciated_cordillera'),
    'other_mountains': ('collision_front', 'fold_thrust_belt', 'accretionary_belt', 'old_eroded_orogen', 'fault_block'),
    'hills_roughlands': ('rounded_dendritic', 'structural_trellis', 'rocky_knob_basin', 'badlands', 'loess_gullies'),
    'plains': ('humid_dissected', 'dry_dissected', 'rolling_loess', 'till_plain', 'outwash', 'alluvial', 'lacustrine', 'coastal'),
    'plateaus': ('sedimentary_dissected', 'basaltic', 'crystalline', 'karstic', 'uplifted_peneplain'),
    'canyonlands': ('layered_rock', 'bedrock_gorge', 'slot_canyon', 'incised_meander', 'badland_transition'),
    'river_valleys': ('confined_bedrock', 'terraced_alluvial', 'meandering_floodplain', 'braided', 'anabranching', 'ephemeral'),
    'drainage_networks': ('dendritic', 'parallel', 'trellis', 'rectangular', 'radial', 'centripetal', 'deranged', 'annular', 'angular'),
    'lakes': ('tectonic', 'glacial_overdeepened', 'moraine_dammed', 'volcanic', 'karst', 'oxbow', 'endorheic_playa'),
    'rifts': ('asymmetric_half_graben', 'symmetric_graben', 'volcanic_rift', 'rift_lake_corridor', 'uplifted_rift_shoulder'),
    'coasts': ('rocky_headland', 'soft_cliff', 'barrier_lagoon', 'ria', 'tidal_flat', 'deltaic', 'mangrove', 'reef_fringed'),
    'fjords': ('branching_alpine', 'trough_sill', 'skerry_fjard', 'glaciated_plateau_margin'),
    'islands': ('continental_fragment', 'young_volcanic', 'eroded_volcanic', 'barrier', 'coral_atoll', 'uplifted_reef', 'glacial_archipelago'),
    'glacial_depositional': ('moraine', 'drumlin_field', 'esker_kame', 'outwash_fan'),
    'periglacial': ('thermokarst', 'patterned_ground', 'solifluction', 'rock_glacier'),
    'aeolian': ('barchan_field', 'linear_dunes', 'star_dunes', 'parabolic_dunes', 'yardang', 'deflation_basin'),
    'karst': ('doline_field', 'cockpit', 'tower', 'polje', 'karst_valley'),
    'volcanic': ('shield', 'stratovolcano', 'caldera', 'lava_plateau', 'maar', 'lava_flow_field'),
    'hillslope': ('talus', 'landslide', 'debris_flow_fan', 'soil_mantled', 'bedrock_scarp'),
    'wetlands': ('riverine', 'lacustrine', 'peatland', 'salt_marsh', 'mangrove_tidal'),
    'submarine': ('shelf', 'slope_canyon', 'submarine_fan', 'abyssal_plain', 'ridge', 'trench', 'seamount', 'reef_platform'),
    'impact': ('simple_crater', 'complex_crater', 'eroded_crater'),
    'transitions': ('mountain_piedmont', 'escarpment_apron', 'valley_wall_floor', 'shoreface', 'basin_margin')
}

def earth_reference_evidence(contract_path, stage, phase, command, outputs=None, input_hashes=None, project=None):
    def need(value, message):
        if not value:
            raise ValueError('EARTH REFERENCE HOLD: ' + message)
    def digest(value):
        return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    need(phase in ('before', 'after'), 'invalid lifecycle phase')
    need(contract_path, 'reference contract required for every shaping stage')
    path = Path(contract_path).resolve(strict=True)
    cfg = json.loads(path.read_text(encoding='utf-8-sig'))
    need(cfg.get('schema') == 'earth-reference-lifecycle-v1', 'unknown contract')
    row = cfg.get('stages', {}).get(stage)
    need(isinstance(row, dict), 'uncovered stage ' + stage)
    families = row.get('families', [])
    need(families and len(set(families)) == len(families), 'missing/duplicate affected families')
    leaves = {major + '/' + sub for major, subs in EARTH_TERRAIN_SUBCLASSES.items() for sub in subs}
    need(set(families) <= leaves, 'declare registered major/subclass leaves; broad or unknown classes are held')
    need(row.get('coverage_reviewed') is True, 'affected-family inventory not reviewed')
    bound = {str(path): sha256_file(path)}
    def asset(record, require_hash=True):
        need(isinstance(record, dict), 'missing evidence asset')
        p = Path(record['path'])
        need(p.is_absolute(), 'evidence paths must be absolute')
        p = p.resolve(strict=True)
        need(p.is_file() and p.stat().st_size > 0, 'empty evidence')
        h = sha256_file(p)
        need(not require_hash or h == record.get('sha256'), 'changed evidence: ' + str(p))
        bound[str(p)] = h
        return p
    asset(row.get('family_inventory'))
    asset(row.get('reference_usage_ledger'))
    process = row.get('process_model', {})
    need(all(process.get(k) for k in ('geological_context', 'structure_and_lithology',
         'climate_and_water', 'process_sequence', 'sediment_sources_and_sinks',
         'boundary_conditions', 'time_and_length_scales', 'resolution_limits', 'primary_sources')),
         'missing process-based geomorphology context/sequence/source basis')
    refs = {}
    reference_sets = set()
    for family in families:
        examples = cfg.get('families', {}).get(family, [])
        need(6 <= len(examples) <= 12, family + ' requires 6–12 Earth examples')
        ids, places, dem_hashes = set(), set(), set()
        for ref in examples:
            identity = ref.get('id')
            place = ref.get('example_key')
            need(identity and identity not in ids and place and place not in places,
                 'repeated identity/geographic example in ' + family)
            ids.add(identity); places.add(place)
            need(all(ref.get(k) for k in ('source_url', 'bounds_wgs84', 'vertical_datum',
                 'native_resolution_m', 'effective_resolution_m', 'family_match', 'limitations')),
                 'incomplete scientific metadata for ' + identity)
            need(ref.get('high_fidelity_reviewed') is True, 'unqualified resolution/source')
            asset(ref.get('dem')); asset(ref.get('scientific_image'))
            need(ref['dem']['sha256'] not in dem_hashes, 'duplicate DEM example')
            dem_hashes.add(ref['dem']['sha256'])
            need(all(isinstance(ref[k], (int, float)) and ref[k] > 0 for k in
                     ('native_resolution_m', 'effective_resolution_m')), 'invalid spatial resolution')
        need(len({r.get('geographic_region') for r in examples if r.get('geographic_region')}) >= 2,
             'examples lack geographic diversity')
        key = frozenset(places)
        need(key not in reference_sets, 'subclasses cannot reuse an identical reference bank')
        reference_sets.add(key)
        refs[family] = examples
        seed = row.get('seed_adaptation', {}).get(family, {})
        need(seed.get('reference_ids') and set(seed['reference_ids']) <= ids,
             'missing Earth-derived seed assignment')
        need(seed.get('exact_copy') is False and seed.get('transform') and seed.get('geography_binding'),
             'seed must be transformed for authored geography, not copied')
        need(seed.get('reuse_limits') and seed.get('selection_rationale'), 'seed diversity/reuse plan absent')
    # The AFTER receipt is published after compute at its predeclared path. Its
    # hash cannot be known beforehand; bind the measured hash in COMPLETE below.
    proof_path = asset(row.get(phase), require_hash=(phase == 'before'))
    proof = json.loads(proof_path.read_text(encoding='utf-8-sig'))
    need(proof.get('stage') == stage and proof.get('phase') == phase, 'wrong comparison phase/stage')
    need(proof.get('command_sha256') == digest(command), 'comparison belongs to another command')
    need(proof.get('reference_set_sha256') == digest(refs), 'comparison uses another reference set')
    terrain = proof.get('terrain', [])
    need(terrain, 'comparison has no terrain identity')
    for member in terrain: asset(member)
    compared = {str(Path(p['path']).resolve()): p['sha256'] for p in terrain}
    if input_hashes is not None:
        need(phase == 'before' and project is not None, 'invalid input binding request')
        need(proof.get('input_hashes') == input_hashes, 'pre-comparison does not bind actual stage inputs')
        actual_inputs = {str((Path(project)/p).resolve()): h for p,h in input_hashes.items()}
        need(all(actual_inputs.get(p) == h for p,h in compared.items()), 'compared terrain is not a stage input')
    if outputs is not None:
        actual = {str(Path(p).resolve()): h for p, h in outputs.items()}
        need(proof.get('output_artifacts') == actual, 'final proof does not bind exact output artifacts')
        need(all(actual.get(p) == h for p,h in compared.items()), 'compared terrain is not an output artifact')
    for family, examples in refs.items():
        comparison = proof.get('comparisons', {}).get(family, {})
        need(set(comparison) == {r['id'] for r in examples}, 'incomplete family comparison')
        for identity, check in comparison.items():
            need(check.get('matched_physical_scale') is True and check.get('matched_effective_resolution') is True,
                 'unmatched comparison geometry/resolution')
            need(check.get('metrics') and check.get('topology') and check.get('visual_reviewed') is True,
                 'metrics, topology and visual inspection are all required')
            asset(check.get('comparison_image'))
            if phase == 'after':
                need(check.get('morphology_pass') is True, 'reference fidelity failed: ' + identity)
        if phase == 'after':
            novelty = proof.get('seed_transformation_checks', {}).get(family, {})
            need(novelty.get('passed') is True and novelty.get('method') and novelty.get('measurements')
                 and novelty.get('cross_region_repetition_checked') is True,
                 'missing measured exact-copy/repetition and transformation checks')
    return bound

def earth_reference_reuse(folder, before, after):
    record = json.loads((Path(folder)/'COMPLETE.json').read_text(encoding='utf-8-sig'))
    params = record.get('parameters', {})
    if params.get('earth_before') != before or params.get('earth_after') != after:
        raise ValueError('EARTH REFERENCE HOLD: missing or changed completed comparison binding; historical outputs need explicit requalification')
'''

def render():
    here = Path(__file__).resolve().parents[1]
    parents = {
        's13_complete_v5.py': 'e19c4cdf19380f775873504a173a18f029661b1b35fa9fb99b6a5b31d929e996',
        'c1_s12_medium_chain_v42.py': '0c8765e7836a6633b84abc80dda17ba020abf0849d8ad59476a9af40886e8297'}
    for name, sha in parents.items():
        assert hashlib.sha256((here/name).read_bytes()).hexdigest() == sha, name
    complete = (here/'s13_complete_v5.py').read_text(encoding='utf8') + EXTENSION
    body = (here/'c1_s12_medium_chain_v42.py').read_text(encoding='utf8')
    def replace(old, new):
        nonlocal body
        assert body.count(old) == 1, old[:100]
        body = body.replace(old, new, 1)
    replace('import s13_complete_v5 as COMPLETE', 'import s13_complete_v6 as COMPLETE')
    replace('    ap.add_argument("--dry",', '    ap.add_argument("--earth-reference-contract", help="Required pre/post Earth evidence for ALL affected terrain families")\n    ap.add_argument("--dry",')
    replace('        inputs, code = _signatures(name, s, part, cmd, needs)', '        inputs, code = _signatures(name, s, part, cmd, needs)\n        earth_before = COMPLETE.earth_reference_evidence(a.earth_reference_contract, name, "before", cmd, input_hashes=inputs, project=PV.PROJECT)')
    replace('        if out_dir.exists():\n            ok, reasons = COMPLETE.stage_reusable', '        if out_dir.exists():\n            existing_outputs, _ = _outputs_from_provenance(out_dir, cmd)\n            earth_after = COMPLETE.earth_reference_evidence(a.earth_reference_contract, name, "after", cmd,\n                {str(out_dir/k):v for k,v in existing_outputs.items()})\n            COMPLETE.earth_reference_reuse(out_dir, earth_before, earth_after)\n            ok, reasons = COMPLETE.stage_reusable')
    replace('        COMPLETE.write_complete(out_dir, generation_id=', '        if COMPLETE.earth_reference_evidence(a.earth_reference_contract, name, "before", cmd) != earth_before:\n            raise SystemExit("EARTH REFERENCE HOLD: pre-comparison evidence changed during shaping")\n        earth_after = COMPLETE.earth_reference_evidence(a.earth_reference_contract, name, "after", cmd,\n            {str(out_dir/k):v for k,v in outputs.items()})\n        COMPLETE.write_complete(out_dir, generation_id=')
    replace('parameters={"command": cmd}, seeds=seeds,', 'parameters={"command": cmd, "earth_before": earth_before, "earth_after": earth_after}, seeds=seeds,')
    replace("    bundle.mkdir()", "    if not cfg.get('earth_reference_contract'):\n        raise SystemExit('EARTH REFERENCE HOLD: all shaping families need pre/post evidence')\n    bundle.mkdir()")
    replace("        if name in cfg.get('reuse_stages',[]):", "        earth_before = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'], name, 'before', cmd)\n        if name in cfg.get('reuse_stages',[]):")
    replace("            print(f'== REUSED VERIFIED {name}',flush=True)", "            old_outputs, _ = _outputs_from_provenance(out,cmd)\n            earth_before = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'before',cmd, input_hashes=rec['input_hashes'],project=PV.PROJECT)\n            earth_after = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'after',cmd,\n                {str(out/k):v for k,v in old_outputs.items()})\n            COMPLETE.earth_reference_reuse(out,earth_before,earth_after)\n            print(f'== REUSED VERIFIED {name}',flush=True)")
    replace("        COMPLETE.write_complete(out,generation_id=", "        if COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'before',cmd) != earth_before:\n            raise SystemExit('EARTH REFERENCE HOLD: pre-comparison evidence changed during shaping')\n        earth_after = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'after',cmd,\n            {str(out/k):v for k,v in outputs.items()})\n        COMPLETE.write_complete(out,generation_id=")
    replace("parameters={'command':cmd},seeds=seeds,", "parameters={'command':cmd,'earth_before':earth_before,'earth_after':earth_after},seeds=seeds,")
    replace("        inputs[PV.rel(profile_path)]=PV.sha256(profile_path)", "        inputs[PV.rel(profile_path)]=PV.sha256(profile_path)\n        earth_before = COMPLETE.earth_reference_evidence(cfg['earth_reference_contract'],name,'before',cmd,input_hashes=inputs,project=PV.PROJECT)")
    # Comments at the sections that bind/run each shaping family; this list is
    # explanatory, never an exemption list. Unknown stage/family evidence fails.
    comments = {
        '_stage_c_native_signatures': 'SOURCE/BED, HILLS, PLATEAUS, ISLANDS and every other source family',
        '_stage_c_signatures': 'UPLIFT, ISLAND, VOLCANIC and other source landforms',
        '_stage_d_signatures': 'MOUNTAIN, RIDGE, VALLEY and all erosion/glacial landforms',
        '_seam_signatures': 'JOINS, ESCARPMENTS and all transition landforms',
        '_glacial_signatures': 'GLACIAL, FJORD, LAKE and associated valley families',
        '_plains_signatures': 'PLAINS, RIVERS, FLOODPLAINS, DELTAS and all downstream families',
        '_postplains_signatures': 'INTERIORS, RIVERS, VALLEYS, COASTS, ISLANDS and other downstream families'}
    for fn, label in comments.items():
        old = 'def ' + fn + '('
        note = '# ' + label + ': start AND stop with 6–12 high-fidelity Earth DEM/\n# scientific-image references PER affected SUBCLASS. Transformed seeds, not copies.\n# Universal rule: unlisted/future families are equally covered; no generic fallback.\n'
        replace(old, note + old)
    return [('s13_complete_v6.py', complete), ('c1_s12_medium_chain_v43.py', body)]


def main():
    here = Path(__file__).resolve().parents[1]
    for name, content in render():
        ast.parse(content)
        target = here/name
        assert not target.exists(), target
        with target.open('x', encoding='utf8', newline='\n') as f:
            f.write(content); f.flush(); os.fsync(f.fileno())

if __name__ == '__main__': main()
