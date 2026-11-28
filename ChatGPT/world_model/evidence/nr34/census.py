"""Compare the finished footprint to current terrain owners and measure the saved centerline grade."""
import csv
import os
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer
from scipy.spatial import cKDTree
from rasterio.windows import Window
from world_model.obligations import declared
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EV=HERE.parent


def main(args):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(POLICY)['destination']);pub=load_json(sorted(HERE.glob('export_r*/out/PUBLISHED.json'))[-1])
    sub=pub['vrt'].split('/',1)[1].rsplit('/',1)[0]
    with np.load(store/f'restart/{sub}/terrain.npz') as f:
        p=f['coords'];z=f['ground_or_bed_m'];w=f['stage_m'];div=f['subdivisions'];lat,lon,dlat,dlon=f['transform']
        lake_center=f['lake_wet'][:,div[0]//2,div[1]//2];sea_center=f['sea_wet'][:,div[0]//2,div[1]//2]
    with np.load(store/f'drainage/{sub}/fitted-grade.npz') as f:
        line=f['yx'];s=f['measure'];i0,i1=f['shore_idx'];grade=f['water']
    wet=np.isfinite(w);dry=np.isfinite(z)&~wet;lo=p.min(axis=0);hi=p.max(axis=0)+1
    ids=np.full(hi-lo,-1,np.int32);ids[tuple((p-lo).T)]=np.arange(len(p))
    dx=lambda points:(points-lo+.5)*div
    def samples(st):
        yx=np.stack([np.interp(st,s,c) for c in line.T],axis=1)
        g=np.floor(dx(yx)).astype(int);k=ids[tuple((g//div).T)];assert (k>=0).all()
        return w[k,g[:,0]%div[0],g[:,1]%div[1]]
    latr=np.radians(lat+line[i0:i1+1,0]*dlat);lonr=np.radians(lon+line[i0:i1+1,1]*dlon)
    a=np.sin(np.diff(latr)/2.)**2+np.cos(latr[:-1])*np.cos(latr[1:])*np.sin(np.diff(lonr)/2.)**2
    meters=2.*10512070.*np.arcsin(np.sqrt(a));physical_length_km=float(meters.sum()/1000.)
    measurements={}
    for dt in (10.,50.,100.,1000.):
        st=np.r_[np.arange(0.,s[i1],dt),s[i1]];levels=samples(st)
        assert np.isfinite(levels).all()
        diff=np.diff(levels)
        measurements[str(int(dt))]=dict(intervals=len(diff),uphill_intervals=int((diff>1.e-9).sum()),largest_rise_m=float(max(0.,diff.max())),
                         smallest_fall_m=float(-np.max(diff)),largest_fall_m=float(-np.min(diff)),start_m=float(levels[0]),end_m=float(levels[-1]))
        if dt>=1000:assert (diff<=1.e-9).all(),(dt,diff.max())
    old_catalogs={}
    for ix in sorted((store/'releases').glob('build-catalog-*.json')):
        a=load_json(ix);name=next(k for k in a['files'] if k.endswith('/land-coverage.csv'))
        assert file_identity(store/name)==a['files'][name]
        with (store/name).open(encoding='utf-8-sig',newline='') as f:
            existing={r['block']:int(r['distinct_50m_dry_samples']) for r in csv.DictReader(f) if r['block'] in pub['physical_blocks']}
        value=sum(existing.values())
        if value:continue
        old_catalogs[ix.name]=dict(tested_blocks=len(existing),prior_dry_in_blocks=value)
    assert old_catalogs
    planned={}
    for path in ('cj30/survey_r2','nj30/survey_r1','la33/survey_r1','ln33/survey_r1','le34/survey_r1'):
        src=EV/path/'out/CONTACTS.json';regions=load_json(src)['contacts'];hits=0
        for r in regions:
            a,b,c,d=r.get('owner_box',r.get('owner'));hits+=int((((p[:,0]>=a)&(p[:,0]<c)&(p[:,1]>=b)&(p[:,1]<d))).sum())
        assert hits==0,(path,hits)
        planned[path]=dict(owner_boxes=len(regions),native_hits=hits,source=file_identity(src))
    plain={}
    for path in (store/'releases').glob('*.json'):
        if not path.name.startswith(('plain-interior-','coastal-plain-','coastal-catchments-','inland-plain-42-19-','lp-d111-')):continue
        a=load_json(path)['summary'];stats=a.get('dry_samples_by_block',a.get('dry_by_block',{}))
        if not stats:continue
        diff=set(stats).intersection(pub['physical_blocks'])
        assert not diff,(path,diff)
        plain[path.name]=0
    # Project the new cells to the current LCC fjord mosaic. Work only inside
    # source-tile windows that can actually intersect a full native owner cell.
    latest=max((store/'releases').glob('northern-fjords-v5-*.json'),key=lambda v:v.stat().st_mtime_ns)
    master=load_json(latest);vrt=next(k for k in master['files'] if k.endswith('.vrt'))
    assert file_identity(store/vrt)==master['files'][vrt]
    def leaf_bounds(path,ox=0,oy=0,seen=()):
        if path in seen:raise ValueError('Cyclic VRT')
        layer=ET.parse(path).getroot().find('VRTRasterBand')
        for src in layer:
            link=src.find('SourceFilename');dest=src.find('DstRect');piece=src.find('SrcRect')
            if link is None or dest is None:continue
            x,y,nx,ny=(int(float(dest.attrib[k])) for k in ('xOff','yOff','xSize','ySize'))
            target=Path(link.text)
            if not target.is_absolute():target=path.parent/target
            if target.suffix.lower()=='.vrt' and piece is not None and (int(float(piece.get('xSize'))),int(float(piece.get('ySize'))))==(nx,ny):
                yield from leaf_bounds(target,ox+x-int(float(piece.get('xOff'))),oy+y-int(float(piece.get('yOff'))),(*seen,path))
            else:yield (ox+x,oy+y,nx,ny)
    windows=list(set(leaf_bounds(store/vrt)));assert windows
    hits=0;over_wet=over_dry=0;win_hits=0
    with rasterio.open(store/vrt) as fj,rasterio.open(store/pub['vrt']) as river:
        project=Transformer.from_crs(river.crs,fj.crs,always_xy=True)
        def at(points):
            xx,yy=project.transform(lon+points[:,1]*dlon,lat+points[:,0]*dlat)
            x,y=(~fj.transform)*(xx,yy)
            return np.floor(x).astype(int),np.floor(y).astype(int)
        corners=[at(p+[a,b]) for a in (-.5,.5) for b in (-.5,.5)]
        xx=np.array([v[0] for v in corners]);yy=np.array([v[1] for v in corners])
        left=xx.min(0)-2;right=xx.max(0)+2;top=yy.min(0)-2;bot=yy.max(0)+2
        tiles=set()
        for x,y,hx,hy in windows:
            overlap=(left<x+hx)&(right>=x)&(top<y+hy)&(bot>=y)
            if hx<=1024 and hy<=1024:
                if overlap.any():tiles.add((x,y,hx,hy))
                continue
            for k in np.flatnonzero(overlap):
                for iy in range(max(y,top[k])//512,(min(y+hy-1,bot[k]))//512+1):
                    for ix in range(max(x,left[k])//512,(min(x+hx-1,right[k]))//512+1):
                        a,b=max(x,ix*512,0),max(y,iy*512,0)
                        c,d=min(x+hx,ix*512+512,fj.width),min(y+hy,iy*512+512,fj.height)
                        if a<c and b<d:tiles.add((a,b,c-a,d-b))
        for x,y,hx,hy in tiles:
            candidates=np.where((left<x+hx)&(right>=x)&(top<y+hy)&(bot>=y))[0]
            if not len(candidates):continue
            win_hits+=1
            ar=fj.read(1,window=Window(x,y,hx,hy),masked=True)
            mask=~np.ma.getmaskarray(ar)&np.isfinite(ar.data)
            if not mask.any():continue
            for k in candidates:
                yfine,xfine=np.where(np.isfinite(z[k]))
                native=p[k]+np.column_stack(((yfine-div[0]//2)/div[0],(xfine-div[1]//2)/div[1]))
                col,row=at(native);valid=(col>=x)&(col<x+hx)&(row>=y)&(row<y+hy)
                if not valid.any():continue
                valid[valid]=mask[row[valid]-y,col[valid]-x]
                hits+=int(valid.sum());over_wet+=int(wet[k,yfine[valid],xfine[valid]].sum());over_dry+=int(dry[k,yfine[valid],xfine[valid]].sum())
    assert hits==0,(hits,over_wet,over_dry)
    with np.load(HERE/'survey_r1/out/CONTROL.npz') as f:
        q=tuple((p-f['bbox'][:2]).T)
        assert not (f['rift'][q]|f['old_water'][q]|f['prior_land'][q]).any()
        mism=np.flatnonzero((lake_center&~f['visible_lake_support'][q])|(sea_center&~f['visible_sea_support'][q]))
        control_margins=[]
        with np.load(store/f'drainage/{sub}/fitted-grade.npz') as fine:
            course=fine['yx'];scale=fine['scale'];wide=fine['half_width_m']
        source_fine=f['station_yx'];source_tree=cKDTree(source_fine*scale)
        for k in mism:
            distances=np.hypot((course[:,0]-p[k,0])*scale[0],(course[:,1]-p[k,1])*scale[1])
            ii=int(np.argmin(distances));rawdist,_=source_tree.query(p[k]*scale)
            control_margins.append(dict(native_yx=p[k].tolist(),partition_class=int(f['cls'][q][k]),
                 distance_to_fitted_axis_m=float(distances[ii]),modeled_local_half_width_m=float(wide[ii]),
                 original_witness_curve_offset_m=float(rawdist),lake_or_ocean=('lake' if lake_center[k] else 'sea'),
                 stage_m=float(w[k,div[0]//2,div[1]//2])))
    write(args.out/'CENSUS.json',dict(status='PASS',release=pub['release']['manifest'],fine_actual_grade=measurements,
         fitted_centerline_km=physical_length_km,registered_grade_chainage_km=float(s[i1]/1000.),
         actual_mean_drop_m_per_km=float(grade[i0]/physical_length_km),
         dry_unique=pub['areas']['dry'],wet_unique=pub['areas']['wet'],blocks=pub['physical_blocks'],
         older_zero_coverage_catalogs=old_catalogs,plain_owner_windows=planned,current_plain_releases_examined=len(plain),
         rift_cells=0,other_east_arm_cells=0,original_lake_centers_verified=int(lake_center.sum()-sum(v['lake_or_ocean']=='lake' for v in control_margins)),
         original_sea_centers_verified=int(sea_center.sum()-sum(v['lake_or_ocean']=='sea' for v in control_margins)),native_shore_margin_exceptions=control_margins,
         fjord_master=latest.name,fjord_tiles_examined=len(windows),
         fjord_tiles_with_intersecting_native_bounds=win_hits,previous_fjord_ground_overlap=over_dry,previous_fjord_water_overlap=over_wet,
         registry=declared.record()['registry_sha256']))


if __name__=='__main__':dispatch(main)
