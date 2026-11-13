"""Screen retained grids only; no source qualification, network or terrain generation.

REUSE CHECK: district_snapshot_r7 records the selected immutable readbacks;
district_cog_samples_20261111_r8 owns acquisition and is not rerun here.
Reuse district_descriptors block_mean, _inner, _slope_fields and _blocks for
complete numeric support. Its qualified consumer remains unchanged: these
coarse raw-context diagnostics never enter a bank envelope. Reuse rasterio
registration and the established owned_process_v3 launch, without new APIs.
"""
from pathlib import Path
import argparse, hashlib, json, math, sys, traceback
import numpy as np
import rasterio
from pyproj import Transformer, Geod, CRS
from world_model.district_descriptors import block_mean, _inner, _slope_fields, _blocks

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def quantiles(v):
    return np.percentile(v,[5,50,95]).tolist() if v.size else None

def geographic_outline(transformer, bounds):
    x0,y0,x1,y1 = bounds
    points = []
    for start,end in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        for t in np.linspace(0,1,26)[:-1]:
            points.append(transformer.transform(start[0]+t*(end[0]-start[0]),start[1]+t*(end[1]-start[1])))
    area,_ = Geod(ellps='WGS84').polygon_area_perimeter(*zip(*points))
    return points,abs(area)/1e6

