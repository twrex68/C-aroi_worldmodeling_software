"""Independent role-package custody and native imagery registration checks.
REUSE CHECK: direct original-coordinate indexing, discrete-disk masks and saved
provider footprints. Does not import either producer or classify terrain.
"""
from pathlib import Path
from decimal import Decimal
import argparse,hashlib,json,sys,traceback
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import binary_dilation
from pyproj import Transformer
from PIL import Image
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
rp=B/'rr12/out/REPORT.json';report=read(rp);rows=[]
oldrows=read(B/'lc12/out/REPORT.json')['sources']
for r in report['sources']:
    assert sha(R/r['package']['path'])==r['package']['sha256']
    with np.load(R/r['package']['path']) as f:s={k:f[k] for k in f.files}
    for i in r['inputs']:assert sha(R/i['path'])==i['sha256']
    yy,xx=np.indices(s['valid'].shape);t=Affine(*r['transform'][:6]);xs=t.c+(xx+.5)*25;ys=t.f-(yy+.5)*25
    expected=np.zeros(s['height_m'].shape,s['height_m'].dtype);valid=np.zeros(s['valid'].shape,bool);photo=np.zeros_like(s['photo']);coverage=np.zeros_like(valid)
    old=next(x for x in oldrows if x['id']==r['id']);ot=Affine(*old['transform'][:6])
    with np.load(R/old['path']) as f:
        ci=np.floor((xs-ot.c)/25).astype(int);ri=np.floor((ot.f-ys)/25).astype(int)
        take=(ci>=0)&(ci<f['height_m'].shape[1])&(ri>=0)&(ri<f['height_m'].shape[0])
        expected[take]=f['height_m'][ri[take],ci[take]];valid[take]=f['valid'][ri[take],ci[take]]
        photo[take]=f['photo'][ri[take],ci[take]];coverage[take]=f['image_coverage'][ri[take],ci[take]]
    with rasterio.open(R/r['inputs'][1]['path']) as ds:
        ci=np.floor((xs-ds.transform.c)/25).astype(int);ri=np.floor((ds.transform.f-ys)/25).astype(int)
        take=(ci>=0)&(ci<ds.width)&(ri>=0)&(ri<ds.height);a=ds.read(1);v=ds.read_masks(1)>0
        assert np.array_equal(expected[take&valid],a[ri[take&valid],ci[take&valid]])
        expected[take]=a[ri[take],ci[take]];valid[take]=v[ri[take],ci[take]]
    with np.load(R/r['inputs'][2]['path']) as f:photo[take]=f['photo'][ri[take],ci[take]];coverage[take]=f['coverage'][ri[take],ci[take]]
    assert np.array_equal(s['height_m'],expected) and np.array_equal(s['valid'],valid)
    assert np.array_equal(s['photo'],photo) and np.array_equal(s['image_coverage'],coverage)
    def dilate(a,n):
        y,x=np.mgrid[-n:n+1,-n:n+1];return binary_dilation(a,structure=x*x+y*y<=n*n)
    hold=dilate(s['standingwater']|s['wetland']|s['nonpositive'],6)|dilate(s['roadlink']|s['manual'],4)|s['missing_image']
    assert np.array_equal(s['quality_hold'],hold&valid)
    candidate=valid&coverage&~hold;assert np.array_equal(candidate,s['candidate_landscape'])
    assert int(candidate.sum())/1600==r['candidate_landscape_km2']
    reported_cells=[Decimal(str(v['candidate_km2']))*1600 for v in r['role_stats'].values()]
    assert all(n==int(n) for n in reported_cells) and sum(reported_cells)==int(candidate.sum())
    for code,v in r['role_stats'].items():assert Decimal(str(v['candidate_km2']))*1600==int((candidate&(s['role']==int(code))).sum())
    assert np.all(s['role'][~valid]==0) and np.all(s['role'][valid]>0)
    rows.append(dict(id=r['id'],all_height_cells_exact=True,all_image_cells_exact=True,quality_hold_independent_disk_check=True,
        numeric_km2=int(valid.sum())/1600,candidate_km2=int(candidate.sum())/1600,meets_size_screen=1000<=int(candidate.sum())/1600<=5000,
        quality_reasons_overlap_km2={k:int((s[k]&valid).sum())/1600 for k in ('standingwater','wetland','roadlink','manual','nonpositive','missing_image')}))
im=read(B/'ri12r2/out/REPORT.json')['image'];modern=report['southland'];assert sha(R/im['path'])==im['sha256']
raw=np.asarray(Image.open(R/im['path']).convert('RGBA'));it=Affine(*im['transform'][:6]);t=Affine(*modern['transform'][:6])
with np.load(R/modern['package']['path']) as f:photo=f['photo'];coverage=f['image_coverage']
tr=Transformer.from_crs(modern['crs_wkt'],2193,always_xy=True);different=0;outside=0;unexplained=0
for y0 in range(0,2000,100):
    yy,xx=np.mgrid[y0:y0+100,0:2000];x,y=tr.transform(t.c+(xx+.5)*25,t.f-(yy+.5)*25)
    ci=np.floor((x-it.c)/it.a).astype(int);ri=np.floor((it.f-y)/it.a).astype(int)
    assert np.all((ci>=1)&(ci<3999)&(ri>=1)&(ri<3999))
    exact=raw[ri,ci,:3];target=photo[y0:y0+100];bad=np.any(exact!=target,axis=2);different+=int(bad.sum())
    if bad.any():
        found=np.zeros(bad.shape,bool)
        for dy in (-1,0,1):
            for dx in (-1,0,1):found|=np.all(raw[ri+dy,ci+dx,:3]==target,axis=2)
        unexplained+=int((bad&~found).sum())
    assert np.array_equal(coverage[y0:y0+100],raw[ri,ci,3]==255)
assert unexplained==0
fp=read(R/im['footprint_catalogue']['path']);assert not fp.get('exceededTransferLimit',False)
shapes=[]
for f in fp['features']:
    assert f['attributes']['DateCaptured'] in im['dates'];g=dict(type='Polygon',coordinates=f['geometry']['rings'])
    shapes.append((transform_geom(4326,modern['crs_wkt'],g),1))
catalog_cover=rasterize(shapes,out_shape=(2000,2000),transform=t,dtype='uint8').astype(bool)
np.savez_compressed(O/'southland_dated_coverage.npz',catalogue=catalog_cover,image=coverage)
result=dict(passed=True,producer_report_sha256=sha(rp),sources=rows,
    southland=dict(registered_opaque_km2=int(coverage.sum())/1600,catalogue_supported_km2=int((coverage&catalog_cover).sum())/1600,
        native_crs=2193,dated_footprints=len(fp['features']),dates=im['dates'],direct_nearest_exact_pixels=4000000-different,
        total_pixels=4000000,one_native_pixel_neighbour_differences=different,unexplained_registration_pixels=unexplained,
        note='Any nearest-neighbour disagreement is bounded to one 13.1875 m source-image pixel; no height change.'),
    scientific_qualification=False,new_admission_km2=0)
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
