"""Reconcile approved roster rows without treating names as acquired samples.
REUSE CHECK: the author-approved Markdown rosters are the authoritative inputs;
this is an index for acquisition, not a new taxonomy or qualification producer.
"""
from pathlib import Path
import hashlib, json, re

ROOT = Path(__file__).resolve().parents[4]
DOC = ROOT / 'ChatGPT/world_model'
OUT = DOC / 'evidence/LP_R04_20261025/district_inventory_20261110/out'
OUT.mkdir(); OUT.with_name('work').mkdir()
FILES = {
    'PLAINS_A2_LOWLAND': 'A2', 'PLAINS_A3_DRY_HIGHLAND': 'A3',
    'PLAINS_A4_WET_COASTAL': 'A4', 'PLAINS_A5_MOUNTAIN_PLAINS': 'A5',
    'FJORD_E1_DEEP_FJORD': 'E1', 'FJORD_E2_LOW_FJARD': 'E2',
    'FJORD_E3_BACKLAND_UPLANDS': 'E3',
    'MOUNTAIN_ALPINE_GLACIATED_MASSIFS': 'M-ALP-GM',
    'MOUNTAIN_ALPINE_VALLEY': 'M-ALP-MV',
    'MOUNTAIN_ALPINE_UPLANDS': 'M-ALP-UP',
    **{'ISLANDS_' + k: None for k in ['HUGE', 'LARGE', 'MEDIUM', 'SMALL']}}
rows, inputs = [], []

def parse(path, initial_bank, supplement=False):
    text = path.read_text(encoding='utf-8-sig')
    assert 'APPROVED by the author' in text
    inputs.append(dict(path=str(path.relative_to(ROOT)), sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    bank, headers = initial_bank, None
    for line_no, line in enumerate(text.splitlines(), 1):
        match = re.match(r'## Bank ([a-z]+-[TMP])', line)
        if match: bank = match[1]
        if not line.startswith('|'): continue
        cells = [s.strip() for s in line.strip('|').split('|')]
        if 'id' in cells and 'centre (approx)' in cells:
            headers = cells; continue
        if headers is None or len(cells) != len(headers): continue
        row = dict(zip(headers, cells))
        ident = row.get('id', '')
        if not re.fullmatch('[a-z][a-z0-9_]+', ident): continue
        centre = re.fullmatch(r'([0-9.]+) ([NS]) ([0-9.]+) ([EW])', row['centre (approx)'])
        assert centre, (path.name, line_no, row)
        lat, ns, lon, ew = centre.groups()
        if supplement:
            category = row.get('Category', row.get('Bank'))
            bank = 'M-ALP-UP' if category == 'Alpine uplands' else category.split()[0]
            row['provider / lineage'] = 'GSI' if ident == 'kiso_uplands' else ('HMA8 / EARTHDEM' if ident == 'nagqu_basin' else 'EARTHDEM')
        assert bank
        width = row.get('half-width', row.get('window'))
        half_km = float(re.search(r'[0-9.]+', width).group()) if width else None
        rows.append(dict(id=ident, bank=bank, centre_latlon=[float(lat)*(-1 if ns=='S' else 1), float(lon)*(-1 if ew=='W' else 1)],
            approved_half_km=half_km, footprint_rule=width or ('whole island plus 30 percent context' if bank.startswith('small-') else '30-50 km fine window plus island organization record'),
            provider=row['provider / lineage'], roster_row=row, source=path.name, line=line_no,
            status='ROSTER_ONLY_NOT_ACQUIRED', supplement=supplement))

for prefix, bank in FILES.items(): parse(DOC / (prefix + '_SOURCE_ROSTER_2026-11-09.md'), bank)
parse(DOC/'DSM_GAP_FILL_SUPPLEMENT_2026-11-09.md', None, True)
assert len({(r['bank'],r['id']) for r in rows}) == len(rows)
banks = {bank: [r['id'] for r in rows if r['bank']==bank] for bank in sorted({r['bank'] for r in rows})}
assert len(banks)==22
assert all(7<=len(v)<=15 for v in banks.values()), {k:len(v) for k,v in banks.items()}
record = dict(schema='approved-district-acquisition-inventory-v1', author_instruction_verbatim='keep through this until you have samples for all the requisite defined districts then stop with a list of questions that need answered to continue',
    current_confirmed_banks=23, additional_banks=banks, rows=rows, inputs=inputs,
    existing_A1_confirmation='ChatGPT/world_model/evidence/LP_R04_20261025/qualification_confirmation_20261110/APPROVAL.json',
    limits=dict(memory_bytes=32*2**30,cpu_count=4,min_free_bytes=64*2**30),
    status='INVENTORY_ONLY_NO_NEW_SAMPLES', layouts=0, terrain_attempts=0,
    exclusions=['No proposed mountain pairing, continental volcanic, marine or other unconfirmed category is promoted.',
                'No footprint move, restricted-source bypass, 30 m fine texture, unapproved DSM weighting or terrain generation.',
                'The existing LP-E024 excluded footprints remain excluded. Other approved category footprints are tracked separately.'])
(OUT/'INVENTORY.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(dict(additional_rows=len(rows), banks={k:len(v) for k,v in banks.items()}, providers=sorted({r['provider'].split()[0] for r in rows})),indent=2))