def main():
    ap=argparse.ArgumentParser()
    for k in ('root','work','out','manifest'):
        ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args()
    a.work.mkdir(exist_ok=False)
    a.out.mkdir(exist_ok=False)
    sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
    plan=read(a.manifest)
    assert plan['screening_only'] is True and plan['download_bytes']==0
    ctl=read(a.root/plan['control_path'])
    for bank,digest in plan['signature_hashes'].items():
        p=a.root/'ChatGPT/world_model/evidence/ncr13/signatures'/bank/'SIGNATURE.md'
        assert sha(p)==digest==ctl['accepted_signatures'][bank]['signature_sha256']
    results=[]
    for item in plan['items']:
        p=a.root/item['grid']
        rp=a.root/item['readback_path']
        assert p.is_file() and sha(p)==item['grid_sha256'],str(p)
        assert sha(rp)==item['readback_sha256'],str(rp)
        original=read(rp)
        with rasterio.open(p) as ds:
            t=ds.transform
            assert ds.count==1 and ds.crs.is_projected and ds.crs.linear_units in ('metre','meter')
            assert t.a>0 and t.e==-t.a and t.b==t.d==0
            observed=ds.read(1,masked=True)
            z=np.asarray(observed.filled(np.nan),dtype=np.float64)
            original_numeric=~np.ma.getmaskarray(observed)&np.isfinite(z)
            assert int(original_numeric.sum())==original['valid_cells'],item['retained_id']
            suspect=original_numeric&np.isin(z,[-9999.0,-32768.0,-32767.0])
            valid=original_numeric&~suspect
            bounds=list(ds.bounds)
            crs=ds.crs.to_string()
            outline,geodesic_area=geographic_outline(Transformer.from_crs(ds.crs,4326,always_xy=True),bounds)
            source_shape=list(z.shape)
        factor=max(1,int(math.ceil(200.0/t.a)))
        coarse,complete,_=block_mean(z,valid,factor)
        spacing=float(t.a*factor)
        assert complete.any() and min(coarse.shape)>=3
        safe=np.where(complete,coarse,np.nan)
        gx,gy=_slope_fields(safe,spacing)
        slope=np.degrees(np.arctan(np.hypot(gx,gy)))
        slope_good=_inner(complete)&np.isfinite(slope)
        relief={}
        for width_m in (1000.0,4000.0):
            ratio=width_m/spacing
            if not ratio.is_integer():
                relief[str(int(width_m))]=dict(status='unavailable_noninteger_complete_blocks')
                continue
            values,_,_= _blocks(safe,complete,int(ratio))
            spans=np.ptp(values,axis=1) if len(values) else np.empty(0)
            relief[str(int(width_m))]=dict(complete_blocks=int(len(values)),range_p05_p50_p95_m=quantiles(spans))
        op=a.out/(item['retained_id']+'.npz')
        np.savez_compressed(op,height_m=coarse.astype(np.float32),numeric_complete=complete)
        with np.load(op) as f:
            assert np.array_equal(f['height_m'],coarse.astype(np.float32),equal_nan=True)
            assert np.array_equal(f['numeric_complete'],complete)
        # Direct original-cell witness is independent of the shared block helper.
        positions=np.argwhere(complete)
        witnesses=[]
        for r,c in positions[np.linspace(0,len(positions)-1,min(9,len(positions)),dtype=int)]:
            raw=z[r*factor:(r+1)*factor,c*factor:(c+1)*factor]
            expected=sum(float(v) for v in raw.ravel())/(factor*factor)
            assert abs(float(coarse[r,c])-expected)<1e-7
            witnesses.append(dict(row=int(r),column=int(c),direct_mean_m=expected))
        r=dict(retained_id=item['retained_id'],grid=item['grid'],grid_sha256=item['grid_sha256'],readback_path=item['readback_path'],readback_sha256=item['readback_sha256'],
            coarse_path=op.relative_to(a.root).as_posix(),coarse_sha256=sha(op),crs=crs,source_transform=list(t),source_shape=source_shape,
            source_spacing_m=float(t.a),display_analysis_spacing_m=spacing,block_factor=factor,coarse_shape=list(coarse.shape),
            original_numeric_cells=int(original_numeric.sum()),suspect_unmasked_sentinel_cells=int(suspect.sum()),
            source_valid_cells=int(valid.sum()),source_total_cells=int(valid.size),complete_coarse_cells=int(complete.sum()),
            source_bounds_projected=bounds,source_outline_lonlat=outline,source_rectangle_geodesic_km2=geodesic_area,
            source_numeric_projected_km2=float(valid.sum()*t.a*t.a/1e6),numeric_elevation_p05_p50_p95_m=quantiles(coarse[complete]),
            numeric_slope_p05_p50_p95_deg=quantiles(slope[slope_good]),slope_complete_stencils=int(slope_good.sum()),
            coarse_nonoverlap_relief=relief,witnesses=witnesses,qualified=False,eligible_area_km2=None,core_area_km2=None,
            role='unclassified retained context; no district-core assignment',water_mask=None,works_mask=None,canopy_mask=None,
            screening_mask_rule='original numeric mask minus explicit -9999/-32768/-32767 suspect codes for display only; unresolved codes hold qualification',
            limitations=original.get('limitations',[])+['Numeric support can include water, canopy and works; no eligibility admission.',
            '200 m or coarser exact block means for ordinal screening only; not 50 m generator targets.',
            'Projected distances and source-grid area are diagnostics; geographic rectangle area is separately measured.',
            'District-specific structural/shore/fan measurements, dated imagery and core/context delineation remain open.'])
        results.append(r)
        (a.out/'SCREENED_GRIDS.json').write_text(json.dumps(dict(screening_only=True,items=results,completed=False),indent=2)+'\n',encoding='utf-8')
    proposals=[]
    for spec in plan['catalogues']:
        cp=a.root/spec['path']
        assert sha(cp)==spec['sha256']
        catalogue=read(cp)
        for candidate in catalogue['candidates']:
            lat,lon=map(float,candidate['centre_latlon'])
            assert -90<lat<90 and -180<=lon<=180
            local=CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m')
            reverse=Transformer.from_crs(local,4326,always_xy=True)
            outlines={}
            for role in ('study','context'):
                width=float(candidate[role+'_width_km'])*1000.0
                assert 1000<width<=100000
                polygon,area=geographic_outline(reverse,[-width/2,-width/2,width/2,width/2])
                outlines[role]=dict(outline_lonlat=polygon,geodesic_area_km2=area,width_km=width/1000)
            retained=next((r for r in results if r['retained_id']==candidate['candidate_id']),None)
            if retained:
                project=Transformer.from_crs(4326,retained['crs'],always_xy=True)
                left,_,_,top=retained['source_bounds_projected']
                step=retained['display_analysis_spacing_m']
                for role in ('study','context'):
                    xy=[project.transform(lon,lat) for lon,lat in outlines[role]['outline_lonlat']]
                    outlines[role]['coarse_pixel_edges']=[[(x-left)/step,(top-y)/step] for x,y in xy]
            proposals.append(dict(bank_id=catalogue['bank_id'],candidate_id=candidate['candidate_id'],centre_latlon=[lat,lon],
                geometry='WGS84 ellipsoidal local azimuthal equidistant square, sides aligned to true north at centre; proposal only',
                footprint_change_from_retained=candidate['footprint_change_from_retained'],**outlines,
                sample_area_screen=1000<=outlines['study']['geodesic_area_km2']<=5000,eligible_area_km2=None))
    codes={str(Path(__file__).relative_to(a.root)):sha(Path(__file__)),
        'ChatGPT/world_model/district_descriptors.py':sha(a.root/'ChatGPT/world_model/district_descriptors.py')}
    output=dict(screening_only=True,completed=True,items=results,proposed_geometries=proposals,manifest_sha256=sha(a.manifest),code_identities=codes,download_bytes=0,new_layouts=0,terrain_attempts=0)
    (a.out/'SCREENED_GRIDS.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    assert len(read(a.out/'SCREENED_GRIDS.json')['items'])==len(plan['items'])

if __name__=='__main__':
    main()
