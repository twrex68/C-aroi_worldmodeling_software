"""Register D-107's authored regional layers and rebuild the current LP carry-over list."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
OBL = HERE.parents[1]
ROOT = OBL.parents[2]
PRIOR = ROOT / 'ChatGPT/terrain_registry_review_20261126/CARRY_OVER_LP.json'
sys.path.insert(0, str(ROOT / 'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry

LAYERS = {
    'uplifted_seabed': ('Uplifted sea bed', 'Yellow 30% fill on the author map identifies the uplifted sea bed. Follow the drawn extent across district boundaries toward Wuran and Osul. The varied 3,000 to 5,000 foot base in the earlier ruling applies in its specified inter-range country.'),
    'high_plains': ('Surrounding high plains', 'Orange 30% fill identifies the high plains surrounding the uplifted sea bed. Keep this regional belt distinct when binding LP terrain, including its western arm around Saral. No separate elevation for the belt is specified here.'),
    'rift_seabed': ('Trapped rift sea bed', 'Yellow diagonal hatching identifies the trapped, depressed sea bed inside the eastern rift. Retain the R78-2 detailed floor outline, the distinct rim, and the R80 drainage, aquifer and pass controls.'),
    'fjord_country': ('Northern fjord country', 'Red diagonal hatching identifies the northern fjord country, including the northern islands marked on the drawing. Use the detailed R122 district, R94 upland profile and R125 transition in their ruled scopes.'),
    'fjord_uplift_overlap': ('Wuran and Osul fjord overlap', 'Retain both fjord country and uplifted sea bed on the slight northern overlap drawn near Wuran and Osul. The fjord surface can overlie the uplifted substrate. The independent four-lake shore rule and named water stages still apply.'),
}
PREFIX = 'OBL-D107-'
MAP_HASH = 'd3c30c81fea38bb5f8680b04de1f55b628a57919f67030e555a212b3c51702f3'


def read(p):
    return json.loads(p.read_bytes())


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def boxes(rows, width, height, affine, guard):
    """Cover all marked source pixels; four-row bands limit registry size without cutting edges."""
    mask = np.zeros((height, width), dtype=bool)
    previous = -1
    for y, spans in rows:
        if not previous < y < height or not spans:
            raise ValueError('Invalid source row')
        previous = y
        end = 0
        for left, right in spans:
            if not end <= left < right <= width:
                raise ValueError('Invalid source interval')
            mask[y, left:right] = True
            end = right
    result = []
    for top in range(0, height, 4):
        bottom = min(top + 4, height)
        columns = mask[top:bottom].any(axis=0)
        edges = np.flatnonzero(np.diff(np.r_[False, columns, False]))
        for left, right in edges.reshape(-1, 2):
            corners = np.array([[x - .5, y - .5, 1] for x in (left, right) for y in (top, bottom)])
            native = corners @ affine.T
            x0, y0 = np.floor(native.min(axis=0) - guard).astype(int)
            x1, y1 = np.ceil(native.max(axis=0) + guard).astype(int) + 1
            box = [max(0, y0), max(0, x0), min(7572, y1), min(8192, x1)]
            if box[0] < box[2] and box[1] < box[3]:
                result.append(list(map(int, box)))
    if not result:
        raise ValueError('Map layer has no LP footprint')
    return dict(type='bboxes', yxyx_list=result,
                note='Conservative place lookup from four-row bands of the authored screenshot, expanded by the measured registration allowance. Consult the original marks and existing finer controls at edges and shores.')


def main():
    image, source, masks, fit = [HERE / f for f in ('author_map.png', 'RULING.md', 'source_masks.json', 'registration.json')]
    layers = read(masks)
    registration = read(fit)
    if (digest(image) != MAP_HASH or layers['source_sha256'] != MAP_HASH or registration['source_sha256'] != MAP_HASH
            or set(layers['layers']) != set(LAYERS) or registration['source_size_wh'] != [layers['width'], layers['height']]):
        raise ValueError('Source artwork or regional map layers differ from D-107')
    affine = np.asarray(registration['screenshot_center_to_native_center_xy'], dtype=float)
    guard = registration['locator_margin_native_px']
    if affine.shape != (2, 3) or not np.isfinite(affine).all() or not np.isfinite(guard) or guard <= 0:
        raise ValueError('A verified coordinate fit and positive search margin are required')
    lines = source.read_text(encoding='utf-8').splitlines()
    quote_at, = [i for i, text in enumerate(lines) if text.startswith('> ')]
    quote = lines[quote_at][2:]
    regfile = OBL / 'REGISTRY.json'
    doc = read(regfile)
    rows = {r['obligation_id']: r for r in doc['obligations']}
    front = rows['OBL-FRONT-SEAFLOOR-2026-11-25']
    front['locator']['note'] = 'LP-8 locates the confirmed collision-front context. The drawn regional geology is indexed separately under D-107.'
    old = rows['OBL-E021-2026-11-25']
    old['decision'] = old['decision'].split(' LP-E021 lies mostly')[0].split(' D-107')[0] + ' D-107 supplies the northern extent and surrounding high plains on the author map.'
    old['amended_by'] = 'D-107 (regional extent)'
    sourcepath = source.relative_to(ROOT).as_posix()
    files = [p.relative_to(ROOT).as_posix() for p in (image, masks, fit)]
    for key, (name, decision) in LAYERS.items():
        oid = PREFIX + key.upper().replace('_', '-')
        locator = boxes(layers['layers'][key], layers['width'], layers['height'], affine, guard)
        rows[oid] = dict(obligation_id=oid, source_id='D-107 / ' + key, date='2026-11-27',
            sheets=['lp'], place=name, decision=decision, values=[name], author_verbatim=quote,
            source_file=sourcepath, source_line=quote_at + 1, status='CURRENT',
            status_reason='Specific map ruling in response to the D-106 geographic proposal.',
            amended_by=None, carrier='STAGED_CONTROL',
            carrier_evidence='Author artwork and registered search footprint are retained. Production must bind and verify the mapped relationship.',
            locator=locator, lookup_aliases=[name], named_artifacts=files, cited_in_governing=[],
            map_layer=key, map_source_sha256=MAP_HASH,
            mask_record_sha256=digest(masks), registration_sha256=digest(fit))
    doc['meta']['last_source_review'] = '2026-11-27'
    doc['obligations'] = list(rows.values())
    write_registry(doc)

    carry = read(PRIOR)
    existing = {r['obligation_id'] for r in carry['rows']}
    for item in carry['rows']:
        if item['obligation_id'] == old['obligation_id']:
            item['proposed_output_test'] = ('Compare the E021 substrate and high plains to the D-107 map. '
                'Check geographic variety and the ruled base in the specified inter-range country.')
        if item['obligation_id'] == front['obligation_id']:
            item['proposed_output_test'] = ('Check the west fronts of LP-R04 and LP-R05 and west hinterland of LP-R03. '
                'Use the D-107 map for the regional substrate and verify the 3,000 to 5,000 foot base '
                'with R23 variance in the confirmed inter-range plain.')
    for key, (place, _) in LAYERS.items():
        oid = PREFIX + key.upper().replace('_', '-')
        row = rows[oid]
        step = 'S6 Fjord district operator' if key == 'fjord_country' else 'S3 Bindings: boundaries and classes'
        carry['rows'].append(dict(obligation_id=oid, place=place, date=row['date'], carrier=row['carrier'],
            source_file=sourcepath, source_line=row['source_line'], has_locator=True, registry_test=None, step=step,
            proposed_output_test='Verify the ' + place.lower() + ' against the D-107 source layer in the built terrain.'))
    eligible = {k for k, row in rows.items() if row['status'] == 'CURRENT' and 'lp' in row['sheets']
                and row['carrier'] in {'STAGED_CONTROL', 'RULING_ONLY', 'NOT_CARRIED', 'DESIGN_PAYLOAD', 'HYDROLOGY_LAYER'}}
    if {r['obligation_id'] for r in carry['rows']} != eligible:
        raise ValueError('The current LP carry-over differs from the prior inventory and five D-107 rows')
    carry['rows'].sort(key=lambda row: row['obligation_id'])
    carry.update(registry_sha256=digest(regfile), prior_inventory_sha256=digest(PRIOR),
                 prior_rows_retained=len(existing), uncarried_lp_rows=len(eligible))
    (HERE / 'CARRY_OVER_LP.json').write_bytes((json.dumps(carry, indent=2, ensure_ascii=False) + '\n').encode())


if __name__ == '__main__':
    main()
