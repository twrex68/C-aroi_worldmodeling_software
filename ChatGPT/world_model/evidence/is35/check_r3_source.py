"""Reopen the delivered GeoTIFFs and test shore registration, plateau character and marine drainage."""
import os
from pathlib import Path

from PIL import Image
import numpy as np
import rasterio
from scipy import ndimage

from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
R=10512070.
DIR=np.array([(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)],int)


def prove_routes(z,stage,codes,hy,hx):
    h,w=z.shape
    dry=np.isfinite(z);sea=np.isfinite(stage)
    pos=np.flatnonzero(dry)
    y,x=np.divmod(pos,w)
    height=np.where(dry,z,np.where(sea,0.,np.nan))
    best=np.zeros(len(pos));target=pos.copy()
    for dr,dc in DIR:
        yy=y+dr;xx=x+dc
        grade=(z[y,x]-height[yy,xx])/np.hypot(dr*hy,dc*hx[y])
        use=np.isfinite(grade)&(grade>best)
        target[use]=yy[use]*w+xx[use];best[use]=grade[use]
    assert np.all(best>0.) and np.all((codes[dry]>=1)&(codes[dry]<=8))
    d=DIR[codes[y,x]-1]
    registered=(y+d[:,0])*w+x+d[:,1]
    assert np.all(height.ravel()[pos]>height.ravel()[registered])
    counts=[]
    for values in (registered,target):
        edges=np.arange(h*w,dtype=np.int32)
        edges[pos]=values
        for _ in range(int(np.ceil(np.log2(h*w)))+1):
            followed=edges[edges]
            if np.array_equal(followed,edges):break
            edges=followed
        assert np.all(sea.ravel()[edges[pos]])
        counts.append(int(len(np.unique(edges[pos]))))
    return dict(all_dry_reach_physical_sea=int(len(pos)),saved_exit_cells=counts[0],raw_d8_exit_cells=counts[1])


