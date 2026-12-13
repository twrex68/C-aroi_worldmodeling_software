"""Pin the relevant source rulings to the two read-only D-106 cartographic workers."""
import argparse
import hashlib
import json
from pathlib import Path

from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REGISTRY = ROOT / 'ChatGPT/world_model/obligations/REGISTRY.json'
BOX = [900, 1600, 4400, 5200]
AUTHORITY = 'D-106, 26 November 2026, author requests one northern LP-E021 boundary proposal for review'

# Each entry describes how the named obligations are handled by this particular map.
# A new intersection needs an explicit disposition before this declaration can be built.
GROUPS = [
    ('R33-1', 'Keep the selected cold lake-district blocks and their half-area glacial ruling in their own extent. The proposed substrate line does not assign surface ice.'),
    ('R108-3 R123-3', 'Retain the authored island memberships, including the Fain reassignment and the Farhold extent. The proposed line is drawn on continental district land.'),
    ('R123-2', 'Keep the scoped lake and island ruling attached to its named geography. The existing lake-bed outlines locate shores on the plate and receive no stage or bed change.'),
    ('E021-2026-11-25', 'Clip the proposed boundary to the actual district footprint. Carry the conditional southern interpretation and mark the northern reach as a proposal.'),
    ('FRONT-SEAFLOOR-2026-11-25', 'Use the named bounding ranges and the approved 3,000 to 5,000 foot base to interpret the southern reference area. The map assigns no elevation.'),
    ('LAKE-COUNTRY-2026-11-25', 'Display the independent near-shore lake-country rule against the four registered water bodies wherever it overlaps the candidate substrate.'),
    ('R89-1 R89-1c AUTHOR-DECISION-QUEUE-2026-10-25-west-front-hinterland', 'Locate both sides of the inter-range country from the R03, R04 and R05 footprints. Preserve the ruled front directions when reading which side faces the plain.'),
    ('R43-1', 'Carry the collision polarity and relict tectonic boundary as context. A candidate substrate edge makes no change to the plate boundary or bed.'),
    ('R89-1b R90-4a', 'Use the Shieldwall as northern context with the named, confirmed range identity. Its WNW front remains a separate feature.'),
    ('R126-1', 'Retain the authored continent split. The drawn substrate boundary is within the LP district and makes no assignment of a continent.'),
    ('R100-2-LP-1 R100-2-LP-5 R100-2-LP-6 R101-1-LP-1 R101-1-LP-3 R101-1-LP-5 R101-1-LP-6 R101-1-LP-7 R103-2 R103-3', 'Carry the existing named rough-country class and tilt in the review record. The only proposed line is the substrate limit inside E021. These regional surface forms can coexist with substrate.'),
    ('R101-1-LP-8', 'Use the mapped LP-8 region as a geographic witness for the ruled southern inter-range country. Its extent does not set the northern answer by itself.'),
    ('R94-1 R103-1 R121-6 R122-1 R125-1 R142-1-2', 'Retain the confirmed fjord district extent, extension and upland profile as independent controls. This land-unit review draws no fjord district boundary or upland elevation.'),
    ('R135-2 R135-3 R137-2', 'Retain the drawn fjord trunks, corrections and coast connections in the source packet. A boundary line classifies substrate only and creates no watercourse.'),
    ('R80-1 R80-2 R80-3', 'The Riftlands divide, aquifer windows and rim falls remain located by their own controls. This review leaves hydrologic and relief fields untouched.'),
    ('AUTHOR-DECISION-QUEUE-2026-10-24-no-enclosed-basin R104-4', 'Carry the specific basin decisions. The map uses registered land and water classes and imposes no outlet, sink or floor change.'),
    ('R127-1-Lishan R127-1-Palantine R128-1-Lishan', 'Carry the basin routing ledger as a separate constraint. The substrate line is drawn without locating a valley, assigning a divide or choosing a new receiving body.'),
    ('R127-1-L1 R128-1-L2 R128-1-L3 R128-1-L4 R127-1-L5 R127-1-L6 R127-1-L7 R127-1-P1 R127-1-P2 R127-1-P4 R127-1-P7 R127-1-P13', 'Keep this basin disposition and its recorded receiver or exemption. Candidate substrate alone makes no claim about the physical course or hydrologic closure.'),
    ('R138-1-1 R138-1-2 R139-1-1 R139-1-2 R139-1-3 carrand-falls-fronts-approval-v1 carrand-falls-geography-approval-v1', 'Pin the approved falls site, step geometry and drop. This map uses the shoreline as context without generating, relocating or testing the falls.'),
    ('R138-1-4', 'Keep the red-circle minimum raise as a separate height constraint. The plateau substrate line does not replace the authored raise extent.'),
    ('carrand-middle-elevation-approval-v1 carrand-middle-elevation-approval-v1-carrand carrand-middle-elevation-approval-v1-wuran carrand-middle-elevation-approval-v1-osul carrand-middle-elevation-approval-v1-saral', 'Use the individual lake identities and retain their approved water stages. This thematic map uses horizontal extent and never builds or fits a water surface.'),
    ('carrand-named-lake-beds-approval-v1', 'Load the four approved sparse footprints and their native origins for the shore context. The approved depth fields receive no edits.'),
    ('carrand-break-islands-approval-v1 carrand-osul-shore-approval-v1', 'Retain the shore, island and relief controls. Only the existing geography outlines enter the review basemap.'),
    ('carrand-estuary-bed-approval-v1 carrand-estuary-transition-approval-v1 carrand-broad-flow-approval-v1 carrand-intermediate-basins-approval-v1 carrand-channel-bed-selection-v1', 'Carry the existing estuary, lake and reach design in the source packet. The candidate edge has no operation on channels, flow orders, shelves or beds.'),
    ('saral-bank-join-approval-v1 saral-head-land-approval-v1 saral-headwater-approval-v1 saral-connection-approval-v1 saral-main-bank-direction-v1 saral-tributary-sections-approval-v1 saral-width-amendment-approval-v1 saral-width-depth-direction-v3', 'Keep the Saral channel and bank design with its existing dimensions and attachments. Use the approved lake shore as context for this land-unit review without drawing any new channel geometry.'),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, data):
    (HERE / name).write_bytes((json.dumps(data, ensure_ascii=False, indent=1) + '\n').encode())


