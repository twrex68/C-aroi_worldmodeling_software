"""Open the released GIS terrain and restore all four journals from the external production volume."""
import argparse,hashlib,json,os,traceback
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer
from world_model.checkpoint import CheckpointStore
from world_model.completion import canonical_bytes
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[3]

def main(out):
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json');volume=Path(policy['destination'])
    receipt=load_json(HERE/'export_r1/out/PUBLISHED.json')
    manifest=volume/receipt['manifest'];assert file_identity(manifest)['sha256']==receipt['sha256']
    batch=load_json(manifest);spec=batch['files']
    for path,identity in spec.items():assert file_identity(volume/path)==identity
    audit=load_json(volume/'drainage/northern-fjords/authored-junctions/verification.json')
    index={r['plate']:r for r in audit['tiles']}
    recovered=[]
    for item in batch['summary']['spatial_units']:
        tile=index[item['plate']]
        declared.require_inside('lp',tile['native_bbox'],root=Path(os.environ['CEAROI_ROOT']))
        folder=volume/item['restart_journal']
        doc=load_json(folder/'commit-000001.json')
        state=doc['state']
        expected=hashlib.sha256(canonical_bytes(dict(trunk=state['trunk'],branch=state['branch'],controls=state['source_art_candidates_sha256'],code=state['producer_sha256']))).hexdigest()
        assert CheckpointStore(folder,expected,max_blob_bytes=6*1024*1024,max_entries=1).recover()==[doc]
        blob=folder/doc['blob']['path'];local=REPO/tile['blob']
        assert file_identity(blob)==file_identity(local) and file_identity(folder/'commit-000001.json')['sha256']==tile['commit_sha256']
        tpath=volume/item['geo_tiff']
        with np.load(blob,allow_pickle=False) as z,rasterio.open(tpath) as tif:
            assert tif.count==6 and 'Orthographic' in tif.crs.to_wkt() and '10512070' in tif.crs.to_wkt()
            names=('land_height_m','water_surface_m','seabed_m','red_trunk_wet','orange_branch_wet','prior_connected_marine')
            assert tif.descriptions==names and tif.units==('m','m','m','1','1','1')
            for i,k in enumerate(names,1):assert np.array_equal(tif.read(i),z[k].astype(np.float32),equal_nan=True)
            water=tif.read(4).astype(bool)|tif.read(5).astype(bool)
            prior=tif.read(6).astype(bool)
            assert int((water&~prior).sum())==item['original_dry_now_water']
            h,w=tile['shape'];corners=[tif.transform*(c,r) for c,r in [(0,0),(w,0),(w,h),(0,h)]]
            tr=Transformer.from_crs(tif.crs.to_wkt(),'+proj=longlat +R=10512070 +no_defs',always_xy=True)
            lon,lat=tr.transform(*np.asarray(corners).T)
            err=np.max(abs(np.column_stack([lat,lon])-tile['corner_latlon']))
            assert err<1.e-8,err
        recovered.append(dict(plate=item['plate'],geotiff=str(tpath),geotiff_sha256=file_identity(tpath)['sha256'],
                              geographic_corner_max_error_deg=float(err),restart_and_six_raster_bands_exact=True))
    (out/'DISK.json').write_text(json.dumps(dict(status='PASS',release=str(manifest),release_sha256=receipt['sha256'],
                    verified_files=len(spec),components=recovered,original_dry_now_water=audit['original_dry_now_water']),indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8');raise
