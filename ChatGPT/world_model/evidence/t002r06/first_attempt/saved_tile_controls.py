"""Read the two registered LP native tile journals together with their authored controls."""
import hashlib
from pathlib import Path

import numpy as np

from .harness.replay_release import REPO, digest, read, require
from .harness.tile_repair_release import D, PRIOR
from .lp_ruled_terrain import RuledTerrainPatches
from .obligations.registry_lib import Registry
from .trunk_tiles import read_trunk_tile

PAL = 'OBL-R127-1-Palantine'
PATCH = 'OBL-D111-PATCH-35-65'
ROUGH = ('OBL-R100-2-LP-2', 'OBL-R101-1-LP-2', 'OBL-R103-3')
BASINS = ('P6','P12','P14')
OID = 'OBL-R127-1-'
JOURNALS = REPO/'ChatGPT/world_model/evidence/tt27/build_r1/out'


def same_grid(actual, expected, box, name):
    require(actual.shape == expected.shape, name+' shape differs')
    different = np.argwhere(actual != expected)
    if len(different):
        point = (different[0] + box[:2]).tolist()
        raise ValueError(f'{name} first differing native row/column {point}')


def clipped_boxes(boxes, box):
    y,x,Y,X = box
    mask = np.zeros((Y-y,X-x), bool)
    for a,b,c,d in boxes:
        if a < Y and b < X and c > y and d > x:
            mask[max(a,y)-y:min(c,Y)-y, max(b,x)-x:min(d,X)-x] = True
    return mask


class TileInput:
    def __init__(self, root, registry=None):
        self.root = Path(root)
        self.registry = registry or Registry(str(root))
        self.spec = read(D/'TILE_INPUT.json')
        self.index = read(PRIOR/'INDEX.json')
        self.paths = {}
        for key, item in self.spec['sources'].items():
            path = (REPO if item['checkout'] == 'worktree' else self.root)/item['path']
            require(digest(path) == item['sha256'], 'Changed tile input '+key)
            self.paths[key] = path
        self.routes = self.spec['palantine']
        self.region = self.spec['rough_country']
        self.patch = RuledTerrainPatches.load(REPO, self.spec['sources']['patch'])
        self.candidates = read(self.paths['candidates'])['corridors']

    def field(self, key, member, box):
        path = self.spec['sources'][key]['path']
        y,x,Y,X = box
        return self.registry._label_field(path, member)[y:Y,x:X]

    def fields(self, box):
        y,x,Y,X = box
        labels = self.field('labels','labels',box)
        regions = self.field('regions','region_id',box)
        shape = labels.shape
        values = [r['native_label'] for r in self.routes.values()]
        fields = {'palantine_label':np.where(np.isin(labels,values), labels, 0),
                  'region_id':regions.copy(), 'patch_form':np.zeros(shape,np.uint8)}
        for code, window, part in self.patch.intersect(box):
            require(code == self.spec['hill_patch']['form_code'], 'Unexpected reviewed patch in window')
            fields['patch_form'][window][part] = code
        for basin in BASINS:
            node = self.routes[basin]
            fields[basin+'_source'] = labels == node['native_label']
            point = node['legs'][0]['ledger_point_yx']
            py,px = point
            receiver = clipped_boxes([[py,px,py+1,px+1]],box)
            if receiver.any():
                classes = self.field('partition','cls',box)
                require(classes[py-y,px-x] == 0, f'{basin} ruled shore differs at {point}')
            fields[basin+'_shore'] = receiver
            if basin in ('P12','P14'):
                loc = self.candidates[OID+basin]['locator']
                fields[basin+'_candidate'] = clipped_boxes(loc['yxyx_list'],box)
        return fields

    def masks(self, fields):
        rough = fields['region_id'] == self.region['index']
        supported = np.isin(fields['region_id'], self.spec['kind_indices'])
        require(np.array_equal(supported,rough), 'Another ruled rough-country kind requires binding')
        masks = {PAL:fields['palantine_label']>0, PATCH:fields['patch_form']>0,
                 **{key:rough for key in ROUGH}}
        for basin in BASINS:
            masks[OID+basin] = (fields[basin+'_source'] | fields[basin+'_shore'] |
                                 fields.get(basin+'_candidate',False))
        return masks

    def journal(self, case):
        path = JOURNALS/case['folder']/'journal/commit-000001.json'
        require(digest(path) == case['commit_sha256'], 'Changed journal '+case['folder'])
        commit = read(path)
        blob = path.parent/commit['blob']['path']
        require(digest(blob) == case['blob_sha256'] == commit['blob']['sha256'], 'Changed saved tile bytes')
        return commit['state'],blob

    def window_cases(self, box, fields):
        """Verify the identities where the four original terrain payloads meet the controls."""
        selected = [case for case in self.index['cases'] if case['bbox'] == box]
        require([c['span_km'] for c in selected] == [30,80], 'Both frozen spans required')
        cases = {}
        for case in selected:
            state, blob = self.journal(case)
            basin = state['request']['basin']
            node = self.routes[basin]
            require(state['system_bbox'] == state['native_bbox'] == box and state['ruled_leg'] == node['legs'][0]
                    and state['native_label'] == node['native_label'] and state['source_obligation'] == OID+basin
                    and state['request']['tile_plan']['span_km'] == case['span_km'], 'Saved route identity differs')
            with np.load(blob,allow_pickle=False) as raw:
                z = raw['drainage_elevation_m']
                wet = raw['receiving_water']
                route = raw['raw_route_yx']
            finite = np.isfinite(z)
            same_grid(fields[basin+'_candidate'], finite, box, basin+' trial strip')
            same_grid(fields[basin+'_shore'], finite & wet, box, basin+' receiving water')
            start, end = route[[0,-1]].tolist()
            sy,sx = np.subtract(start,box[:2])
            require(start == state['source_yx'] == case['source_yx'] and fields[basin+'_source'][sy,sx]
                    and end == node['legs'][0]['ledger_point_yx'] == state['shore_yx'] == case['shore_yx']
                    and np.all(z[finite & wet] == 0), f'{basin} route endpoints or stage differ: {start}, {end}')
            cases[case['folder']] = dict(span_km=case['span_km'], finite=int(finite.sum()), start_yx=start,
                shore_yx=end, role_counts={key:int(np.count_nonzero(value[finite])) for key,value in fields.items()},
                ruling_counts={key:int(mask[finite].sum()) for key,mask in self.masks(fields).items()})
        return cases

    def bound_fields(self, box, bundle):
        """Reopen the saved control grids and compare every cell to its authoritative input."""
        fields = self.fields(box)
        entry = next(w for w in bundle['windows'] if w['bbox'] == box)
        path = D/'bind_r1/out'/entry['file']
        require(digest(path) == entry['sha256'], 'Changed saved window controls')
        with np.load(path,allow_pickle=False) as saved:
            require(set(saved.files) == set(fields), 'Saved controls incomplete')
            for key in fields:
                field = saved[key]
                require(field.dtype == fields[key].dtype, 'Changed control representation '+key)
                same_grid(field, fields[key],box,key)
                fields[key] = field
        return fields


