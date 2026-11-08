"""Read back bounded delivery batches using the established projected comparator.

REUSE CHECK: projected_source_check v3 proves anchors v7's Point/Area, physical
projection and null paths. This source-specific continuation reads acquired
batches and calls that unchanged sampler. Standard ZIP consolidation preserves
every original byte; it is not a new downloader, terrain producer or GIS reader.
All terrain subclasses require 6-12 separately qualified varied Earth examples;
delivery tiles, source readback and interpolation do not constitute that bank.
"""
import argparse, hashlib, json, os, sys, zipfile
from pathlib import Path
import numpy as np
import rasterio
from pyproj import CRS, Transformer
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import c1_dem_anchors_v8 as A

ap=argparse.ArgumentParser()
for key in ('sources','out'): ap.add_argument('--'+key,required=True)
a=ap.parse_args();cfg=json.loads(Path(a.sources).read_text(encoding='utf-8'))
out=Path(a.out);out.mkdir();sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
# A real <=40-member source must remain bit-exact after the count-bound repair.
prior=Path(a.sources).parent/'projected_sources_20261031_v3'
receipt=json.loads((prior/'READBACK.json').read_text());assert sha(prior/'views.npz')==receipt['payload_sha256']
row=next(v for v in receipt['views'] if v['key']=='national_dtm_0.075')['source']
check,_=A.source_grid(row,18.,.075,{})
with np.load(prior/'views.npz') as saved:assert np.array_equal(check.astype('float32'),saved['national_dtm_0.075'])
arrays={};views=[];groups=[];cache={}
for group in cfg['groups']:
    ident=group['id'];assert ident.replace('_','').isalnum()
    archive=out/(ident+'.zip');members=[];headers=[];batch_records=[];names=set()
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as bundle:
        for batch in group['batches']:
            folder=Path(batch);manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
            rawpath=folder/'raw_gis_assets.zip'
            assert manifest['download_complete'] and sha(rawpath)==manifest['archive_sha256']
            batch_records.append(dict(path=str(folder),manifest_sha256=sha(folder/'manifest.json'),archive_sha256=sha(rawpath)))
            with zipfile.ZipFile(rawpath) as source:
                assert source.testzip() is None
                assert set(source.namelist())=={r['member'] for r in manifest['assets']}
                for row in manifest['assets']:
                    name=row['member'];assert name not in names;names.add(name)
                    raw=source.read(name);assert hashlib.sha256(raw).hexdigest()==row['sha256']
                    with rasterio.io.MemoryFile(raw) as mem:
                        with mem.open() as ds:
                            values=ds.read(1,masked=True);mask=np.ma.getmaskarray(values)
                            assert ds.count==1
                            actual=CRS.from_user_input(ds.crs);declared=CRS.from_epsg(group['epsg'])
                            # Test physical definition and transformation, not CRS text identity.
                            assert actual.is_projected and declared.is_projected
                            assert actual.to_authority(min_confidence=100) is not None
                            assert actual.coordinate_operation.to_json_dict()==declared.coordinate_operation.to_json_dict()
                            assert actual.datum.to_json_dict()['id']==declared.datum.to_json_dict()['id']
                            assert actual.ellipsoid==declared.ellipsoid and actual.prime_meridian==declared.prime_meridian
                            assert {v.direction for v in actual.axis_info}=={'east','north'}
                            assert all(v.unit_name=='metre' for v in actual.axis_info)
                            mapping=Transformer.from_crs(actual,declared,always_xy=True)
                            assert mapping.accuracy==0
                            qx=np.array([ds.bounds.left,ds.bounds.right,ds.bounds.left,ds.bounds.right])
                            qy=np.array([ds.bounds.bottom,ds.bounds.bottom,ds.bounds.top,ds.bounds.top])
                            mx,my=mapping.transform(qx,qy)
                            assert np.array_equal(mx,qx) and np.array_equal(my,qy)
                            cx=(ds.bounds.left+ds.bounds.right)/2;cy=(ds.bounds.bottom+ds.bounds.top)/2
                            tx,ty=Transformer.from_crs(actual,declared,always_xy=True).transform(cx,cy)
                            assert abs(tx-cx)<1e-5 and abs(ty-cy)<1e-5
                            assert np.max(np.abs(np.array(ds.bounds)-row['native_bbox_epsg25830']))<=group['native_step_m']+1e-5
                            assert ds.tags().get('AREA_OR_POINT') in ('Point','Area')
                            assert np.allclose(ds.res,group['native_step_m'],rtol=0,atol=1e-8)
                            assert np.isfinite(values.data[~mask]).all() and (~mask).any()
                            headers.append(dict(member=name,shape=list(values.shape),pixels=int(values.size),invalid=int(mask.sum()),crs=str(ds.crs),registration=ds.tags()['AREA_OR_POINT'],resolution=list(ds.res),bounds=list(ds.bounds),transform=list(ds.transform),units=ds.units,nodata=ds.nodata,range_m=[float(values.min()),float(values.max())],request=row))
                            members.append(dict(member=name,sha256=row['sha256'],crs=str(ds.crs),registration=ds.tags()['AREA_OR_POINT']))
                    bundle.writestr(name,raw)
    assert len(members)==group['expected_delivery_tiles']
    with archive.open('r+b') as stream:stream.flush();os.fsync(stream.fileno())
    # Independent assembled ZIP hashes; acquired source batches remain untouched.
    with zipfile.ZipFile(archive) as saved:
        assert saved.testzip() is None and set(saved.namelist())==names
        for row in members:assert hashlib.sha256(saved.read(row['member'])).hexdigest()==row['sha256']
    source=dict(id=ident,format='gdal_average_geotiff_zip',mosaic_before_average=True,path=str(archive.resolve()),sha256=sha(archive),centre_wgs84=group['centre_wgs84'],vertical_datum=group['vertical_datum'],members=members)
    for step in (.03125,.075,.25):
        z,geo=A.source_grid(source,18.,step,cache);key=ident+'_'+str(step)
        arrays[key]=z.astype('float32');views.append(dict(key=key,source=source,geometry=geo))
    groups.append(dict(id=ident,source=source,batches=batch_records,headers=headers,total_native_pixels=sum(r['pixels'] for r in headers),invalid_native_pixels=sum(r['invalid'] for r in headers),native_units_from_header=sorted(set(str(r['units']) for r in headers))))
    print(ident,len(members),'complete projected views',flush=True)
path=out/'views.npz'
with path.open('xb') as stream:np.savez_compressed(stream,**arrays);stream.flush();os.fsync(stream.fileno())
with np.load(path,allow_pickle=False) as saved:
    assert set(saved.files)==set(arrays)
    for key,z in arrays.items():assert np.array_equal(saved[key],z)
receipt=dict(status='SOURCE_READBACK_NOT_BANK_ADMISSION',groups=groups,views=views,payload_sha256=sha(path),configuration_sha256=sha(a.sources),producer_sha256=sha(A.__file__),checker_sha256=sha(__file__),qualified_bank=False,limitations=['No local accuracy certification inferred from grid spacing.','Native overlap consistency and imagery/subclass suitability require separate review.','Bank admission and fine-terrain generation remain pending.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as stream:json.dump(receipt,stream,indent=2);stream.flush();os.fsync(stream.fileno())
