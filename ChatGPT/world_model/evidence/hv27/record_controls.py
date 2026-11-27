"""Project the two D-109 author passages into the current binding profile and registry."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OBL = ROOT / 'ChatGPT/world_model/obligations'
PROFILES = ROOT / 'ChatGPT/world_model/profiles'
PROFILE = PROFILES / 'lp_d109_water_and_high_plains_v1.json'
GEO = PROFILES / 'lp_geology_controls_v1.json'
RULING = HERE / 'RULING.md'
BED = PROFILES / 'carrand_named_lake_beds_approval_v1.json'
OLD = 'OBL-carrand-middle-elevation-approval-v1'
LEVELS_FT = {'osul': 2800, 'wuran': 2870, 'carrand': 3000, 'saral': 4200}
sys.path.insert(0, str(ROOT / 'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry


def read(p):
    return json.loads(p.read_bytes())


def save(p, doc):
    data = (json.dumps(doc, ensure_ascii=False, indent=2)+'\n').encode()
    if p.exists() and b'\r\n' in p.read_bytes():
        data = data.replace(b'\n', b'\r\n')
    p.write_bytes(data)


def rel(p):
    return p.relative_to(ROOT).as_posix()


def sha(p):
    return sha256(p.read_bytes()).hexdigest()


def lake_id(name):
    return 'OBL-D109-SHORE-' + name.upper()


def profile():
    doc = read(BED)
    beds = {entry['lake']:entry for entry in doc['accepted_lakes']}
    levels = {}
    for name, ft in LEVELS_FT.items():
        m = round(ft * .3048, 3)
        bed = beds[name]
        levels[name] = dict(shoreline_ft=ft, design_surface_m=m, required_plain_mean_m=round(m+35,3),
            obligation_id=lake_id(name), mean_depth_m=round(bed['mean_depth_m'], 6),
            maximum_depth_m=bed['maximum_depth_m'], design_bed_minimum_m=round(m-bed['maximum_depth_m'],3),
            area_km2=bed['area_km2'], volume_km3=bed['volume_km3'], bed_payload=bed['payload'])
    return dict(schema='lp-d109-water-and-high-plains-v1', authority='D-109',
        datum='planet_mean_sea_level', conversion_m_per_international_foot=.3048,
        rounded_targets=True, fixed_pool_within_each_lake=True, shore_plain_mean_above_water_m=35,
        source=dict(path=rel(RULING),sha256=sha(RULING)), lakes=levels,
        approved_relative_beds=dict(path=rel(BED),sha256=sha(BED),
            usage='Preserve signed footprint and relative depths. Subtract depth from this body’s D-109 water level.'),
        navigation=dict(obligation_id='OBL-D109-POWERED-NAVIGATION', propulsion='powered boat',
            itinerary=['wuran','osul','carrand','saral'], both_directions=True,
            boat_barrier='sea_facing_falls', barrier_transfer='airship',
            route_semantics='Passage through the established connected system; itinerary does not imply hydraulic flow direction or a direct channel between each pair.',
            required_proof='A continuous wet route in each direction with sufficient depth, clearance and manageable current and gradients. Vessel and operating limits are unquantified.',
            hydraulic_validation=False),
        orange_high_plains=dict(obligation_id='OBL-D109-SARAL-HIGH-PLAINS', layer='high_plains',
            near_saral_reference_m=4800.0, regional_mean_uniform=False,
            transition='As the orange terrain recedes from the uplifted sea bed, including southward, blend to the normal average elevation of the adjoining terrain class.',
            reference_scope='Regional high plains near Saral. The water surface and the 35 m shore-ring mean are separate controls.',
            fade_width_km=None, interpolation_law=None))


def apply(reg, heights):
    rows = {r['obligation_id']:r for r in reg['obligations']}
    quotes = [(n,line[2:]) for n,line in enumerate(RULING.read_text(encoding='utf-8').splitlines(),1) if line.startswith('> ')]
    if len(quotes) != 2:
        raise ValueError('The two unchanged author passages are required')
    def add(oid, place, decision, values, locator, quote=0, test=None):
        line,text = quotes[quote]
        row = dict(obligation_id=oid, source_id='D-109', date='2026-11-27', sheets=['lp'], place=place,
            source_file=rel(RULING),source_line=line,author_verbatim=text,
            decision=decision, values=values, locator=locator, status='CURRENT',status_reason='27 November author direction.',
            amended_by=None,carrier='STAGED_CONTROL',carrier_evidence='Current D-109 production controls. Verify the constructed surface and reaches.',
            named_artifacts=[rel(PROFILE)],cited_in_governing=[])
        if test:
            row['ruling_test'] = test
        rows[oid]=row

    def retire(oid, new):
        rows[oid].update(status='SUPERSEDED',status_reason='D-109 replaces the October lake-stage selection and its derived guide datum.',amended_by=new)

    union = dict(type='any_of',locators=[rows[OLD+'-'+name]['locator'] for name in heights['lakes']])
    add('OBL-D109-SHORELINES','Four individual LP shorelines',
        'Use four distinct level pools at the author’s shoreline targets. Preserve the local mean shore-ring rule and the approved relative bed depths. Osul is the northernmost named lake and Wuran the second northernmost.',
        [f'{n.title()}: {v["shoreline_ft"]} ft = {v["design_surface_m"]} m' for n,v in heights['lakes'].items()],union)
    retire(OLD,'OBL-D109-SHORELINES')
    for name, lake in heights['lakes'].items():
        target = lake['design_surface_m']
        oid = lake['obligation_id']
        add(oid, name.title(), f'{name.title()} has its own level inland water surface. Use the D-109 rounded target above planet mean sea level with the R12 local shore-ring mean.',
            [f'{lake["shoreline_ft"]} feet = {target} m above mean sea level',
             f'required local ring mean {lake["required_plain_mean_m"]} m'],
            rows[OLD+'-'+name]['locator'], test=dict(kind='water_level',body_id=name,level_m=target))
        retire(OLD+'-'+name,oid)
    course = rows['OBL-saral-connection-approval-v1']['locator']
    north = rows['OBL-carrand-broad-flow-approval-v1']['locator']
    falls = rows['OBL-carrand-falls-geography-approval-v1']['locator']
    add('OBL-D109-POWERED-NAVIGATION','Connected inland route, Wuran–Osul–Carrand–Saral and the sea falls',
        'Provide powered-boat passage Wuran to Osul to Carrand to Saral and back through the connected waters. Only the falls into the sea require transfer to airships. Keep the established broad flow topology. Verify the physical route and both travel directions.',
        ['two-way powered navigation on all three inland itinerary legs','sole boat barrier: falls into the sea'],
        dict(type='any_of',locators=[union,course,north,falls],note='Search footprint for the four approved lakes, northern connected water, established Saral reaches and separate sea-facing falls site.'))
    orange = rows['OBL-D107-HIGH-PLAINS']
    add('OBL-D109-SARAL-HIGH-PLAINS','Orange high plains near Saral and their outward transition',
        'Start around 4,800 metres on the orange high plains near Saral. As distance from the uplifted sea bed increases, including southward, blend into normal neighbouring foothills, canyonlands, hinterlands, river valleys, lowland plains, coastal and mountain terrain.',
        ['near-Saral orange upland reference approximately 4,800 m','outward taper to normal adjoining terrain'],orange['locator'],quote=1)
    orange['decision'] = ('The orange 30% fill marks high plains surrounding the uplifted sea bed, including its western arm around Saral. '
        'D-109 supplies the near-Saral elevation and the outward transition.')
    orange['amended_by']='OBL-D109-SARAL-HIGH-PLAINS'
    rule = rows['OBL-R12-2']
    rule['decision']=rule['decision'].split(' The four named LP lakes')[0]+' The four named LP lakes use the D-109 stages and resulting local plain-ring means.'
    shape = rows['OBL-carrand-named-lake-beds-approval-v1']
    shape['values']=[f'{name.title()}: mean depth {lake["mean_depth_m"]} m, maximum {lake["maximum_depth_m"]} m, area {lake["area_km2"]} km2, volume {lake["volume_km3"]} km3, rebased bed minimum {lake["design_bed_minimum_m"]} m' for name,lake in heights['lakes'].items()]
    shape['carrier_evidence']='Retain approved bed shape, relative depth, area and volume. The signed payload absolute heights use the October datum; derive current bed as D-109 surface minus approved depth.'
    osul = rows['OBL-carrand-osul-shore-approval-v1']
    osul['values']=[x for x in osul['values'] if 'surface' not in x and 'plain mean' not in x]
    osul['carrier_evidence']='Retain the accepted shore widths and varying local approach grade. Anchor to D-109 Osul water and the plain-ring mean.'
    basins=rows['OBL-carrand-intermediate-basins-approval-v1']
    basins['values']=[f'{v[:2]} {v.split("), ",1)[1]}' if ' design surface' in v else v for v in basins['values']]
    basins['carrier_evidence']='October absolute stage guides are attached to the superseded middle-family endpoints. Reconcile intermediate grades with D-109 stages, broad flow order, preserved depth families and bidirectional navigation.'
    head = rows['OBL-saral-head-land-approval-v1']
    head['values']=[x for x in head['values'] if not x.startswith(('head water level','dry land range','mainward section highest land'))]
    head['carrier_evidence']='Preserve approved relative head rims, terrace, land joins and taper. The archived absolute elevations used the older guide and must be checked against the refitted local water datum.'
    reg['obligations']=list(rows.values())


def update(draft=False):
    heights=profile()
    dest=HERE/'draft' if draft else PROFILES
    dest.mkdir(exist_ok=True)
    active=dest/PROFILE.name
    save(active,heights)
    geo=read(GEO)
    lake_info=geo['named_lakes']
    lake_info.update(profile=rel(PROFILE), sha256=sha(active),source_ids=['OBL-LAKE-COUNTRY-2026-11-25','OBL-D109-SHORELINES','OBL-R12-2'],
        scope='Use the four rounded D-109 water levels and their separate R12 mean shore rings. Lake-country surface treatment extends about 125 miles from the four shores.')
    geo['layers']['high_plains'].update(near_saral_reference_m=4800.0, transition=heights['orange_high_plains']['transition'],
        source_ids=['OBL-D109-SARAL-HIGH-PLAINS','OBL-R23-2'],scope='D-109 controls the regional orange upland near Saral and grades outward to adjoining classes. Keep fixed lake and shore-ring datums distinct.')
    save(dest/GEO.name,geo)
    reg=read(OBL/'REGISTRY.json')
    apply(reg,heights)
    if draft:
        ids = [r['obligation_id'] for r in reg['obligations'] if r['obligation_id'].startswith('OBL-D109-')]
        print('Prepared D-109 rules:', ', '.join(ids))
    else:
        write_registry(reg)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--draft',action='store_true')
    update(p.parse_args().draft)