def read_bundle():
    bundle = read(D/'bind_r1/out/BOUND.json')
    spec = read(D/'TILE_INPUT.json')
    require(bundle['tile_input_sha256'] == digest(D/'TILE_INPUT.json')
            and bundle['cases'] == read(PRIOR/'INDEX.json')['cases']
            and bundle['controls'] == spec and [w['bbox'] for w in bundle['windows']] == spec['windows'],
            'Saved tile companion does not match its signed sources and indexes')
    return bundle


def read_bound_tiles(root, folder):
    """Yield each signed journal tile with its corresponding geographic controls."""
    from .obligations import declared
    bundle = read_bundle()
    case, = [c for c in bundle['cases'] if c['folder'] == folder]
    box = case['bbox']
    declared.require_inside('lp',box,root=root)
    reader = TileInput(root)
    fields = reader.bound_fields(box,bundle)
    state, blob = reader.journal(case)
    with np.load(blob,allow_pickle=False) as raw:
        owners, heights = raw['tile_owner'], raw['drainage_elevation_m']
    for tile in state['trunk_tiles']:
        core, halo, z = read_trunk_tile(owners,heights,tile)
        y,x,Y,X = tile['local_read_bbox']
        yield dict(tile=tile, bbox=[box[0]+y,box[1]+x,box[0]+Y,box[1]+X],
                   core=core, halo=halo, heights=z, controls=bundle['controls'],
                   fields={k:v[y:Y,x:X] for k,v in fields.items()})


def qualify_window(reader, region, result, bundle):
    box = region['bbox']
    fields = reader.bound_fields(box,bundle) if bundle is not None else reader.fields(box)
    masks = reader.masks(fields)
    receipt = dict(bbox=box, cases=reader.window_cases(box,fields), footprints={})
    for oid, mask in masks.items():
        row, = [r for r in reader.registry.rows if r['obligation_id'] == oid and r['status'] == 'CURRENT']
        y,x,Y,X = box
        geographic = reader.registry.locator_mask(row['locator'])[y:Y,x:X]
        same_grid(mask,geographic,box,oid)
        count = int(mask.sum())
        if count:
            hit, = [h for h in result['hits'] if h['obligation_id'] == oid]
            require(hit['flag'] == 'BLOCK' and oid in result['blocking'], 'Unexpected geographic disposition '+oid)
            hit['flag'] = 'VERIFIED_TILE_INPUT'
            result['blocking'].remove(oid)
            receipt['footprints'][oid] = dict(cells=count, native_mask_sha256=hashlib.sha256(mask.tobytes()).hexdigest())
    result['passed'] = not result['blocking']
    return receipt
