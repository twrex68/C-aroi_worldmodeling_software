"""D-107 artwork sampled at native LP pixel centres, independently of search boxes."""
from pathlib import Path

import numpy as np

from .contracts import ContractError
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
        controls['navigation'] = hydro['navigation']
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
        """Retain the original map and qualify land assignments with finer native controls.

        Missing or differing feature outlines hold that feature at the queried
        sample. At a northern disagreement the independently ruled substrate
        survives. Water never receives land relief.
        """
        source, covered = self._sample_with_coverage(native_y, native_x)
        land = np.asarray(land)
        if land.dtype != bool or land.shape != source.shape:
            raise ContractError('Native land mask must match the sampled coordinates')
        dry = np.where(land, source, np.uint8(0))
        bound = dry & np.uint8(UPLIFT | HIGH_PLAINS)
        held = np.zeros_like(dry)
        for bit, finer in ((RIFT, rift_floor), (FJORD, fjord_district)):
            depicted = (dry & bit) != 0
            if finer is None:
                held |= np.where(depicted, np.uint8(bit), np.uint8(0))
                continue
            finer = np.asarray(finer)
            if finer.dtype != bool or finer.shape != dry.shape:
                raise ContractError('Native feature outline must match the sampled coordinates')
            bound |= np.where(finer & depicted, np.uint8(bit), np.uint8(0))
            held |= np.where(covered & land & (depicted != finer), np.uint8(bit), np.uint8(0))
        return dict(source_bits=source, bound_bits=bound, held_bits=held, covered=covered)


def legacy_frame_layers(frame):
    """Check the complete footprint of a validated legacy LP height profile against D-107.

    LP's native registration and screenshot are both north-up. The four frame
    corners bound the source pixels exactly; even a small interior feature is
    detected. Include shared border pixels conservatively at a map edge.
    """
    from cearoi_native_geom_v1 import NativeTransform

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
    atlas = LPGeologyMap.load()
    source_xy = atlas.inverse @ np.vstack((native_xy,np.ones(4)))
    x, y = np.floor(source_xy[:2] + .5).astype(int)
    h,w = atlas.artwork.shape
    region = atlas.artwork[max(0,y.min()):max(0,min(h,y.max()+1)),
                           max(0,x.min()):max(0,min(w,x.max()+1))]
    combined = int(np.bitwise_or.reduce(region, axis=None, initial=np.uint8(0)))
    return [name for name,bit in LAYERS.items() if combined & bit]