def build(data_root):
    reg = Registry(str(data_root))
    result = reg.check({'bbox': BOX})
    blockers = set(result['blocking'])
    actions = {'OBL-' + oid: why for ids, why in GROUPS for oid in ids.split()}
    if missing := blockers - actions.keys():
        raise ValueError('A cartographic disposition is needed for: ' + ', '.join(sorted(missing)))
    rows = {r['obligation_id']: r for r in reg.rows}
    inputs, accept = [], []
    for hit in result['hits']:
        oid = hit['obligation_id']
        row = rows[oid]
        item = dict(obligation_id=oid, decision=row['decision'], carrier=row['carrier'], values=row['values'],
                    source_file=row['source_file'], source_line=row['source_line'],
                    source_sha256=digest(ROOT / row['source_file']), footprint_share=hit['share_of_region'])
        if oid in blockers:
            item['cartographic_disposition'] = actions[oid]
            accept.append(dict(obligation_id=oid, reason=actions[oid], authority=AUTHORITY))
        inputs.append(item)
    manifest = dict(sheet='lp', bbox=BOX, authority=AUTHORITY, registry_sha256=digest(REGISTRY), inputs=inputs,
                    unlocated=result['untested_ids'], unresolved_corridors=result['unresolved_route_corridors'],
                    scope='Read-only maps of current registered geography for review. No terrain acceptance or generation.')
    save('REVIEW_INPUTS.json', manifest)
    save('OBLIGATIONS.json', dict(regions=[dict(sheet='lp', bbox=BOX)], accept=accept,
                                  review_inputs_sha256=digest(HERE / 'REVIEW_INPUTS.json')))
    print(f"{len(inputs)} applicable rows, {len(accept)} cartographic dispositions")


def verify_inputs():
    record = declared.record()
    path = HERE / 'REVIEW_INPUTS.json'
    identity = digest(path)
    packet = json.loads(path.read_bytes())
    if (identity != record['declaration']['review_inputs_sha256'] or packet['registry_sha256'] != record['registry_sha256']
            or record['regions'] != [dict(sheet='lp', bbox=BOX)] or packet['bbox'] != BOX):
        raise ValueError('Cartographic input packet differs from its authorized gate receipt')
    sources = {(row['source_file'], row['source_sha256']) for row in packet['inputs']}
    if any(digest(ROOT / path) != expected for path, expected in sources):
        raise ValueError('A cartographic source changed after the review inputs were selected')
    return identity


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data-root', type=Path, required=True)
    build(parser.parse_args().data_root)
