"""Restore R102-1 and index checked native outlet candidates under their existing author rulings."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
MODEL=HERE.parents[1]
ROOT=MODEL.parents[1]
OLD=HERE.parent/'mr27'
REG=MODEL/'obligations/REGISTRY.json'
RULE=ROOT/'AUTHOR_RULINGS_2026-09-26_R102.md'
KINDS='v3_new_world/modeling/intermediates/rf1/rough_region_bindings_20260926_v2/rough_region_bindings_all_v2.json'
ROUGH='v3_new_world/modeling/intermediates/rf1/uplift_field_20260927_v2_lp/lp_uplift_field.npz'
SEARCH=HERE.parent/'bc27/bind_r1/out/CANDIDATE_LOCATORS.json'
BAY=HERE.parent/'bc27/bay_r1/out/BAY.json'
HILLS=HERE.parent/'bc27/rough_r2/out/ROUGH.json'
sys.path.insert(0,str(ROOT/'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry


def load(file):
    return json.loads(file.read_bytes().decode('utf-8-sig'))


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def save(file, doc):
    file.write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')


def register(data):
    published=load(OLD/'BINDING_INPUTS.json')
    geog_source=data/KINDS
    assert digest(geog_source)=='2d668ff53fef0ccab553a349e5886226b662684d3985785e90756b587ec90b25'
    binding=load(geog_source)
    rules=RULE.read_text(encoding='utf-8').splitlines()
    words='ADQ117 through 123, option a'
    line,= [i for i,s in enumerate(rules,1) if s == '> *"'+words+'"*']
    doc=load(REG)
    rows={r['obligation_id']:r for r in doc['obligations']}
    key='OBL-R102-1'
    assert digest(REG)==published['registry_sha256'] or key in rows, 'Reconcile new registry revision first'
    row=dict(obligation_id=key, source_id='R102-1', date='2026-09-26',
        sheets=sorted({r['sheet'] for r in binding['regions'].values()}),
        place='Bound rough-country regions, including the LP-2 raised ridge and hill country',
        decision='Use the regional lone-and-hill summit envelope averaged over region support at 60 km. Apply the signed mean and peak fractions by terrain kind to the regional height above the plain.',
        values=['60 km smoothing support']+[f"{k}: mean {v['mean_frac']}, peak {v['peak_frac']}" for k,v in binding['kinds'].items()],
        source_file=RULE.relative_to(ROOT).as_posix(),source_line=line,author_verbatim=words,
        status='CURRENT',status_reason='R102-1 resolved ADQ-117 and superseded local summit halos in bound regions. More specific landform and fjord controls remain in force.',
        amended_by=None,carrier='STANDING_RULE',
        carrier_evidence='Signed regional fractions and LP membership. Rebuilt regional summit and plain heights are required for production. The P11 hill-country trial binds this rule directly.',
        locator=dict(type='npz_mask',path=ROUGH,key='region_id',note='Positive LP rough-region ID. Other sheets use their own region bindings.'),
        named_artifacts=[KINDS,ROUGH,'ChatGPT/world_model/lp_rough_valley.py'],cited_in_governing=['ADQ-117'])
    if key in rows:
        assert rows[key]==row
    rows[key]=row
    for ident,case in load(SEARCH)['corridors'].items():
        target=rows[ident]
        origin=target['locator']
        assert origin['type']=='any_of' and target['routing']['corridor_status']=='unresolved'
        locator=case['locator']
        if locator not in origin['locators']:
            origin['locators'].append(locator)
        path=SEARCH.relative_to(ROOT).as_posix()
        if path not in target['named_artifacts']:
            target['named_artifacts'].append(path)
        target['routing']['checked_native_candidate']=dict(path=path,sha256=digest(SEARCH),cells=case['native_cells'],
            meaning='Lookup footprint of verified native engineering candidate; fixed elements are the authored basin, direction and receiver.')
    bay=load(BAY)
    target=rows['OBL-R127-1-P7']
    assert bay['verified_connected_to_south'] and bay['ruling_status']=='author_confirmed_R128'
    assert target['routing']['legs'][0]['ledger_point_yx']==bay['nearest_native_ocean_yx']
    ref=BAY.relative_to(ROOT).as_posix()
    target['routing']['confirmed_bay']=dict(path=ref,sha256=digest(BAY),
        description=bay['plate_reading'],native_shore_yx=bay['nearest_native_ocean_yx'])
    if ref not in target['named_artifacts']:
        target['named_artifacts'].append(ref)
    cases=load(HILLS)['cases']
    assert len(cases)==2 and all(c['range_hits']==c['mountain_interior_hits']==c['unintended_sinks']==0 for c in cases)
    target=rows['OBL-R127-1-P11']
    ref=HILLS.relative_to(ROOT).as_posix()
    target['routing']['rough_valley_trials']=dict(path=ref,sha256=digest(HILLS),region='LP-2',
        inlet_yx=cases[0]['shore_yx'],scope='Engineered regional summit brackets. Final relief follows rebuilt summit support.')
    if ref not in target['named_artifacts']:
        target['named_artifacts'].append(ref)
    doc['obligations']=list(rows.values())
    write_registry(doc)
    carry=load(OLD/'CARRY_OVER_LP.json')
    carry.update(registry_sha256=digest(REG),prior_inventory_sha256=digest(OLD/'CARRY_OVER_LP.json'),
                 prior_rows_retained=len(carry['rows']))
    assets={k:v for k,v in published['files'].items()}
    for source in (RULE,SEARCH,BAY,HILLS,MODEL/'lp_rough_valley.py',HERE.parent/'bc27/final_r1/out/READBACK.json'):
        assets[source.relative_to(ROOT).as_posix()]=digest(source)
    save(HERE/'CARRY_OVER_LP.json',carry)
    assets[(HERE/'CARRY_OVER_LP.json').relative_to(ROOT).as_posix()]=digest(HERE/'CARRY_OVER_LP.json')
    manifest=dict(published,registry_sha256=digest(REG),prior_manifest_sha256=digest(OLD/'BINDING_INPUTS.json'),
        files=assets,standing_rules_restored=[key],physical_native_candidates=['P12','P14'],external_source={KINDS:digest(geog_source)})
    save(HERE/'BINDING_INPUTS.json',manifest)
    dec=load(HERE.parent/'bc27/OBLIGATIONS.json')
    dec.update(binding_inputs_sha256=digest(HERE/'BINDING_INPUTS.json'),scope='Read back R102-1 and the candidate P12/P14 physical route footprints.')
    for item in dec['accept']:
        required=item['reason'].split(' Existing control: ')[-1]
        item['reason']='Read back existing geographic requirements and two bounded corridor candidates under the current registry. Existing control: '+required
    save(HERE/'OBLIGATIONS.json',dec)
    with REG.with_suffix('.csv').open(encoding='utf-8',newline='') as f:
        projected={r['obligation_id']:r for r in csv.DictReader(f)}
    assert rows.keys()==projected.keys()
    assert projected[key]['decision']==row['decision'] and projected[key]['source_line']==str(line)
    assert load(REG)['obligations'][-1]['obligation_id']==key


if __name__=='__main__':
    register(Path(sys.argv[1]).resolve())
