"""Replay all fine packets from their signed external restarts before local duplicate retirement."""
import os
from pathlib import Path
import numpy as np
import rasterio
from world_model.safe_io import file_identity,load_json
from world_model.obligations import declared
from world_model.evidence.wa33.common import POLICY,dispatch,write

HERE=Path(__file__).resolve().parent

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination']);result=[]
    for revision in (1,2,3):
        pub=load_json(HERE/f'export_r{revision}/out/PUBLISHED.json')
        manifest=store/pub['release']['manifest'];assert file_identity(manifest)['sha256']==pub['release']['sha256']
        signed=load_json(manifest)['files']
        prefix=pub['vrt'].split('/',1)[1].rsplit('/',1)[0];folder=store/pub['vrt'];lo=np.array(pub['native_bounds'][:2])
        built=load_json(HERE/f'build_r{revision}/out/BUILD.json')
        geo=load_json(store/f'restart/{prefix}/geometry.json')
        for i in (0,1):
            name=f'restart/{prefix}/terrain-{i}.npz';external=store/name
            assert file_identity(external)==signed[name]==built['edges'][i]['file']
            with np.load(external) as restart:
                coords=restart['coords'];dims=restart['subdivisions'];z=restart['ground_or_bed_m'];w=restart['stage_m']
                wet=np.isfinite(w);dry=np.isfinite(z)&~wet;lake=restart['lake_wet']
                assert wet.sum()==built['edges'][i]['new_wet'] and dry.sum()==built['edges'][i]['new_dry']
                assert np.all(w[lake]==pub['true_lake_stage_m']) and np.all(z[wet]<w[wet])
                seen=0
                for tile in geo['tiles_info']:
                    begin=lo+np.array(tile['offset'])//dims;end=begin+np.array(tile['shape'])//dims
                    ids=np.flatnonzero(((coords>=begin)&(coords<end)).all(axis=1))
                    if not len(ids):continue
                    target=folder.parent/tile['name'];key=target.relative_to(store).as_posix()
                    assert file_identity(target)==signed[key]
                    with rasterio.open(target) as ds:raster=ds.read()
                    for k in ids:
                        y,x=(coords[k]-begin)*dims
                        np.testing.assert_equal(raster[0,y:y+dims[0],x:x+dims[1]],z[k])
                        np.testing.assert_equal(raster[1,y:y+dims[0],x:x+dims[1]],w[k])
                    seen+=len(ids)
                assert seen==len(coords)
            local=HERE/f'build_r{revision}/out/TERRAIN-{i}.npz'
            assert not local.exists() or file_identity(local)==signed[name]
            result.append(dict(revision=revision,branch=i,relative_local=local.relative_to(HERE).as_posix(),
                    retained=str(external),identity=signed[name],signed_manifest=str(manifest),manifest_sha256=pub['release']['sha256'],
                    fine_dry=int(dry.sum()),fine_wet=int(wet.sum()),native_bins=seen))
    write(args.out/'COPY_CHECK.json',dict(status='PASS',complete_F_only_geographic_replays=len(result),copies=result))
if __name__=='__main__':dispatch(main)
