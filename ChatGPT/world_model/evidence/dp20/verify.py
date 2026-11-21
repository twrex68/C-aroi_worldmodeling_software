"""Independent local readback and one usable Esri feature set per procured window."""
import argparse
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
import rasterio


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def verify(root, out):
    ev = root / 'ChatGPT/world_model/evidence'
    batch = ev/'dp20'
    roles = read(batch/'fetch_r2/out/ROLES.json')
    index = {}
    for target, layer in roles.items():
        dem = batch/'fetch_r1/out'/target
        role = batch/'fetch_r2/out'/target
        spec = read(dem/'READBACK.json')
        assert digest(dem/'CONTEXT_50M.tif') == spec['sha256']
        source_tiles = read(dem/'SOURCES.json')
        assert len(source_tiles)==2 and sum(t['assigned_cells'] for t in source_tiles)==1690000
        with rasterio.open(dem/'CONTEXT_50M.tif') as ds:
            assert ds.shape == (1300,1300) and ds.res == (50.,50.)
            assert list(ds.bounds)==[-32500.,-32500.,32500.,32500.]
            assert ds.crs.is_projected and ds.crs.linear_units=='metre' and ds.units[0]=='m'
            data=ds.read(1,masked=True)
            assert data.count()==data.size and np.isfinite(data).all()
            assert [float(data.min()),float(data.max())]==spec['range_m']
            study=data[150:1150,150:1150]
            assert study.shape==(1000,1000) and float(study.max())>float(study.min())
        for item in read(role/'REQUESTS.json'):
            path=role/item['path']
            assert path.stat().st_size==item['bytes'] and digest(path)==item['sha256']
        ids=set(read(role/'IDS.json')['objectIds'])
        oid=layer['object_id_field']
        pages=sorted(role.glob('FEATURES_*.json'))
        feature_set=read(pages[0])
        features=[]
        for page in pages:
            obj=read(page)
            assert obj['geometryType']==layer['geometry_type'] and obj['spatialReference']['wkid']==4326
            assert all(any(f['geometry'].get(k) for k in ('paths','rings')) for f in obj['features'])
            features.extend(obj['features'])
        assert len(features)==len(ids)==layer['features'] and {f['attributes'][oid] for f in features}==ids
        feature_set['features']=features
        path=out/(target+'_features.esrijson')
        path.write_text(json.dumps(feature_set,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
        published=read(path)
        assert {f['attributes'][oid] for f in published['features']}==ids
        index[target]=dict(bank=spec['bank'],terrain=(dem/'CONTEXT_50M.tif').relative_to(root).as_posix(),
                           sha256=spec['sha256'],native_tile_count=len(source_tiles),comparison_m=50,
                           geographic_context_cells=1690000,study_numeric_cells=1000000,
                           study_numeric_area_km2=2500,study_eligible_area_km2=None,study_range_m=[float(study.min()),float(study.max())],
                           features=path.relative_to(root).as_posix(),features_sha256=digest(path),
                           geometry=layer['geometry_type'],count=len(features),qualified=False)
    existing=[]
    for row in read(ev/'nq13/retained_r1/out/RETAINED_QUALIFICATION.json')['rows']:
        path=root/row['grid']
        assert digest(path)==row['grid_sha256']
        existing.append(dict(id=row['id'],path=path.relative_to(root).as_posix(),sha256=row['grid_sha256'],
                             provider=row['original_provider'],candidate_roles=[c['bank_id'] for c in row['candidates']],
                             qualification=row['qualified']))
    marine=read(ev/'fm14/marine_r1/out/MARINE_CONTROLS.json')
    assert all(digest(root/x['path'])==x['sha256'] for x in marine['inputs'])
    return dict(passed=True, acquisitions=index, retained_grids=existing,
                marine_control_inputs=marine['inputs'], marine_control_source='evidence/fm14/marine_r1/out/MARINE_CONTROLS.json',
                limits='Feature counts are source records intersecting geographic bounding boxes. Clip to the registered metric footprints, check source jurisdiction, dated roles and works before qualification. Marine inputs here are world controls.')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('root','out','work'):
        p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir()
    args.work.mkdir()
    try:
        result=verify(args.root,args.out)
        (args.out/'DATA_INDEX.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
