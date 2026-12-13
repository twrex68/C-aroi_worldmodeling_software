"""D-107 artwork sampled at native LP pixel centres, independently of search boxes."""
from pathlib import Path

import numpy as np

from .contracts import ContractError
from . import lp_mega_rivers
from .safe_io import file_identity, load_json, resolve_asset


MODEL = Path(__file__).resolve().parent
MAP = MODEL / 'obligations/records/lp_geology_20261127'
CONTROLS = MODEL / 'profiles/lp_geology_controls_v1.json'
UPLIFT, HIGH_PLAINS, RIFT, FJORD = 1, 2, 4, 8
LAYERS = {'uplifted_seabed': UPLIFT, 'high_plains': HIGH_PLAINS,
          'rift_seabed': RIFT, 'fjord_country': FJORD}
OVERLAP = 'fjord_uplift_overlap'
NATIVE_SHAPE = (7572, 8192)
MAP_DIGESTS = {
    'author_map.png': 'd3c30c81fea38bb5f8680b04de1f55b628a57919f67030e555a212b3c51702f3',
    'source_masks.json': '4721ef8f02af71e97fba96c1536108a4c0e07c9e6d541db4fd3de3ac9682c7f0',
    'registration.json': 'b39fc2fab9318cbd50ec3161ef10922c1fa0c3428f2867031f6da8d8bf922f35',
}


def checked_sha(path, expected):
    digest = file_identity(path)['sha256']
    if digest != expected:
        raise ContractError('Changed LP terrain control: ' + str(path))
    return digest


def source_mask(rows, shape):
    mask = np.zeros(shape, bool)
    previous = -1
    for y, spans in rows:
        if not previous < y < shape[0] or not spans:
            raise ContractError('Invalid LP map row')
        previous = y
        end = 0
        for left, right in spans:
            if not end <= left < right <= shape[1]:
                raise ContractError('Invalid LP map span')
            mask[y, left:right] = True
            end = right
    return mask


