"""Independent source readback and rectangle oracle for retained landscapes.
REUSE CHECK: saved original TIFF/NPZ inputs, direct array comparisons and
coordinate conversion; does not import the package producer.
"""
from pathlib import Path
import argparse, hashlib, json, sys, traceback
import numpy as np
import rasterio
from pyproj import Transformer, Geod
from scipy.ndimage import label
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
rp=B/'lc12/out/REPORT.json';report=read(rp);rows=[]
for r in report['sources']:
    assert sha(R/r['path'])==r['sha256']
    for inp in r['inputs']:assert sha(R/inp['path'])==inp['sha256']
    with np.load(R/r['path']) as f:s={k:f[k] for k in f.files}
    z=s['height_m'];valid=s['valid'];inputs=[R/i['path'] for i in r['inputs']]
    if r['id']=='nz_southland_downs':
        with np.load(inputs[0]) as f:original=f['height_m']
        original_valid=np.isfinite(original)
        with np.load(inputs[1]) as f:rgba=f['photo_rgba'];photo=rgba[:3].transpose(1,2,0);coverage=rgba[3]==255
    elif r['id']=='uruguay_lomadas':
        with rasterio.open(inputs[0]) as ds:original=ds.read(1);original_valid=ds.read_masks(1)>0
        with np.load(inputs[1]) as f:rgba=f['photo'];photo=rgba[:3].transpose(1,2,0);coverage=rgba[3]==255
    else:
        # Independently map all target cell centres to each original grid.
        original=np.empty(z.shape,dtype=z.dtype);original_valid=np.zeros(z.shape,bool);filled=np.zeros(z.shape,bool)
        photo=np.zeros((*z.shape,3),np.uint8);coverage=np.zeros(z.shape,bool)
        yy,xx=np.indices(z.shape);a,_,c,_,e,f=r['transform'][:6]
        xs=c+(xx+.5)*a;ys=f+(yy+.5)*e
        for n,p in enumerate(inputs[:2]):
            with rasterio.open(p) as ds:
                ci=np.floor((xs-ds.transform.c)/ds.transform.a).astype(int)
                ri=np.floor((ys-ds.transform.f)/ds.transform.e).astype(int)
                inside=(ci>=0)&(ci<ds.width)&(ri>=0)&(ri<ds.height)
                raw=ds.read(1);mask=ds.read_masks(1)>0
                overlap=inside&filled
                assert np.array_equal(original[overlap],raw[ri[overlap],ci[overlap]])
                take=inside&~filled;original[take]=raw[ri[take],ci[take]];original_valid[take]=mask[ri[take],ci[take]]
            with np.load(inputs[2+n]) as im:
                photo[take]=im['photo'][ri[take],ci[take]];coverage[take]=im['coverage'][ri[take],ci[take]]
            filled|=inside
        assert filled.all()
    assert np.array_equal(z,original) and np.array_equal(valid,original_valid)
    assert np.array_equal(s['photo'],photo) and np.array_equal(s['image_coverage'],coverage)
    assert np.isfinite(z[valid]).all()
    assert int(valid.sum())/1600==r['numeric_km2']
    assert int((valid&coverage).sum())/1600==r['image_supported_numeric_km2']
    # Exhaustive row-pair intersections, independent of histogram-stack producer.
    ny,nx=np.array(valid.shape)//40
    coarse=valid[:ny*40,:nx*40].reshape(ny,40,nx,40).all(axis=(1,3));best=0
    for top in range(ny):
        columns=np.ones(nx,bool)
        for bottom in range(top,ny):
            columns &= coarse[bottom]
            ends=np.diff(np.r_[False,columns,False].astype(int))
            widths=np.flatnonzero(ends==-1)-np.flatnonzero(ends==1)
            if widths.size:best=max(best,int(widths.max())*(bottom-top+1))
    assert best==r['largest_complete_rectangle']['area_km2']
    y0,y1,x0,x1=r['largest_complete_rectangle']['bbox_yxyx'];assert valid[y0:y1,x0:x1].all()
    components,n=label(valid,np.ones((3,3),bool));counts=np.bincount(components.ravel())[1:]
    assert int(counts.max())/1600==r['largest_numeric_component_km2'] and n==r['numeric_components']
    # Densified perimeter area for the actual projected rectangle, not a claim
    # that all cells in a partly observed rectangle are qualified land.
    h,w=z.shape;a,_,c,_,e,f=r['transform'][:6]
    corners=[(c,f),(c+w*a,f),(c+w*a,f+h*e),(c,f+h*e)]
    ring=[]
    for p,q in zip(corners,corners[1:]+corners[:1]):
        ring.extend([(p[0]+u*(q[0]-p[0]),p[1]+u*(q[1]-p[1])) for u in np.linspace(0,1,101,endpoint=False)])
    tr=Transformer.from_crs(r['crs_wkt'],'EPSG:4326',always_xy=True)
    lon,lat=tr.transform(*zip(*ring));area,_=Geod(ellps='WGS84').polygon_area_perimeter(lon,lat)
    rows.append(dict(id=r['id'],all_height_cells_exact=True,all_validity_cells_exact=True,all_image_cells_exact=True,
        independent_rectangle_km2=best,rectangle_geodesic_km2=abs(area)/1e6,
        numeric_km2=r['numeric_km2'],image_supported_numeric_km2=r['image_supported_numeric_km2'],
        largest_numeric_component_km2=r['largest_numeric_component_km2'],numeric_components=n))
(O/'REPORT.json').write_text(json.dumps(dict(passed=True,producer_report_sha256=sha(rp),sources=rows,
    scientific_qualification=False,new_admission_km2=0),indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,indent=2))
