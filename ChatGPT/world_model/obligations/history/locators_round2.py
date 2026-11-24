"""Second binding round (23 November): locators taken from saved rasters and ledgers. Imported by build_registry."""

RF1 = 'v3_new_world/modeling/intermediates/rf1/'
PART = RF1 + 'partition_20260924_v17d_lp/lp_partition.npz'
UPL = RF1 + 'uplift_field_20260927_v2_lp/lp_uplift_field.npz'
RNG = RF1 + 'ranges_20260918_v3/lp_ranges.npz'
DEP = RF1 + 'basin_inventory2_20261004_w1_lp/lp_depression_labels.npz'
CONT = RF1 + 'continent_ids_20261004_v1/lp_continent_ids.npy'
EV = 'ChatGPT/world_model/evidence/'
# Key order of the bindings file; checked against each region's centroid on the raster.
REGION_ID = {'LP-1': 1, 'LP-3': 2, 'LP-4': 3, 'LP-5': 4, 'LP-6': 5, 'LP-2': 6, 'LP-7': 7, 'LP-8': 8}
RIFT = dict(type='partition_class', path=PART, classes=[10], note='Riftlands class')


def region(*names):
    return dict(type='npz_label', path=UPL, key='region_id', values=[REGION_ID[n] for n in names],
                note='rough-country region raster built from the R101 bindings: ' + ', '.join(names))


def rng(*ids):
    return dict(type='npz_label', path=RNG, key='range_id', values=list(ids),
                note="range raster from the author's circles; range_id k is read as LP-R with that number (assumed, not confirmed)")


def basins(*ids):
    return dict(type='npz_label', path=DEP, key='labels', values=list(ids),
                note='closed-basin labels named in the R127 and R128 routing ledger')


def box(y0, x0, y1, x1, note):
    return dict(type='bbox', yxyx=[y0, x0, y1, x1], note=note)


SARAL = dict(type='courses_json', path=EV + 'saral_connection_design_v3.work/SARAL_CONNECTION_PLANFORM_v3.json',
             buffer_px=6, note='approved Saral to Carrand planform v3, 78 courses, buffered about 13 km')
ESTUARY = dict(type='points_npz', path=EV + 'carrand_estuary_review_v3.work/CARRAND_ESTUARY_PROPOSAL_v3.npz',
               key='guide_native_yx', buffer_px=6, note='approved estuary guide line north of the falls')
LISHAN = basins(918, 228, 253, 7525, 9439, 1971, 1901)
PALANTINE = basins(7515, 5693, 2075, 4670, 332, 2823, 4538, 1313, 11543, 1398, 260, 4592, 2400, 4451)
MINITH = box(7350, 3300, 7572, 3700, 'approximate: Minith lies on the southern edge of the LP sheet')

LOCATORS2 = {
    'R100-2-LP-1': region('LP-1'), 'R101-1-LP-1': region('LP-1'), 'R100-2-LP-2': region('LP-2'), 'R101-1-LP-2': region('LP-2'),
    'R101-1-LP-3': region('LP-3'), 'R100-2-LP-4': region('LP-4'), 'R101-1-LP-4': region('LP-4'),
    'R100-2-LP-5': region('LP-5'), 'R101-1-LP-5': region('LP-5'), 'R100-2-LP-6': region('LP-6'), 'R101-1-LP-6': region('LP-6'),
    'R101-1-LP-7': region('LP-7'), 'R101-1-LP-8': region('LP-8'), 'R103-2': region('LP-8', 'LP-1'),
    'R103-3': region('LP-3', 'LP-2', 'LP-5', 'LP-8'),
    'R126-1': dict(type='label_boundary', path=CONT, buffer_px=20, note='where Lishan (1) meets Palantine (2), buffered about 45 km'),
    'R127-1.Lishan': LISHAN, 'R128-1.Lishan': LISHAN, 'R127-1.Palantine': PALANTINE,
    'R89-1b': rng(1), 'R90-4a': rng(1), 'R89-1c': rng(3), 'R89-1': rng(4, 5),
    'AUTHOR_DECISION_QUEUE-2026-10-25-west-front-hinterland': rng(4),
    'R35-4': dict(type='instance', ids=['LP-E008'], note='district instance'),
    'R43-1': dict(type='instance', ids=['LP-E008'], note='the collision front instance stands in for the boundary CB-01'),
    'R31-1a': dict(type='instance', ids=['LP-E038'], note='the instance carrying the author-confirmed glacial lake note'),
    'R31-A4-1': dict(type='instance', ids=['LP-E002', 'LP-E008', 'LP-E052'], note='the three instances noted as the long interior system'),
    'R31-A4-2': dict(type='instance', ids=['LP-E067', 'LP-E068'], note='the two basin-and-range instances'),
    'R101-3a': dict(type='bboxes', yxyx_list=[[5442, 695, 5702, 963], [5378, 7798, 5811, 8120], [5683, 1955, 6021, 2321],
                                              [6478, 7400, 6694, 7608]], note='Odar Set, Grand Fain, Sana Ger, Murtal (island inventory v3 boxes)'),
    'R114-6': box(7559, 6686, 7572, 6741, 'LP-ISL-141'), 'R44-2': box(5219, 7863, 5277, 7913, 'LP-ISL-097'),
    'R100-5': dict(type='npz_mask', path=RNG, key='lone_mnt', note='every drawn lone mountain'),
    'R9-1': RIFT, 'R85-2-ADQ-72': RIFT,
    'R15-10': dict(type='partition_class', path=PART, classes=[3], note='drawn channels'),
    'R12-1': dict(type='partition_class', path=PART, classes=[2], note='every lake body'),
    'R8-1': box(0, 0, 2176, 8192, 'LP north of 55 degrees north'),
    'R104-4': dict(type='bboxes', yxyx_list=[[3982, 3506, 4062, 3586], [3658, 3950, 3738, 4030], [3386, 4187, 3466, 4267]],
                   note='three accepted intermountain valleys, 80 pixel boxes on the stated points'),
    'AUTHOR_DECISION_QUEUE-2026-10-24-no-enclosed-basin': box(1634, 4432, 1714, 4512, 'lone at 61.15N 72.34E, 80 pixel box'),
    'R15-3': MINITH, 'R42-1': MINITH,
    'R16-5': box(4855, 2747, 7514, 4790, 'Angrathan Peninsula box converted from the world frame'),
    'saral-connection-approval-v1': SARAL, 'saral-main-bank-direction-v1': SARAL, 'saral-tributary-sections-approval-v1': SARAL,
    'saral-width-amendment-approval-v1': SARAL, 'saral-width-depth-direction-v3': SARAL, 'saral-bank-join-approval-v1': SARAL,
    'saral-head-land-approval-v1': SARAL, 'saral-headwater-approval-v1': SARAL,
    'carrand-estuary-bed-approval-v1': ESTUARY, 'carrand-estuary-transition-approval-v1': ESTUARY,
}
# The keyword match put these on LP; their subject is elsewhere.
NOT_LP = {'R94-ext', 'R104-5.2', 'R31-A2-2', 'R109-3'}