class LPGeologyMap:
    def __init__(self, artwork, inverse, provenance, controls):
        self.artwork = artwork
        self.inverse = inverse
        self.provenance = provenance
        self.controls = controls

    @classmethod
    def load(cls):
        for name, expected in MAP_DIGESTS.items():
            checked_sha(MAP / name, expected)
        masks = load_json(MAP / 'source_masks.json')
        fit = load_json(MAP / 'registration.json')
        controls = load_json(CONTROLS)
        shape = (masks['height'], masks['width'])
        if (set(masks['layers']) != set(LAYERS) | {OVERLAP}
                or set(controls['layers']) != set(masks['layers']) or controls['map_authority'] != 'D-107'
                or fit['native_size_wh'] != list(reversed(NATIVE_SHAPE))
                or fit['source_size_wh'] != list(reversed(shape))
                or masks['source_sha256'] != MAP_DIGESTS['author_map.png']
                or fit['source_sha256'] != masks['source_sha256']):
            raise ContractError('Inconsistent LP map, controls or registration')
        artwork = np.zeros(shape, np.uint8)
        for layer, bit in LAYERS.items():
            artwork[source_mask(masks['layers'][layer], shape)] |= bit
        joint = source_mask(masks['layers'][OVERLAP], shape)
        if not np.array_equal(joint, artwork == (UPLIFT | FJORD)):
            raise ContractError('LP map lost the joint northern substrate and surface')
        if not np.isin(artwork, (0, UPLIFT, HIGH_PLAINS, RIFT, FJORD, UPLIFT | FJORD)).all():
            raise ContractError('Unexpected overlap of LP artwork classes')
        affine = np.vstack((fit['screenshot_center_to_native_center_xy'], [0., 0., 1.]))
        root = MODEL.parents[1]
        floor = controls['layers']['rift_seabed']['floor_source']
        lakes = controls['named_lakes']
        sources = {rel:checked_sha(resolve_asset(root,rel),expected) for rel,expected in (
            (floor['path'], floor['sha256']), (lakes['profile'], lakes['sha256']))}
        hydro = load_json(resolve_asset(root, lakes['profile']))
        for binding in (hydro['source'], hydro['approved_relative_beds']):
            rel = binding['path']
            sources[rel] = checked_sha(resolve_asset(root, rel), binding['sha256'])
        orange = controls['layers']['high_plains']
        orange_target = hydro['orange_high_plains']
        if (hydro['schema'] != 'lp-d109-water-and-high-plains-v1'
                or hydro['authority'] != 'D-109' or hydro['datum'] != controls['vertical_datum']
                or set(hydro['lakes']) != {'osul', 'wuran', 'carrand', 'saral'}
                or any(orange[k] != orange_target[k] for k in ('near_saral_reference_m', 'transition'))):
            raise ContractError('Inconsistent D-109 lake or high-plains controls')
        lakes['lakes'] = hydro['lakes']
        lakes['shore_plain_mean_above_water_m'] = hydro['shore_plain_mean_above_water_m']
        navigation_ref = controls['navigation_profile']
        nav_path = resolve_asset(root,navigation_ref['path'])
        sources[navigation_ref['path']] = checked_sha(nav_path,navigation_ref['sha256'])
        navigation = load_json(nav_path)
        if navigation['schema'] != 'lp-inland-navigation-v1' or navigation['authority'] != 'D-111':
            raise ContractError('Inconsistent LP inland navigation controls')
        for binding in (navigation['source'],navigation['propulsion_reference']['particulars'],
                        navigation['connector_hierarchy']['saral_specific_control']):
            sources[binding['path']] = checked_sha(resolve_asset(root,binding['path']),binding['sha256'])
        controls['navigation'] = {**hydro['navigation'], **navigation}
        controls['mega_rivers'] = lp_mega_rivers.REFERENCE
        orange.update(orange_target)
        provenance = dict(map_authority='D-107', **MAP_DIGESTS,
                          height_controls_sha256=file_identity(CONTROLS)['sha256'],
                          height_controls=CONTROLS.relative_to(root).as_posix(),
                          numeric_control_sources=sources,
                          locator_margin_native_px=fit['locator_margin_native_px'])
        artwork.setflags(write=False)
        return cls(artwork, np.linalg.inv(affine), provenance, controls)

    def _sample_with_coverage(self, native_y, native_x):
        y, x = np.asarray(native_y), np.asarray(native_x)
        if any(v.dtype.kind not in 'fiu' or not np.isfinite(v).all()
               or (v < -.5).any() or (v >= size - .5).any() for v, size in zip((y,x), NATIVE_SHAPE)):
            raise ContractError('LP native pixel centres must lie on the registered sheet')
        a = self.inverse
        # D-107 is a pan/zoom; keeping the axes separate avoids materialising
        # two full coordinate grids when a caller binds a strip of the sheet.
        if a[0, 1] == a[1, 0] == 0:
            sx, sy = a[0, 0]*x+a[0, 2], a[1, 1]*y+a[1, 2]
        else:
            sx = a[0, 0]*x + a[0, 1]*y + a[0, 2]
            sy = a[1, 0]*x + a[1, 1]*y + a[1, 2]
        ix = np.floor(sx + .5).astype(np.intp)
        iy = np.floor(sy + .5).astype(np.intp)
        h, w = self.artwork.shape
        covered = (iy >= 0) & (iy < h) & (ix >= 0) & (ix < w)
        bits = self.artwork[iy.clip(0, h-1), ix.clip(0, w-1)]
        return np.where(covered, bits, np.uint8(0)), covered

    def sample(self, native_y, native_x):
        """Return the unpadded authored flags. Unpainted/out-of-view samples have zero flags."""
        return self._sample_with_coverage(native_y, native_x)[0]

    def bind(self, native_y, native_x, *, land, rift_floor=None, fjord_district=None):
        """Use the D-107 substrate and D-110 detailed dry rift/fjord outlines.

        Disagreement is measured only where both sources cover the land cell.
        A missing fine control leaves the painted feature unbound.
        """
        source, covered = self._sample_with_coverage(native_y, native_x)
        land = np.asarray(land)
        if land.dtype != bool or land.shape != source.shape:
            raise ContractError('Native land mask must match the sampled coordinates')
        dry = np.where(land, source, np.uint8(0))
        bound = dry & np.uint8(UPLIFT | HIGH_PLAINS)
        held = np.zeros_like(dry)
        disagreement = np.zeros_like(dry)
        for bit, finer in ((RIFT, rift_floor), (FJORD, fjord_district)):
            depicted = (dry & bit) != 0
            if finer is None:
                held |= np.where(depicted, np.uint8(bit), np.uint8(0))
                continue
            finer = np.asarray(finer)
            if finer.dtype != bool or finer.shape != dry.shape:
                raise ContractError('Native feature outline must match the sampled coordinates')
            bound |= np.where(land & finer, np.uint8(bit), np.uint8(0))
            disagreement |= np.where(covered & land & (depicted != finer), np.uint8(bit), np.uint8(0))
        return dict(source_bits=source, bound_bits=bound, held_bits=held,
                    disagreement_bits=disagreement, covered=covered)


