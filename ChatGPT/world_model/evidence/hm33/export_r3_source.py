"""Export the checked hill-country fields, with their actual georeferenced terminal water and restart."""
import os
import tempfile
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import Affine
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from world_model.evidence.wa33.common import dispatch,write,POLICY

HERE=Path(__file__).resolve().parent
PREFIX='hill-country/35-65-v1'
SR='GEOGCS["Cearoi geographic",DATUM["Cearoi",SPHEROID["Cearoi sphere",10512070,0]],PRIMEM["Reference meridian",0],UNIT["degree",0.0174532925199433]]'


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    policy=load_json(POLICY);store=Path(policy['destination'])
    built=sorted(p.parent for p in HERE.glob('carve_r*/out/HILLS.json'))[-1]
    state=load_json(built/'HILLS.json');packet=built/'HILLS.npz'
    version=('v3' if 'irregular_mesh' in state else 'v2' if 'relief_breaching' in state else 'v1')
    PREFIX='hill-country/35-65-'+version
    if not packet.exists():packet=store/f'restart/{PREFIX}/terrain-and-drainage.npz'
    assert file_identity(packet)==state['packed']
    with np.load(packet) as f:
        coords=f['coords'];z=f['height_m'];code=f['receiver_code'];sea=f['marine'];ruled=f['ruled']
        sy,sx=f['subdivision'];lat=float(f['latitude_at_y0']);lon=float(f['longitude_at_x0'])
        dy=float(f['dlat_deg']);dx=float(f['dlon_deg'])
    moves=np.array([[0,0],[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])
    pos={tuple(p):k for k,p in enumerate(coords)};y,x=np.indices((sy,sx))
    rec=np.arange(z.size,dtype=np.int32).reshape(z.shape);njoins=0;boundstep=[]
    for k,p in enumerate(coords):
        if sea[k]:
            assert (z[k]==0.).all() and (code[k]==0).all()
            continue
        assert (code[k]>0).all() and z[k].min()>0.
        a,b=moves[code[k]].transpose(2,0,1)
        yy=y+a;xx=x+b
        adj=np.array([[pos.get((p[0]+i,p[1]+j),-1) for j in (-1,0,1)] for i in (-1,0,1)])
        other=adj[yy//sy+1,xx//sx+1];assert (other>=0).all()
        assert np.all(z[k]>z[other,yy%sy,xx%sx])
        diagonal=(a!=0)&(b!=0)
        assert (adj[yy//sy+1,1][diagonal]>=0).all() and (adj[1,xx//sx+1][diagonal]>=0).all()
        rec[k]=(other*sy+yy%sy)*sx+xx%sx
        if ruled[k]:
            njoins+=int(np.count_nonzero(~ruled[other]))
            sel=~ruled[other]
            if sel.any():boundstep.append((z[k]-z[other,yy%sy,xx%sx])[sel])
    term=rec.ravel()
    for _ in range(26):
        new=term[term]
        if np.array_equal(new,term):break
        term=new
    end=(term//(sy*sx)).reshape(z.shape)
    assert sea[end].all() and njoins>0
    assert set(np.unique(end[ruled]))<=set(np.flatnonzero(sea))
    with np.load(HERE/'survey_r1/out/35-65.npz') as f:
        box=f['bbox'];patch=f['patch'];ink=f['stamp_id'];cls=f['classes']
        np.testing.assert_equal(patch[tuple((coords-box[:2]).T)],ruled)
        assert not (cls[tuple((coords[~sea]-box[:2]).T)]==5).any()
        assert (ink[cls==5]==208).any()
    with np.load(HERE/'contacts_r1/out/35-65-route.npz') as f:
        assert np.all(f['marine'][tuple((coords[sea]-box[:2]).T)])
        assert f['authored'].sum()==ruled.sum()==4744
    low=coords.min(axis=0);high=coords.max(axis=0)+1
    div=np.array([sy,sx]);size=(high-low)*div
    geo=Affine(dx,0,lon+(low[1]*sx-sx/2)*dx,0,-dy,lat-(low[0]*sy-sy/2)*dy)
    area=10512.070**2*np.deg2rad(dx)*(np.sin(np.deg2rad(lat-(coords[:,0]*sy-sy/2)*dy))
          -np.sin(np.deg2rad(lat-(coords[:,0]*sy+sy/2)*dy)))*sx
    per={}
    for by,bx in np.unique(coords[~sea]//96,axis=0):
        group=(~sea)&((coords//96)==[by,bx]).all(axis=1)
        per[f'{by}/{bx}']=dict(samples=int(group.sum()*sy*sx),km2=float(area[group].sum()))
    proof=dict(registry_sha256=declared.record()['registry_sha256'],points=int((~sea).sum()*sy*sx),
          ruled_points=int(ruled.sum()*sy*sx),marine=int(sea.sum()*sy*sx),marine_terminals=coords[np.unique(end[~sea])].tolist(),
          domain_km2=float(area[~sea].sum()),ruled_km2=float(area[ruled].sum()),by_block=per,
          exiting_ruled_into_measured_neighbour=njoins,max_step_at_ruled_exit_m=float(np.max(np.concatenate(boundstep))),
          first_journal=state,source_survey=file_identity(HERE/'survey_r1/out/SITES.json'))
    with tempfile.TemporaryDirectory(dir=args.work) as tmp:
        work=Path(tmp);tif=work/'hills.tif'
        with rasterio.open(tif,'w',driver='GTiff',count=2,height=int(size[0]),width=int(size[1]),dtype='float64',
                transform=geo,crs=SR,nodata=np.nan,tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=3) as ds:
            for begin in range(0,int(high[0]-low[0]),5):
                aa=begin+low[0];bb=min(aa+5,high[0]);selected=np.flatnonzero((coords[:,0]>=aa)&(coords[:,0]<bb))
                land=np.full(((bb-aa)*sy,size[1]),np.nan);stage=np.full_like(land,np.nan)
                for j in selected:
                    iy,ix=(coords[j]-[aa,low[1]])*div
                    (stage if sea[j] else land)[iy:iy+sy,ix:ix+sx]=z[j]
                win=rasterio.windows.Window(0,begin*sy,size[1],(bb-aa)*sy)
                ds.write(land,1,window=win);ds.write(stage,2,window=win)
            ds.set_band_description(1,'Land elevation');ds.set_band_description(2,'Marine water surface')
            ds.set_band_unit(1,'m');ds.set_band_unit(2,'m');ds.update_tags(vertical_datum='Cearoi mean sea level')
        np.savez_compressed(work/'receivers.npz',coords=coords,receiver_code=code,sy_sx=div,dy_dx=moves,
                            marine=sea,native_end=coords[np.unique(end[~sea])])
        write(work/'verification.json',proof)
        dest=f'terrain/{PREFIX}/hills-and-coastal-join-50m.tif'
        files={dest:tif,f'drainage/{PREFIX}/receivers.npz':work/'receivers.npz',
             f'restart/{PREFIX}/terrain-and-drainage.npz':packet,f'restart/{PREFIX}/verification.json':work/'verification.json'}
        release=publish(store,'lp-d111-hill-country-35-65-and-coast-'+version,
                {k:(p,file_identity(p)) for k,p in files.items()},dict(terrain=dest,ruled_block='35/65',
                ruled_native=4744,owned_samples=proof['ruled_points'],dry_samples=proof['points'],dry_area_km2=proof['domain_km2'],
                dry_by_block=per,actual_marine_native=proof['marine_terminals']),policy,work)
    write(args.out/'PUBLISHED.json',dict(status='PASS',release=release,terrain=dest,**proof))


if __name__=='__main__':
    dispatch(main)