def previews(z,stage,core,hy,hx,folder,code):
    dry=np.isfinite(z);sea=np.isfinite(stage)
    field=np.where(dry,z,0.)
    ey,ex=np.gradient(field,hy,hx)
    light=np.clip((.66-.51*ex+.55*ey)/np.sqrt(1+ex**2+ey**2),.1,1.)
    v=np.clip(field/max(np.percentile(z[dry],95),1.),0.,1.)[...,None]
    base=np.array([142.,158.,113.])+(np.array([201.,186.,154.])-np.array([142.,158.,113.]))*v
    rgb=np.clip(base*(.44+.86*light[...,None]),0,255).astype('uint8')
    rgb[~dry]=(232,235,233);rgb[sea]=(76,133,153)
    img=Image.fromarray(rgb)
    img.thumbnail((850,850));img.save(folder/(code+'-island.png'))
    rim=ndimage.binary_dilation(core,iterations=3)&~core&dry
    ys,xs=np.where(rim)
    if len(ys):
        mid=np.argmin(((ys-np.mean(ys))**2+(xs-np.mean(xs))**2))
        y,x=ys[mid],xs[mid]
    else:y,x=np.mean(np.where(dry),axis=1).astype(int)
    y=max(0,min(z.shape[0]-440,y-220));x=max(0,min(z.shape[1]-520,x-260))
    Image.fromarray(rgb[y:y+440,x:x+520]).save(folder/(code+'-native.png'))


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    outputs=sorted(HERE.glob('build_r*/out/ISLANDS.json'),key=lambda p:int(p.parents[1].name.split('_r')[-1]))
    key=load_json(outputs[-1])['variant']
    surveyed={r['island']['gazetteer_id']:r for r in load_json(HERE/'survey_r2/out/SITES.json')['candidates']}
    rows=[]
    for f in sorted((store/'releases').glob('lp-plateau-island-'+key+'-*.json')):
        mf=load_json(f);summary=mf['summary'];id=summary['island'];source=surveyed[id];row=source['island']
        declared.require_inside('lp',source['box'],root=root)
        for path,expected in mf['files'].items():assert file_identity(store/path)==expected
        lineage=load_json(store/summary['construction'])
        with rasterio.open(store/summary['raster']) as ds:
            z,stage=ds.read()
            assert ds.tags()['island']==id and ds.count==2 and ds.crs.is_geographic
            assert abs(ds.crs.to_dict()['R']-R)<.001 if 'R' in ds.crs.to_dict() else str(int(R)) in ds.crs.to_wkt()
            aff=ds.transform
        with np.load(store/summary['drainage']) as pack:
            h,w=z.shape;sy,sx=pack['subdivision'].astype(int);box=pack['box']
            assert np.array_equal(box,source['box']) and list(aff)[:6]==list(pack['transform'])
            core=np.unpackbits(pack['province'],count=z.size).reshape(z.shape).astype(bool)
            cliff=np.unpackbits(pack['cliff_reaches'],count=z.size).reshape(z.shape).astype(bool)
            bump=pack['prominence_m'];codes=pack['receiver'];native=pack['native_dry']
            assert np.array_equal(DIR,pack['directions'])
        with np.load(HERE/'survey_r2/out'/(id+'.npz')) as original:
            np.testing.assert_array_equal(native,original['dry'])
        dry=np.isfinite(z);sea=np.isfinite(stage)
        assert np.all(z[dry]>0) and not np.any(dry&sea) and np.all(stage[sea]==0.) and not np.any(core&~dry)
        ny,nx=np.indices(native.shape);at=[(ny+.5)*sy-.5,(nx+.5)*sx-.5]
        assert np.array_equal(ndimage.map_coordinates(dry.astype(float),at,order=1)>=.5,native)
        lat=aff.f+np.arange(h+1)*aff.e
        area=R**2*np.deg2rad(aff.a)*-np.diff(np.sin(np.deg2rad(lat)))*1.e-6
        hx=R*np.deg2rad(aff.a)*np.cos(np.deg2rad((lat[:-1]+lat[1:])*.5))
        hy=R*np.deg2rad(-aff.e)
        def km(mask):return float(np.dot(mask.sum(axis=1),area))
        assert hy<=50.00001 and hx.max()<=50.00001 and abs(km(dry)-lineage['area_km2'])<1.e-6
        route=prove_routes(z,stage,codes,hy,hx)
        surface=np.where(dry,z,0.)
        dy,dx=np.gradient(surface)
        slopes=np.degrees(np.arctan(np.hypot(dy/hy,dx/hx[:,None])))
        top=row['plateau_top_proposed_m']
        surviving=core&(z-bump>=.72*top)&(slopes<=12)
        frac=km(surviving)/km(dry);designed=km(core)/km(dry)
        labels,n=ndimage.label(core,np.ones((3,3)))
        sizes=np.bincount(labels.ravel())[1:];large=int(np.sum(sizes>.022*dry.sum()))
        coast_length=np.zeros_like(z)
        coast_length[:,1:]+=hy*(dry[:,1:]&~dry[:,:-1]);coast_length[:,:-1]+=hy*(dry[:,:-1]&~dry[:,1:])
        coast_length[1:]+=hx[1:,None]*(dry[1:]&~dry[:-1]);coast_length[:-1]+=hx[:-1,None]*(dry[:-1]&~dry[1:])
        cliff_share=float(coast_length[cliff].sum()/coast_length.sum())
        reasons=[]
        if not .3<=frac<=.6:reasons.append('surviving plateau extent')
        if abs(designed-row['plateau_cover_target'])>.003:reasons.append('designed area')
        if large!=row['plateau_blocks']:reasons.append('major plateau blocks')
        if not .185<=cliff_share<=.215:reasons.append('cliff shoreline length')
        if float(np.max((z-bump)[dry]))>row['plateau_class_m']+1:reasons.append('plateau height class')
        if float(np.max(z[core]))<.84*top:reasons.append('nominal plateau height')
        if not n or np.max(z[dry])>3080:reasons.append('elevation envelope')
        counts={};areas={}
        for by in np.unique((box[0]+np.arange(h)//sy)//96):
            iy=(box[0]+np.arange(h)//sy)//96==by
            for bx in np.unique((box[1]+np.arange(w)//sx)//96):
                ix=(box[1]+np.arange(w)//sx)//96==bx
                bins=dry[iy][:,ix].sum(axis=1)
                if int(bins.sum()):
                    counts[f'{by}/{bx}']=int(bins.sum());areas[f'{by}/{bx}']=float(np.dot(area[iy],bins))
        assert sum(counts.values())==int(dry.sum())
        previews(z,stage,core,hy,float(hx.mean()),args.out,id)
        rows.append(dict(island=id,group=source['dispatch']['group'],status='PHYSICAL_PASS' if not reasons else 'HOLD',holds=reasons,
                 manifest=f.name,identity=file_identity(f),terrain=summary['raster'],drainage=summary['drainage'],route=route,
                 km2=km(dry),samples=int(dry.sum()),by_block=counts,area_by_block=areas,cliff_shore_share=cliff_share,
                 numerical_plateau_blocks=large,designed_blocks=row['plateau_blocks'],surviving_plateau_fraction=frac,
                 designed_plateau_fraction=designed,highest_ground_m=float(np.nanmax(z)),shoreline_km=float(coast_length.sum()/1000),
                 true_slope_p50_p90=np.percentile(slopes[dry],[50,90]).tolist(),source_area_km2=row['area_km2']))
    assert rows
    write(args.out/'CHECK.json',dict(status='CHECKED',variant=key,sites=rows,registry=declared.record()['registry_sha256']))


if __name__=='__main__':dispatch(main)
