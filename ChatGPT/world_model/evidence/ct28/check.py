"""Verify the saved corrected strips against controls and original immutable terrain."""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import traceback
from unittest.mock import patch

import numpy as np
from world_model.district_carver import LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256
from world_model.lp_coast_relief import ROSTER,execute,sources
from world_model.lp_terrain_bindings import checked_sha
from world_model.safe_io import file_identity,load_json
from probe import verify,HERE,ROOT


def check(out,work):
    data=Path(os.environ['CEAROI_ROOT'])
    controls=load_json(HERE/'build_r2/out/BUILD.json')['tiles']
    old=sources()
    checked_sha(ROOT/LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256)
    ranges=load_json(ROOT/LEVEL_PLAIN_PROFILE)['referee_ranges']
    results=[]
    work.mkdir(exist_ok=True,parents=True)
    for item in controls:
        tile=item['id']
        row=old[tile]
        checked_sha(ROOT/row['blob'],row['blob_sha256'])
        journal=ROOT/item['journal']
        commit=journal/'commit-000001.json'
        assert file_identity(commit)==item['commit']
        doc=load_json(commit)
        blob=journal/doc['blob']['path']
        assert file_identity(blob)==item['blob']
        assert doc['state']['request']['seed']==row['seed']
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            dest=Path(tmp)
            shutil.copytree(journal,dest/'journal')
            def only_portable_manifest(path,expected):
                if path!=ROSTER:
                    raise FileNotFoundError('Previous diagnostic terrain was not restored')
                return checked_sha(path,expected)
            with patch('world_model.lp_coast_relief.checked_sha',side_effect=only_portable_manifest):
                assert execute(data,tile,dest,resume=True)==doc['state']
            assert file_identity(dest/'journal/commit-000001.json')==item['commit']
        with np.load(ROOT/row['blob']) as src,np.load(blob) as fitted:
            for key in src.files:
                if key!='land_height_m':
                    assert np.array_equal(src[key],fitted[key],equal_nan=True),key
            assert np.array_equal(np.isfinite(src['land_height_m']),np.isfinite(fitted['land_height_m']))
            dry=np.isfinite(src['land_height_m'])
            orig=np.where(dry,src['land_height_m'],src['water_surface_m'])
            ground=fitted['land_height_m']
            delta=np.where(dry,orig-ground,0.)
            preserve=orig<=doc['state']['fit']['knee_height_m']
            assert np.all(delta>=0) and np.all(delta[preserve]==0)
            high=~preserve
            assert np.max(np.abs(delta[high]-.06*(orig[high].astype(float)-doc['state']['fit']['knee_height_m'])))<1.e-12
            checked=verify(ground,fitted['water_surface_m'],orig,fitted['receiver'],fitted['latitude'],
                            fitted['native_y'],fitted['native_x'],row,ranges,data)
            assert not checked['outside']
        results.append(dict(id=tile,block=row['block'],district=row['district'],frame=row['frame'],native_bbox=row['native_bbox'],
            seed=row['seed'],source_commit_sha256=row['commit_sha256'],source_measures=row['measures'],
            journal=item['journal'],commit=item['commit'],blob=item['blob'],fine_fit=doc['state']['fit'],
            fresh_resume=True,original_diagnostic_blob_not_required_for_resume=True,**checked))
    assert {r['id'] for r in results}==set(old)
    summary=dict(tile_count=len(results),dry_area_km2=sum(r['area_km2'] for r in results),
        dry_samples=sum(r['land_cells'] for r in results),fixed_marine_samples=sum(r['marine_stage_cells'] for r in results),
        relief_m_span=[min(r['measures']['relief_1km_mw_m'] for r in results),max(r['measures']['relief_1km_mw_m'] for r in results)],
        max_lowering_m=max(r['fine_fit']['maximum_lowering_m'] for r in results),
        protected_edge_samples=sum(r['exact_edge_samples'] for r in results))
    (out/'READY.json').write_text(json.dumps(dict(status='PASS',summary=summary,tiles=results),indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('root','work','out'): p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        check(args.out,args.work)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