def legacy_frame_layers(frame, root=None):
    """Find current authored bindings anywhere in the approved legacy height footprint."""
    from cearoi_native_geom_v1 import NativeTransform
    from .lp_district_window import native_controls
    from .lp_level_plain_bindings import AcceptedPlains
    from .lp_plain_blends import PlainBlends
    from .lp_ruled_terrain import FORM_NAMES, RuledTerrainPatches
    from .obligations import declared

    route = 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
    path = MODEL.parents[1]/route
    checked_sha(path,'c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d')
    native = NativeTransform.from_json(path)
    origin = np.array(native.latlon(0,0))
    transform = np.column_stack((np.array(native.latlon(0,1))-origin, np.array(native.latlon(1,0))-origin))
    north, west = frame['lat_n'], frame['lon_w']
    south, east = north-frame['H']*frame['dlat_deg'], west+frame['W']*frame['dlon_deg']
    centre = (west+east)/2
    wrap = 360*round((origin[1]-centre)/360)
    corners = np.array([[ns, ew+wrap] for ns in (north,south) for ew in (west,east)])
    native_xy = np.linalg.solve(transform,(corners-origin).T)
    x,y = np.floor(native_xy+.5).astype(int)
    y0,x0 = max(0,int(y.min())), max(0,int(x.min()))
    y1,x1 = min(NATIVE_SHAPE[0], int(y.max())+1), min(NATIVE_SHAPE[1], int(x.max())+1)
    if y0 >= y1 or x0 >= x1:
        return []
    box = [y0,x0,y1,x1]
    level = AcceptedPlains()
    may_have_level = any(row['ordinary_cells'] for row in level.intersect(box))
    if not may_have_level and not legacy_box_may_have_bindings(box):
        return []
    data = Path(root) if root is not None else MODEL.parents[1]
    declared.require_inside('lp',box,root=data)
    atlas = LPGeologyMap.load()
    blends = PlainBlends.load(MODEL.parents[1],atlas.controls['adjoining_plain_blends'])
    groups = ['adjoining plain blend'] if next(blends.intersect(box),None) is not None else []
    patches = RuledTerrainPatches.load(MODEL.parents[1],atlas.controls['ruled_terrain_patches'])
    present = {code for code,_,_ in patches.intersect(box)}
    groups.extend(FORM_NAMES[str(code)] for code in sorted(present))
    fields,_ = native_controls(data,box,atlas.controls['named_lakes']['lakes'])
    assigned = atlas.bind(np.arange(y0,y1)[:,None],np.arange(x0,x1)[None,:],land=fields['land'],
                          rift_floor=fields['rift_floor'],fjord_district=fields['fjord_district'])
    bits = int(np.bitwise_or.reduce(assigned['bound_bits'],axis=None,initial=np.uint8(0)))
    groups.extend(name for name,bit in LAYERS.items() if bits & bit)
    if may_have_level and level.window(box)[0]['accepted_level_plain'].any():
        groups.append('accepted D-115 level plain')
    return groups


def legacy_box_may_have_bindings(box):
    """Use the checked dry-cell counts to skip native I/O for entirely unbound blocks."""
    table = MODEL/'evidence/bd27/blocks_r1/out/BLOCK_BINDINGS.json'
    checked_sha(table,'cb7357fdccf97689d9e9df5eae0ba1ed3d29167b7e35616224e7216cd9979d29')
    doc = load_json(table)
    width = doc['block_width']
    column = {key:i for i,key in enumerate(doc['columns'])}
    top,left,bottom,right = box
    blend_blocks = {(r['block_y'],r['block_x']) for r in doc['residual_high_plain_blocks'] if r['unresolved_cells']}
    review = MODEL/'evidence/pc27/steep_r1/out/STEEP_REVIEW.json'
    checked_sha(review,'5680b3c13bb8778b976f27ad4cb58c79236587918e2f5fbf56021b013f204cdb')
    patch_blocks = {(r['block_y'],r['block_x']) for r in load_json(review)['blocks'] if r['remaining_plain_cells']}
    for row in doc['rows']:
        by,bx = row[column['block_y']],row[column['block_x']]
        if not (top//width <= by <= (bottom-1)//width and left//width <= bx <= (right-1)//width):
            continue
        if ((by,bx) in blend_blocks or (by,bx) in patch_blocks or row[column['fine_fjord_cells']] or row[column['fine_rift_cells']]
                or any(word & (UPLIFT|HIGH_PLAINS) and n for word,n in row[column['source_geology']])):
            return True
    return False
