"""Prove unique eastern land and the northern river footprint before increasing the regional totals."""
import csv
import os
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

EV=Path(__file__).resolve().parents[1]
PREV='restart/whole-LP/catalog-9db11b41cf5f/BUILD.json'
HIST='restart/whole-LP/catalog-1401e5246d26/BUILD.json'
TOL=1.e-10

def rectangle(ds):
    assert ds.crs.is_geographic and ds.transform.a>0 and ds.transform.e<0 and not ds.transform.b and not ds.transform.d
    return tuple(ds.bounds)

def common(a,b):
    l,s,r,n=max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3])
    return (l,s,r,n) if r-l>TOL and n-s>TOL else None

def run(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    past=load_json(store/PREV);hist=load_json(store/HIST)
    old=load_json(EV/'le34/verify_r4/out/VERIFIED.json')
    fitted=load_json(EV/'le34/audit_r1/out/VERIFIED.json')
    final=load_json(EV/'ec35/verify_r5/out/VERIFIED.json')
    def verified(name,identity):
        assert file_identity(store/name)==identity,name
        return load_json(store/name)
    def source(doc,name):
        assert file_identity(store/name)==doc['files'][name],name
        return store/name
    rects={};sites={};counts=Counter();areas=Counter()
    def register(site,block,num,area,charts):
        assert site not in sites and charts
        for chart in charts:
            assert chart not in rects
            with rasterio.open(store/chart) as ds:
                box=rectangle(ds)
                for other,b in rects.items():
                    assert common(box,b) is None,(chart,other)
                rects[chart]=box
        sites[site]=dict(block=block,dry_samples=num,dry_area_km2=area,terrain=charts)
        counts[block]+=num;areas[block]+=area
    for name,ident in old['source_manifests'].items():
        manifest=verified('releases/'+name,ident)
        for row in load_json(source(manifest,manifest['summary']['catalog'])):
            site=row['tile'].rsplit('-',1)[-1]
            if site in old['held']:continue
            source(manifest,row['terrain'])
            register(site,row['block'],row['dry_samples'],row['dry_area_km2'],[row['terrain']])
    assert len(sites)==old['installed']
    for key,row in fitted['complete'].items():
        source(verified('releases/'+row['source_manifest'],fitted['manifests'][row['source_manifest']]),row['terrain'])
        register(key.rsplit('-',1)[-1],row['block'],row['samples'],row['area_km2'],[row['terrain']])
    for key,row in final['complete'].items():
        m=verified('releases/'+row['manifest'],row['manifest_identity'])
        paths=[c['terrain'] for c in row['charts']]
        for path in paths:source(m,path)
        register(row['site'],row['block'],row['samples'],row['area_km2'],paths)
    assert len(sites)==197 and sum(counts.values())==40532096 and len(rects)==202
    # Earlier plain parcels on every other side were checked by their exact extents.
    old_count=0
    for k,summary in past['build_summaries'].items():
        if not k.startswith(('plain-interior-v2-la33-','plain-interior-v2-ln33-','coastal-plain-','coastal-catchments-','inland-plain-42-19-')): continue
        name=summary.get('catalog')
        if not name:continue
        m=verified(past['releases'][k]['file'],{f:past['releases'][k][f] for f in ('bytes','sha256')})
        for row in load_json(source(m,name)):
            with rasterio.open(store/row['terrain']) as ds:
                box=rectangle(ds)
                assert all(common(box,v) is None for v in rects.values()),row['terrain']
                old_count+=1
    assert old_count>=586
    # Account for all pre-existing non-plain terrain selected by the historical catalogue.
    special=[];historic_zero=[]
    for name,s in hist['build_summaries'].items():
        if name.startswith(('coastal-catchments-','coastal-plain-','inland-plain-42-19-')):continue
        if 'static_wet_atlas' in s and Path(hist['current_fjord_terrain_release']).stem!=name:continue
        if name in ('24-74-coast-001','24-74-inland-bank-001'):
            mf=load_json(store/'releases'/(name+'.json'))
            for p in mf['files']:
                if p.startswith('terrain/') and p.endswith('.tif'):
                    with rasterio.open(source(mf,p)) as ds:
                        for chart,b in rects.items():
                            intersection=common(rectangle(ds),b)
                            if intersection:
                                from rasterio.windows import from_bounds,Window
                                w=from_bounds(*intersection,transform=ds.transform)
                                left,top=int(np.floor(w.col_off+1e-7)),int(np.floor(w.row_off+1e-7))
                                right,bottom=int(np.ceil(w.col_off+w.width-1e-7)),int(np.ceil(w.row_off+w.height-1e-7))
                                z=ds.read(1,window=Window(left,top,right-left,bottom-top),masked=True)
                                assert not np.any(np.isfinite(z.filled(np.nan))),(p,chart)
                    special.append(p)
        elif 'dry_area_by_block_km2' in s:
            assert not set(counts).intersection(s['dry_area_by_block_km2']),name
            historic_zero.append(name)
    hill=load_json(EV/'hr33/check_r1/out/CHECK.json')
    assert not set(hill['physical_blocks']).intersection(counts)
    # Compare every dry cell of the existing east-arm banks using its geographic edges.
    mf=load_json(store/'releases/northeastern-river-dry-banks-v1.json')
    wm=load_json(store/'releases/northeastern-lake-to-existing-estuary-50m-v1.json')
    def payload(doc,suffix):return source(doc,next(p for p in doc['files'] if p.endswith(suffix)))
    with np.load(payload(wm,'/terrain-controls.npz')) as f:
        sy,sx=f['native_subdivisions'];lat=float(f['latitude_at_y0']);lon=float(f['longitude_at_x0']);dy=float(f['dlat_deg']);dx=float(f['dlon_deg'])
    with np.load(payload(mf,'/banks.npz')) as f:
        coords=f['coords'];n,y,x=np.nonzero(np.isfinite(f['height']))
    yy=lat-(coords[n,0]*sy+y-sy//2)*dy
    xx=lon+(coords[n,1]*sx+x-sx//2)*dx
    for chart,(l,s,r,t) in rects.items():
        assert not np.any((xx+dx/2>l+TOL)&(xx-dx/2<r-TOL)&(yy+dy/2>s+TOL)&(yy-dy/2<t-TOL)),chart
    north=load_json(EV/'nr34/maskcheck_r1/out/CHECK.json')
    census=load_json(EV/'nr34/census_r4/out/CENSUS.json')
    assert census['status']==north['status']=='PASS'
    assert all(i['native_hits']==0 for i in census['plain_owner_windows'].values())
    assert all(v['prior_dry_in_blocks']==0 for v in census['older_zero_coverage_catalogs'].values())
    # The checked geographic survey covers the original eastern parcels, including
    # the five repaired edge pieces which are subsets of those parcel reservations.
    with (store/past['land_coverage_table']).open(encoding='utf-8',newline='') as f:
        prior={r['block']:int(r['distinct_50m_dry_samples']) for r in csv.DictReader(f)}
    northern={k:v['dry'] for k,v in north['physical_blocks'].items() if v.get('dry',{}).get('samples',0)}
    assert not any(prior[k] for k in northern)
    assert not set(northern).intersection(counts),set(northern).intersection(counts)
    write(args.out/'OWNERSHIP.json',dict(status='PASS',registry=declared.record()['registry_sha256'],sites=sites,
        earlier_plain_charts=old_count,additional_historical_charts=special,additional_historical_releases=historic_zero,
        prior_northeastern_bank_cells=len(n),eastern_charts=len(rects),dry_samples_by_block=counts,dry_area_by_block=areas,
        northern_arm=northern,northern_terrain=north['recommended_vrt'],north_release=north['release'],north_census=file_identity(EV/'nr34/census_r4/out/CENSUS.json'),
        reserved_river='24/74'))

if __name__=='__main__':dispatch(run)
