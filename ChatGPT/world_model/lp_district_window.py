"""Resolve a gated LP district window and checkpoint its per-cell terrain bindings."""
import hashlib
import io
from pathlib import Path
import zipfile

import numpy as np
from numpy.lib import format as npformat

from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError, exact_keys
from .lp_named_lake_controls import LAKE_IDS, named_lake_window
from .lp_level_plain_bindings import AcceptedPlains, require_compatible
from .lp_plain_blends import EXPECTED_CODES, WEIGHT_TOTAL, PlainBlends
from .lp_ruled_terrain import FORM_NAMES, RuledTerrainPatches
from . import lp_channel_spine, lp_drawn_channel_stages, lp_mega_rivers, lp_rift_edge
from .lp_terrain_bindings import (FJORD, LAYERS, MODEL, NATIVE_SHAPE, OVERLAP, UPLIFT,
                                  LPGeologyMap, checked_sha)
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json, resolve_asset


SCHEMA = 'district-carver-lp-bindings-v1'
RF = 'v3_new_world/modeling/intermediates/rf1/'
INPUTS = {
    'partition': (RF + 'partition_20260924_v17d_lp/lp_partition.npz',
                  '6c1a2c01bce5cd41e06374ed5f52843feb4af416e8b450ce0fa4fa474ad10ab1'),
    'fjord_district': (RF + 'fjord_districts_20261002_v1/fjord_districts.npz',
                       '8e5e2e3a5721a8027445e8001c1f74bd37f4af9b7bf14a46a55d5e0e7da91736'),
    'rift_floor': (RF + 'heights_v16_20260923_v12/authored_floor_outline_native.npy',
                   '32a8e71ac7c08de06ef7299be204384fac8624d8e8a924bb4c4ee2dd51231cee'),
}
RIFT_BOX = (2254, 4537, 3643, 5926)


def grid_window(path, member, box):
    y0, x0, y1, x1 = box
    with zipfile.ZipFile(path) as archive, archive.open(member + '.npy') as stream:
        if npformat.read_magic(stream) != (1, 0):
            raise ContractError('Unexpected native LP member header')
        shape, fortran, dtype = npformat.read_array_header_1_0(stream)
        if shape != NATIVE_SHAPE or fortran or dtype.kind not in 'iub':
            raise ContractError('Unexpected native LP field geometry or dtype')
        offset = stream.tell()
        result = np.empty((y1-y0, x1-x0), dtype=dtype)
        for y, row in enumerate(result, y0):
            stream.seek(offset + (y*shape[1]+x0)*dtype.itemsize)
            row[:] = np.frombuffer(stream.read(row.nbytes), dtype=dtype, count=row.size)
        return result


