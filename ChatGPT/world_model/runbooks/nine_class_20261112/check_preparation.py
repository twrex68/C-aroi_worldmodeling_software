"""Readback checks for the prepared documentation, decisions and advisory receipts.

No terrain generation, descriptor extraction, download or image rendering.
"""
from pathlib import Path
import argparse, hashlib, json, re, struct, traceback

ROOT = Path(__file__).resolve().parents[4]
PACKAGE = Path(__file__).resolve().parent

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

parser = argparse.ArgumentParser()
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
args.out.mkdir(exist_ok=False)
try:
    bank_ids = ['D02-front', 'D02-hinterland', 'D05', 'D06', 'D07', 'D08',
                'D11', 'D13', 'D16', 'D17-mouth', 'D17-lake']
    policy = read(PACKAGE / 'PRODUCTION_POLICY_DRAFT.json')
    assert policy['status'] == 'NON_EXECUTABLE_DRAFT'
    assert policy['reference_bank_policy']['t6_scope'] == bank_ids
    assert policy['reference_bank_policy']['t6_min_qualified_examples'] == 5
    assert not policy['reference_bank_policy']['t6_waives_area_or_quality']
    assert policy['land_spacing_m'] == 50
    assert policy['marine']['coastal_and_shelf_spacing_m'] == 250
    assert policy['marine']['deep_basin_spacing_m'] == 1000
    assert policy['resources']['production_fraction'] == .6
    assert not policy['readiness']['production_authorized']
    cards = (PACKAGE / 'BANK_TASKS.md').read_text(encoding='utf-8')
    assert re.findall(r'^## ([^:]+):', cards, re.M) == bank_ids
    sources = {'AUTHOR_MASTER_PROMPT_SOURCE.md': 'ba12abe0-ed5a-4b97-b29f-6c52759e9e84',
               'AUTHOR_HANDOFF_SOURCE.md': 'daab8af1-c087-4caf-9c30-e4ab3c752884'}
    for name, attachment in sources.items():
        original = Path.home() / '.codex' / 'attachments' / attachment / 'Pasted text.txt'
        assert digest(PACKAGE / name) == digest(original), name
    checked_links = []
    for path in PACKAGE.glob('*.md'):
        text = path.read_text(encoding='utf-8-sig')
        assert '\u2014' not in text, path.name
        for target in re.findall(r'\]\(([^)]+)\)', text):
            if '://' in target or target.startswith('#'):
                continue
            assert (path.parent / target.strip('<>')).is_file(), (path.name, target)
            checked_links.append([path.name, target])
    advisory = ROOT / 'consulting - claude/d3_20261112'
    results = sorted((advisory / 'receipts').glob('*_owner.result.json'))
    assert len(results) == 8
    owners = []
    for path in results:
        value = read(path)
        assert value['accounting']['active_processes'] == 0
        assert Path(value['start_record']).is_file()
        owners.append(dict(path=path.relative_to(ROOT).as_posix(), sha256=digest(path),
                           seconds=value['elapsed_seconds'], state=value['state'],
                           exit_code=value['exit_code']))
    assert sum(owner['exit_code'] != 0 for owner in owners) == 3
    renders = []
    for path in sorted((advisory / 'runs').glob('plates_*_out/*.png')):
        with path.open('rb') as stream:
            header = stream.read(24)
        assert header[:8] == b'\x89PNG\r\n\x1a\n'
        width, height = struct.unpack('>II', header[16:24])
        renders.append(dict(path=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                            sha256=digest(path), width=width, height=height))
    assert len(renders) == 53
    assert sum('plates_r5_out/' in item['path'] for item in renders) == 13
    facts = advisory / 'runs/facts_r4_out/FACTS.json'
    plates = read(advisory / 'runs/plates_r5_out/PLATES.json')
    assert plates['facts_sha256'] == digest(facts)
    fact_data = read(facts)
    assert fact_data['classes']['D09']['bank_bound_instances'] == ['LP-E024']
    retained = read(ROOT / 'ChatGPT/world_model/evidence/LP_R04_20261025/lp5012/candidate_r1/out/REPORT.json')
    for relative, expected in retained['profile']['code'].items():
        assert digest(ROOT / relative) == expected, relative
    report = dict(passed=True, bank_ids=bank_ids, package_links_checked=checked_links,
                  package_files=[dict(path=p.relative_to(ROOT).as_posix(), sha256=digest(p))
                                 for p in sorted(PACKAGE.iterdir()) if p.is_file()],
                  advisory_owners=owners, advisory_owned_seconds=sum(x['seconds'] for x in owners),
                  advisory_pre_owner_seconds=1, advisory_renders=renders,
                  advisory_requested_final_layouts=13, advisory_extra_layouts=40,
                  facts_sha256=digest(facts), source_prompts_exact=True,
                  runtime_manifest_sha256=digest(ROOT / policy['existing_manifest']),
                  prior_candidate_code_bindings_unchanged=True,
                  roster_work_executed=False, new_layouts=0, terrain_attempts=0)
    (args.out / 'CHECK.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({key: report[key] for key in ('passed', 'advisory_owned_seconds',
          'advisory_pre_owner_seconds', 'advisory_extra_layouts', 'new_layouts')}))
except BaseException:
    (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
