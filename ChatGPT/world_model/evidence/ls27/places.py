"""Locate a conservative first set of unmarked interiors among the reviewed D09 proposals."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from world_model.lp_district_window import INPUTS
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
REG = MODEL / 'obligations/REGISTRY.json'
TABLE = MODEL / 'evidence/xp27/current_r1/out/BLOCK_BINDINGS.json'
MANIFEST = MODEL / 'evidence/lp27/BINDING_INPUTS.json'
D09 = MODEL / 'obligations/records/out/D09_BLOCKS_r2.json'


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    sheet = [0, 0, 7572, 8192]
    declared.require_inside('lp', sheet, root=data)
    manifest = load_json(MANIFEST)
    assert declared.record()['declaration']['binding_inputs_sha256'] == file_identity(MANIFEST)['sha256']
    assert manifest['registry_sha256'] == declared.record()['registry_sha256'] == file_identity(REG)['sha256']
    for rel, digest in manifest['files'].items():
        assert file_identity(ROOT / rel)['sha256'] == digest, rel
    reg = Registry(str(data), str(REG))
    sheet_lookup = reg.check(dict(bbox=sheet))
    assert any(r['obligation_id']=='OBL-D113-LEVEL-PLAIN-SCALARS' for r in sheet_lookup['hits'])
    table = load_json(TABLE)
    assert file_identity(D09)['sha256'] == table['source_sha256'][D09.relative_to(ROOT).as_posix()]
    original = {(r[0],r[1],r[2]) for r in load_json(D09)['blocks'] if r[4]=='level interior'}
    path, source_hash = INPUTS['partition']
    assert file_identity(data / path)['sha256'] == source_hash == table['source_sha256'][path]
    with np.load(data / path, allow_pickle=False) as field:
        cls = field['cls']
        lake = field['lake_id']
    # The archived block table predates the marked rivers and three verified basin corridors.
    # Consult their live geographic locators as well as the water, geology and class table.
    active = [r for r in reg.rows if r['status']=='CURRENT' and 'lp' in r['sheets']]
    river_rows = [r for r in active if r['obligation_id'].startswith(('OBL-R127-1-', 'OBL-R128-1-', 'OBL-D112-LP-', 'OBL-D111-CARGO'))]
    river = np.zeros((sheet[2], sheet[3]//8),np.uint8)
    for row in river_rows:
        if row['locator']:
            river |= reg._packed_locator(row['locator'])
    bp = table['block_width']
    assert bp == 96
    rows = []
    for values in table['rows']:
        b = dict(zip(table['columns'],values,strict=True))
        if b['plain_proposal']!='level interior':
            continue
        y, x = b['block_y'], b['block_x']
        assert (b['instance'], y, x) in original
        ya, xa = y*bp, x*bp
        box = [ya, xa, min(ya+bp, sheet[2]), min(xa+bp, sheet[3])]
        dry = cls[ya:box[2],xa:box[3]]
        plain = (dry==12) & (lake[ya:box[2],xa:box[3]]==0)
        marked = np.unpackbits(river[ya:box[2],xa//8:(box[3]+7)//8],axis=1)[:,:plain.shape[1]]
        layers = [k for k in ('lake_country_cells','raise_cells','fine_fjord_cells','fine_rift_cells','range_ids',
                  'rough_region_ids','island_bodies','routed_origin_labels','ruled_terrain_cells_by_code',
                  'adjoining_plain_blend_cells','named_water_cells') if b[k]]
        if any(k and v for k,v in b['bound_geology']):
            layers.append('mapped_geology')
        if marked.any():
            layers.append('registered_watercourse_or_receiver')
        record = dict(instance=b['instance'], block_yx=[y,x], box=box, ordinary_partition_cells=int(plain.sum()),
                      mapped_context=layers, status='individual_cell_binding_required')
        if not layers and plain.any():
            # A square wholly on the ordinary-plain partition, with a native margin on every side.
            distance = ndimage.distance_transform_cdt(np.pad(plain,1),metric='chessboard')[1:-1,1:-1]
            cy,cx = np.unravel_index(np.argmax(distance),distance.shape)
            radius = int(distance[cy,cx])-1
            width = 2*radius+1
            record.update(status='unmarked_plain_window',native_centre_yx=[int(ya+cy),int(xa+cx)],
                          width_native_cells=width)
        rows.append(record)
    assert len(rows)==len(original)==225
    unmarked=[r for r in rows if r['status']=='unmarked_plain_window']
    ranked=sorted(unmarked,key=lambda r:(-r['width_native_cells'],r['block_yx']))
    witnesses=[]
    for r in ranked:
        if r['instance'] in {v['instance'] for v in witnesses} or len(witnesses)>=3:
            continue
        cy,cx=r['native_centre_yx']
        lookup=reg.check(dict(bbox=[cy-2,cx-2,cy+3,cx+3]))
        witnesses.append(dict(**r,region_lookup=dict(cells=lookup['cells'],ruled=[h['obligation_id'] for h in lookup['hits']])))
    assert witnesses
    result=dict(status='PROPOSED', table_sha256=file_identity(TABLE)['sha256'], registry_sha256=manifest['registry_sha256'],
                registered_scalar_profile=manifest['level_plain_scalar_profile'],source_blocks=len(rows),
                district_counts=dict(Counter(r['instance'] for r in rows)),unmarked_window_blocks=len(unmarked),
                needs_cell_level_review=len(rows)-len(unmarked),sample_windows=witnesses,blocks=rows,
                interpretation='The shortlist is a conservative first construction choice. Mixed blocks can contain qualifying background plain. Detailed routes, grades and fixed features must be carried by a real terrain request.')
    (args.out/'PLACES.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    for name in ('root','work','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    run(args)
