"""Build native P12/P14 trunk tile plans with two tile spans and exact source comparison."""
import argparse
import json
import os
from pathlib import Path

import numpy as np

from world_model.district_carver import execute
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, parse_place
from world_model.safe_io import file_identity, load_json, resolve_asset
from world_model.trunk_tiles import read_trunk_tile

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
MANIFEST = MODEL/'evidence/lp27/BINDING_INPUTS.json'


def read(folder):
    journal = folder/'journal'
    rec = load_json(journal/'commit-000001.json')
    blob = resolve_asset(journal,rec['blob']['path'])
    assert file_identity(blob)=={k:rec['blob'][k] for k in ('bytes','sha256')}
    with np.load(blob,allow_pickle=False) as src:
        return rec['state'],{k:src[k] for k in src.files}


def run(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    manifest = load_json(MANIFEST)
    assert declared.record()['declaration']['binding_inputs_sha256']==file_identity(MANIFEST)['sha256']
    assert declared.record()['registry_sha256']==manifest['registry_sha256']
    for rel,expected in manifest['files'].items():
        assert file_identity(ROOT/rel)['sha256']==expected,rel
    reg = Registry(str(root),str(MODEL/'obligations/REGISTRY.json'))
    saved = []
    for basin, prior_folder in (('P12','2f'),('P14','3f')):
        spec,_=parse_place(reg,basin)
        lookup=reg.check(spec)
        assert 'OBL-R127-1-'+basin in [r['obligation_id'] for r in lookup['hits']]
        old,reference=read(HERE.parent/'bc27/extend_r1/out'/prior_folder)
        for span,halo in ((30.,1),(80.,3)):
            req = dict(old['request'],tile_plan=dict(span_km=span,halo_cells=halo))
            label = basin.lower()+'_'+str(int(span))
            request = args.work/(label+'.json')
            request.write_text(json.dumps(req),encoding='utf-8')
            folder = args.out/label
            state = execute(request,root,folder)
            assert state==execute(request,root,folder,resume=True)
            replay,fields=read(folder)
            assert replay==state and state['shore_yx']==old['shore_yx']
            for key in reference:
                np.testing.assert_array_equal(fields[key],reference[key],strict=True)
            z,owner=fields['drainage_elevation_m'],fields['tile_owner']
            tiles=state['trunk_tiles']
            finite=np.isfinite(z)
            assert np.array_equal(finite,owner>=0) and tiles[0]['exit_height_m']==0
            for sequence in (tiles,list(reversed(tiles))):
                count=np.zeros(z.shape,int)
                terrain=np.full(z.shape,np.nan)
                for tile in sequence:
                    a,b,c,d=tile['local_read_bbox']
                    core,read_mask,local=read_trunk_tile(owner,z,tile)
                    count[a:c,b:d] += core
                    terrain[a:c,b:d][core]=local[core]
                    np.testing.assert_array_equal(local[read_mask],reference['drainage_elevation_m'][a:c,b:d][read_mask])
                np.testing.assert_array_equal(count,finite)
                np.testing.assert_array_equal(terrain,z)
            saved.append(dict(basin=basin,folder=label,span_km=span,halo_cells=halo,
                              tiles=len(tiles),native_cells=int(finite.sum()),
                              length_km=state['length_km'],shore_yx=state['shore_yx'],
                              reference_source=old['source_obligation'],readback_equal=True,
                              bounded_50m_line_intervals=sum(t['projected_50m_trunk_intervals'] for t in tiles),
                              lookup_obligations=[r['obligation_id'] for r in lookup['hits']]))
    (args.out/'TILES.json').write_text(json.dumps(saved,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    args.out.mkdir(parents=True,exist_ok=True)
    run(args)
