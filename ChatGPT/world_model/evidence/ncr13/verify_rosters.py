"""Independent saved raster/geometry/roster check; no producer helpers imported."""
from pathlib import Path
import argparse,json,hashlib,sys,traceback,math,struct
import numpy as np
import rasterio
from pyproj import Geod

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    ap=argparse.ArgumentParser()
    for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.work.mkdir();a.out.mkdir();base=a.root/'ChatGPT/world_model/evidence/ncr13'
    sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
    ctl=read(base/'CONTROL.json');screen=read(base/'screen_r1/out/SCREENED_GRIDS.json');observations=[]
    for r in screen['items']:
        source=a.root/r['grid'];assert sha(source)==r['grid_sha256'];assert sha(a.root/r['readback_path'])==r['readback_sha256']
        with rasterio.open(source) as ds:
            raw=ds.read(1,masked=True);z=np.asarray(raw.filled(np.nan),dtype=np.float64)
            valid=~np.ma.getmaskarray(raw)&np.isfinite(z)&~np.isin(z,[-9999.,-32768.,-32767.])
            assert list(ds.transform)==r['source_transform'] and list(z.shape)==r['source_shape']
            assert ds.crs.to_string()==r['crs']
        f=r['block_factor'];h,w=r['coarse_shape'];ny,nx=h*f,w*f
        # Integral rectangles instead of the writer's reshape/block averaging.
        def rectangles(v):
            integral=np.pad(v[:ny,:nx],((1,0),(1,0))).cumsum(0).cumsum(1)
            return integral[f::f,f::f]-integral[:-f:f,f::f]-integral[f::f,:-f:f]+integral[:-f:f,:-f:f]
        count=rectangles(valid.astype(np.int64));good=count==f*f
        sums=rectangles(np.where(np.isfinite(z),z,0))
        with np.load(a.root/r['coarse_path']) as d:
            assert sha(a.root/r['coarse_path'])==r['coarse_sha256']
            assert np.array_equal(good,d['numeric_complete'])
            error=float(np.max(np.abs(d['height_m'][good].astype(float)-sums[good]/(f*f))))
            assert error<0.002,(r['retained_id'],error)
        observations.append(dict(id=r['retained_id'],complete_blocks=int(good.sum()),max_float32_mean_error_m=error,
            raw_exact_zero_cells=int(np.count_nonzero(valid&(z==0))),raw_numeric_cells=int(valid.sum()),
            raw_flat_zero_interpretation='Unresolved water/fill/true zero; numerical zero is not an eligible-ground classification'))
    geod=Geod(ellps='WGS84');areas=[]
    for g in screen['proposed_geometries']:
        lat,lon=g['centre_latlon']
        for role in ('study','context'):
            data=g[role];half=data['width_km']*500;coords=data['outline_lonlat'];assert len(coords)==100
            for i,(x,y) in enumerate(coords):
                az,_,distance=geod.inv(lon,lat,x,y);east=distance*math.sin(math.radians(az));north=distance*math.cos(math.radians(az))
                assert abs(max(abs(east),abs(north))-half)<0.0001,(g['candidate_id'],role)
            # Triangulation from centre checks the saved polygon area independently of its boundary summation.
            total=0
            for (x,y),(xx,yy) in zip(coords,coords[1:]+coords[:1]):
                ar,_=geod.polygon_area_perimeter([lon,x,xx],[lat,y,yy]);total+=abs(ar)
            assert abs(total/1e6-data['geodesic_area_km2'])<1e-6
        assert 1000<=g['study']['geodesic_area_km2']<=5000
        areas.append(g['study']['geodesic_area_km2'])
    pagechecks=[];allids=[]
    for folder in sorted((base/'plates_r1/out').iterdir()):
        if not folder.is_dir():continue
        r=read(folder/'RENDER.json');cat=read(a.root/r['catalogue_path']);assert sha(a.root/r['catalogue_path'])==r['catalogue_sha256']
        bank=r['bank_id'];assert sha(base/'signatures'/bank/'SIGNATURE.md')==r['signature_sha256']==ctl['accepted_signatures'][bank]['signature_sha256']
        cs=cat['candidates'];assert len(cs)==r['candidate_count']==15;assert [c['number'] for c in cs]==list(range(1,16))
        assert all(c['eligible_area_km2'] is None for c in cs)
        assert 7<=len([c for c in cs if c['proposed_status']=='preferred'])<=15
        assert len(r['thumbnail_data'])==4 and [x['candidate_id'] for x in r['thumbnail_data']]==cat['thumbnails']
        assert all(not c for c in [r['qualified'],r['author_approved']])
        p=a.root/r['image_path'];assert sha(p)==r['image_sha256'];header=p.read_bytes()[:24]
        assert header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:24])==(3600,2600)
        assert p.stat().st_size==r['image_bytes']<=10000000
        assert sum('Approve this proposed bank roster' in t[0] for t in r['text_boxes'])==1
        for text,box in r['text_boxes']:assert 0<=box[0]<box[2]<3600 and 0<=box[1]<box[3]<2600
        pagechecks.append(dict(bank_id=bank,rows=len(cs),png_sha256=sha(p),bytes=p.stat().st_size));allids+= [c['candidate_id'] for c in cs]
    assert len(pagechecks)==11 and len(allids)==165 and len(observations)==29
    source_review=read(base/'VISUAL_REVIEW.json');assert set(source_review['banks'])=={p['bank_id'] for p in pagechecks}
    for p in base.glob('*_owner.result.json'):
        r=read(p);assert r['accounting']['active_processes']==0 and r['exit_code']==0
    result=dict(passed=True,source_grids=observations,proposed_study_count=len(areas),study_area_range_km2=[min(areas),max(areas)],pages=pagechecks,
       qualified_examples=0,new_terrain_attempts=0,new_fine_download_bytes=0,screening_transfer_bytes=ctl['screening_transfer_bytes'],
       independent_checks=['all complete block masks via integral counts','all complete coarse heights via integral sums','geodesic radial square boundary','triangle-fan ellipsoidal area','11 image hashes/dimensions and all165 table identities'],
       limitations=['No numerical class envelope or source qualification','No pixel-exact re-render comparison requested','Raw zeros need independent water/fill classification'])
    (a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