def rift_window(path, box):
    y0, x0, y1, x1 = box
    top, left, bottom, right = RIFT_BOX
    result = np.zeros((y1-y0, x1-x0), bool)
    first, last = max(left,x0), min(right,x1)
    if first >= last:
        return result
    packed = np.load(path, allow_pickle=False, mmap_mode='r')
    size = (bottom-top)*(right-left)
    if packed.shape != ((size+7)//8,) or packed.dtype != np.uint8:
        raise ContractError('Invalid packed R78 floor geometry')
    for y in range(max(y0,top), min(y1,bottom)):
        a = (y-top)*(right-left) + first-left
        b = a+last-first
        bits = np.unpackbits(packed[a//8:(b+7)//8])
        result[y-y0,first-x0:last-x0] = bits[a%8:a%8+last-first]
    return result


def native_controls(root, box, stages):
    paths, sources = {}, {}
    for name, (rel, expected) in INPUTS.items():
        path = resolve_asset(root, rel)
        paths[name] = path
        sources[name] = dict(path=rel, sha256=checked_sha(path, expected))
    # The existing cell-by-cell evidence identifies ALL four approved beds and
    # proves each is contained in partition class 2. Bind that evidence and
    # those exact controls so even a one-cell future change requires fresh qualification.
    evidence = MODEL / 'evidence/bn26/probe_r2/out/GEOMETRY.json'
    approval = MODEL / 'profiles/carrand_named_lake_beds_approval_v1.json'
    sources['lake_containment_sha256'] = checked_sha(evidence, '56fa85b6a9452766acc8b50d7baded803eff45bb061cded226a112f53e2e87d5')
    sources['lake_approval_sha256'] = checked_sha(approval, '712c7a2422beedadde08c706d429486edc1be850340c5af66a918c3565297223')
    proof = load_json(evidence)['source_records']
    if proof['partition']['sha256'] != sources['partition']['sha256']:
        raise ContractError('Named lake containment is for a different partition')
    lakes, signed_beds = {}, {}
    for lake in load_json(approval)['accepted_lakes']:
        item = lake['payload']
        control = proof[lake['lake']]
        if item['path'] != control['path'] or item['sha256'] != control['sha256'] or control['older_partition_nonlake_cells'] != 0:
            raise ContractError('Named lake needs a separate qualified water mask')
        target_bed = stages[lake['lake']]['bed_payload']
        if (target_bed['path'], target_bed['sha256']) != (item['path'], item['sha256']):
            raise ContractError('Current stage refers to a different signed bed: ' + lake['lake'])
        path = resolve_asset(root,item['path'])
        lakes[lake['lake']] = checked_sha(path, item['sha256'])
        signed_beds[lake['lake']] = (path, control)
    sources['named_lake_bed_sha256'] = lakes
    classes = grid_window(paths['partition'], 'cls', box)
    lake_id = grid_window(paths['partition'], 'lake_id', box)
    land = (classes >= 4) & (lake_id == 0)
    fields = named_lake_window(box, land, signed_beds, stages)
    fields.update(land=land, rift_floor=rift_window(paths['rift_floor'],box),
                  fjord_district=grid_window(paths['fjord_district'],'lp',box) != 0)
    return fields, sources


def execute_binding(profile, root, out, *, resume=False, on_phase=None):
    keys = {'schema', 'operation', 'native_bbox'}
    for optional in ('include_fitted_rivers','include_lake_plain_grades'):
        if optional in profile:
            keys.add(optional)
            if type(profile[optional]) is not bool:
                raise ContractError(optional+' must be a boolean')
    if 'include_northern_guide' in profile:
        keys.add('include_northern_guide')
        if type(profile['include_northern_guide']) is not bool:
            raise ContractError('include_northern_guide must be a boolean')
    exact_keys(profile, keys, 'LP terrain binding request')
    if profile['operation'] not in ('bind','carve'):
        raise ContractError('LP binding request operation must be bind or carve')
    box = profile['native_bbox']
    if (not isinstance(box,list) or len(box) != 4 or any(type(v) != int for v in box)
            or not (0 <= box[0] < box[2] <= NATIVE_SHAPE[0] and 0 <= box[1] < box[3] <= NATIVE_SHAPE[1])):
        raise ContractError('Exact half-open native LP pixel bounds required')
    declared.require_inside('lp', box, root=root)
    atlas = LPGeologyMap.load()
    native, sources = native_controls(root, box, atlas.controls['named_lakes']['lakes'])
    yy = np.arange(box[0],box[2])[:,None]
    xx = np.arange(box[1],box[3])[None,:]
    fields = atlas.bind(yy, xx, land=native['land'], rift_floor=native['rift_floor'],
                        fjord_district=native['fjord_district'])
    fields.update(native)
    north,west,south,east=lp_drawn_channel_stages.NETWORK_BOX
    if box[0]<south and box[1]<east and box[2]>north and box[3]>west:
        banks=lp_drawn_channel_stages.dry_bank_targets(box)
        if np.isfinite(banks).any():
            if np.any(np.isfinite(banks) & ~native['land']):
                raise ContractError('Dry-bank elevation control crossed a native water cell')
            fields['northeastern_dry_bank_minimum_m']=banks
            sources['northeastern_dry_bank_sha256']=lp_drawn_channel_stages.BANK_SHA256
        stages=lp_drawn_channel_stages.stage_window(box)
        if np.isfinite(stages).any():
            if np.any(native['land'] & np.isfinite(stages)):
                raise ContractError('Drawn-channel water surface crossed a native land cell')
            fields['northeastern_drawn_drain_stage_fraction']=stages
            lake_head=lp_drawn_channel_stages.regional_lake_head_m()
            fields['northeastern_drawn_drain_water_surface_m']=stages*lake_head
            sources['northeastern_drawn_drain']=dict(
                network_sha256=lp_drawn_channel_stages.NETWORK_SHA256,
                ring_sha256=lp_drawn_channel_stages.SOURCE_RING_SHA256,
                stage_fraction_units='dimensionless fraction of source lake head above 0 m ocean',
                fixed_marine_stage_m=0.,absolute_lake_stage_m=lake_head,
                regional_datum_sha256=lp_drawn_channel_stages.DATUM_SHA256,
                vertical_reference='metres above planet mean sea level on the current regional terrain',
                ring_rule='R12-2 weighted complete rebuilt plain-ring mean minus 35 m')
    if 'mega_rivers' in atlas.controls:
        guide, sources['mega_rivers'] = lp_mega_rivers.native_window(
            MODEL.parents[1], atlas.controls['mega_rivers'], box)
        fields.update(guide)
    if profile.get('include_lake_plain_grades'):
        from . import lp_named_lake_plain_grades
        regional, sources['named_lake_plain_grades'] = lp_named_lake_plain_grades.window(box,native['land'])
        fields.update(regional)
    if profile.get('include_fitted_rivers'):
        from . import lp_fitted_river_courses
        fitted, sources['fitted_rivers'] = lp_fitted_river_courses.window(box)
        fields.update(fitted)
    if profile.get('include_northern_guide'):
        channel, sources['northern_guide'] = lp_channel_spine.native_window(
            MODEL.parents[1], box, native['named_lake_id'])
        fields.update(channel)
    blend_source = atlas.controls['adjoining_plain_blends']
    blends = PlainBlends.load(MODEL.parents[1], blend_source)
    fields.update(blends.window(box,native['land'],fields['bound_bits']))
    sources['adjoining_plain_blends'] = blend_source
    patch_source = atlas.controls['ruled_terrain_patches']
    patches = RuledTerrainPatches.load(MODEL.parents[1],patch_source)
    forms = patches.window(box,native['land'],fields['bound_bits'],fields['adjoining_plain_blend'])
    fields['ruled_terrain_form'] = forms
    sources['ruled_terrain_patches'] = patch_source
    level_fields, level_source = AcceptedPlains().window(box)
    require_compatible(level_fields['accepted_level_plain'], fields)
    fields.update(level_fields)
    sources['level_plain'] = level_source
    if (forms == 4).any():
        share = lp_rift_edge.window(MODEL.parents[1],lp_rift_edge.REFERENCE,
                                    patches.blocks[lp_rift_edge.BLOCK],box,forms)
        sources['rift_edge_plain_share'] = lp_rift_edge.REFERENCE
    else:
        share = np.full(forms.shape,lp_rift_edge.OUTSIDE,np.uint16)
    fields['rift_edge_plain_share'] = share
    form_counts = {name:int(np.count_nonzero(forms == int(code))) for code,name in FORM_NAMES.items()}
    layers = dict(LAYERS, **{OVERLAP: UPLIFT | FJORD})
    counts = {field: {name:int(np.count_nonzero((fields[field] & bit) == bit))
                      for name,bit in layers.items()} for field in ('source_bits','bound_bits','held_bits','disagreement_bits')}
    for field in ('held_bits','disagreement_bits'):
        counts[field].pop(OVERLAP)
    if profile['operation'] == 'carve':
        present = [k for k,v in counts['bound_bits'].items() if v]
        present.extend(name for name,count in form_counts.items() if count)
        if fields['accepted_level_plain'].any():
            present.append(level_source['form'] + ' with D-115 placement and D-113 scalar targets')
        raise ContractError('LP height dispatch held: regional map groups require a qualified relief operator, '
                            'fine feature roles, heights and drainage controls. Window groups: ' + ', '.join(present))
    # Hash the active adapter alongside the controls. All public destinations
    # depend on the same signature, so resume cannot reuse different bindings.
    code = {name:file_identity(MODEL/name)['sha256']
            for name in ('district_carver.py','lp_terrain_bindings.py','lp_district_window.py',
                         'lp_named_lake_controls.py','lp_plain_blends.py','lp_ruled_terrain.py','lp_rift_edge.py',
                         'lp_level_plain_bindings.py')}
    if profile.get('include_northern_guide'):
        code['lp_channel_spine.py'] = file_identity(MODEL/'lp_channel_spine.py')['sha256']
    if 'named_lake_plain_grades' in sources:
        code['lp_named_lake_plain_grades.py'] = file_identity(MODEL/'lp_named_lake_plain_grades.py')['sha256']
    if 'fitted_rivers' in sources:
        code['lp_fitted_river_courses.py'] = file_identity(MODEL/'lp_fitted_river_courses.py')['sha256']
    if 'northeastern_drawn_drain' in sources or 'northeastern_dry_bank_sha256' in sources:
        for name in ('lp_drawn_channel_stages.py','lake_plain_ring.py'):
            code[name]=file_identity(MODEL/name)['sha256']
    if 'mega_rivers' in atlas.controls:
        code['lp_mega_rivers.py'] = file_identity(MODEL/'lp_mega_rivers.py')['sha256']
    state = dict(schema='lp-terrain-binding-result-v1', status='REGIONAL_BINDINGS_COMPUTED',
        request=profile, map=atlas.provenance, geography=sources, code=code, counts=counts,
        land_cells=int(native['land'].sum()), water_cells=int((~native['land']).sum()),
        named_lake_codes=LAKE_IDS,
        named_lake_cells={name:int(np.count_nonzero(native['named_lake_id']==code)) for name,code in LAKE_IDS.items()},
        outline_authority='D-110', fine_control_disagreement_cells=int(np.count_nonzero(fields['disagreement_bits'])),
        adjoining_plain_cells=int(fields['adjoining_plain_blend'].sum()), adjoining_plain_codes=EXPECTED_CODES,
        adjoining_plain_weight_total=WEIGHT_TOTAL,
        ruled_terrain_codes=FORM_NAMES, ruled_terrain_cells=form_counts,
        accepted_level_plain_cells=int(fields['accepted_level_plain'].sum()),
        reserved_level_plain_cells=int(fields['reserved_level_plain'].sum()),
        rift_edge_plain_share=dict(scale=lp_rift_edge.SCALE,outside=lp_rift_edge.OUTSIDE,
                                   cells=int((share != lp_rift_edge.OUTSIDE).sum())),
        layer_controls=atlas.controls, height_dispatch='HELD_PENDING_QUALIFIED_OPERATORS_AND_CONTROLS',
        real_unit_generated=False, scientific_acceptance=False)
    signature = hashlib.sha256(canonical_bytes(state)).hexdigest()
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    max_bytes = sum(v.nbytes for v in fields.values()) * 2 + 65536
    with _writer_lock(out/'carver.lock'):
        store = CheckpointStore(out/'journal',signature,max_blob_bytes=max_bytes,max_entries=1)
        existing = store.recover()
        if existing:
            if not resume:
                raise ContractError('Existing LP bindings require explicit resume')
            return existing[0]['state']
        with io.BytesIO() as buffer:
            np.savez_compressed(buffer, **fields)
            store.commit(buffer.getvalue(),state,on_phase=on_phase)
    return state
