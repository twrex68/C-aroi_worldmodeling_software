"""Register D-111 on the exact review footprints and the established inland route."""
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OBL = ROOT/'ChatGPT/world_model/obligations'
SOURCE = HERE/'RULING.md'
REGISTRY = OBL/'REGISTRY.json'
LOCATORS = HERE.parent/'xr27/lookup_r1/out/PATCH_LOCATORS.json'
sys.path.insert(0,str(ROOT/'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry

TERRAIN = {
    (16,25):'lone mountain', (19,58):'lone mountain/hill country', (19,59):'lone mountain/hill country',
    (19,63):'hill country', (22,53):'hill country', (35,55):'southern edge of the Riftlands turning to plains',
    (35,65):'hill country', (43,32):'lone mountain/hill country',
}
NAV_IDS = ('OBL-D111-PROPULSION','OBL-D111-CARGO-PASSING','OBL-D111-CONNECTOR-HIERARCHY')


def register():
    doc = json.loads(REGISTRY.read_bytes())
    rows = {r['obligation_id']:r for r in doc['obligations']}
    quotes = [(i,s[2:]) for i,s in enumerate(SOURCE.read_text(encoding='utf-8').splitlines(),1) if s.startswith('> ')]
    assert len(quotes) == 9
    def put(oid,quote,place,decision,values,locator,scope,assets):
        rows[oid] = dict(obligation_id=oid,source_id='D-111',date='2026-11-27',sheets=['lp'],
            place=place,decision=decision,values=values,source_file=SOURCE.relative_to(ROOT).as_posix(),
            source_line=quote[0],author_verbatim=quote[1],status='CURRENT',status_reason=scope,amended_by=None,
            carrier='STAGED_CONTROL',carrier_evidence=scope,locator=locator,named_artifacts=assets,cited_in_governing=[])
    patches = json.loads(LOCATORS.read_bytes())['patches']
    assert sum(p['cells'] for p in patches) == 21591 and {tuple(p['block']) for p in patches} == TERRAIN.keys()
    for patch,quote in zip(patches,quotes[:8],strict=True):
        y,x = patch['block']
        address = f'{y}/{x}'
        assert quote[1].split()[0] == address
        terrain = TERRAIN[y,x]
        put(f'OBL-D111-PATCH-{y}-{x}',quote,f"{patch['instance']} reviewed patch {address}",
            f'Build the reviewed ground as {terrain}.',[terrain,f"{patch['cells']} native dry cells"],
            dict(type='bboxes',yxyx_list=patch['boxes'],note=f'Exact native residual mask of {address} from individual review.'),
            'Specific ruling supersedes the individual review proposal on this exact footprint. Adjoining ruled features retain their own controls.',
            [LOCATORS.relative_to(ROOT).as_posix()])
    # Keep the legacy route search geometry; its explicit falls site is outside the inland journey.
    old = rows['OBL-D109-POWERED-NAVIGATION']['locator']
    assert [s['type'] for s in old['locators']] == ['any_of','courses_json','partition_lake','bbox']
    corridor = dict(type='any_of',locators=old['locators'][:3],note='Inland lake and channel search area. Existing broad course buffers only locate the system.')
    quote=quotes[8]
    put(NAV_IDS[0],quote,'Wuran, Osul, Carrand and Saral inland route',
        'A ship with Illiriac engines equivalent in power-to-weight ratio to the 35-foot cabin cruiser can travel against the current.',
        ['35 ft cabin-cruiser propulsion reference','two-way powered passage'],corridor,
        'Confirms the D-110 reference for propulsion and adds the Illiriac power-to-weight equivalence. The D-109 inland itinerary and sea-falls exception continue.',
        ['ChatGPT/world_model/evidence/pc27/REFERENCE_BOAT.json'])
    put(NAV_IDS[1],quote,'Wuran, Osul, Carrand and Saral inland waterways',
        'Multiple cargo-laden ships up to 80 feet long and 30 feet wide can readily pass each other on the inland waterways.',
        ['80 ft length (24.384 m)','30 ft beam (9.144 m)','loaded with cargo','passing in both directions'],corridor,
        'Adds cargo capacity beyond the reference cruiser. The earlier single-cruiser lane was an engineering example and cannot implement the passing requirement.',
        ['ChatGPT/world_model/evidence/pc27/nav_r1/out/NAVIGATION.json'])
    put(NAV_IDS[2],quote,'Saral–Carrand and Osul–Wuran–Carrand connectors',
        'The Saral–Carrand connector is the narrowest and exceeds one kilometre at its narrowest. The system linking Osul, Wuran and Carrand is much wider and deeper.',
        ['Saral–Carrand minimum water width > 1 km','northern connectors much wider and deeper'],corridor,
        'Adds comparative geometry. The approved Saral width range of 1.6 to 6 km and broad-reach depth limits remain the more specific controls.',
        rows['OBL-saral-width-amendment-approval-v1']['named_artifacts'])
    doc['obligations']=list(rows.values())
    write_registry(doc)
    stored={r['obligation_id']:r for r in json.loads(REGISTRY.read_bytes())['obligations'] if r['source_id']=='D-111'}
    with (OBL/'REGISTRY.csv').open(encoding='utf-8',newline='') as f:
        projected={r['obligation_id']:r for r in csv.DictReader(f) if r['source_id']=='D-111'}
    assert stored.keys()==projected.keys() and len(stored)==11
    for key,row in stored.items():
        assert (row['source_line'],row['author_verbatim']) in quotes
        assert all(projected[key][k]==str(row[k]) for k in ('source_file','source_line','decision','status'))


if __name__ == '__main__':
    register()
