"""Independently trace saved meridional terrain through its two original downstream rasters."""
import os
from pathlib import Path
import sys
import numpy as np
import rasterio
import cearoi_metric_v1 as planet
from world_model.evidence.la33.install import main as publish_batch
from world_model.obligations import declared
from world_model.evidence.ln33.location import HERE,EV,WHOLE


def check(path,packet,prior,coast,b):
    declared.require_inside('lp',b['native_bbox'],root=Path(os.environ['CEAROI_ROOT']))
    north=b['shore']=='N'
    with rasterio.open(path) as ds,rasterio.open(prior) as old,rasterio.open(coast) as sea,np.load(packet) as q:
        z,prior_z,coast_z=[t.read(1) for t in (ds,old,sea)]
        assert ds.units==('m','m') and ds.descriptions==('land_height_m','water_surface_m')
        assert np.array_equal(z,q['land_height_m']) and np.isnan(ds.read(2)).all()
        for inside,outside in ((ds,old),(old,sea)):
            np.testing.assert_allclose([inside.bounds.left,inside.bounds.right],[outside.bounds.left,outside.bounds.right],
                                      atol=3e-12,rtol=0)
            zi=inside.bounds.top if north else inside.bounds.bottom
            zo=outside.bounds.bottom if north else outside.bounds.top
            assert abs(zi-zo)<3e-12
        water=sea.read(2);wet=np.isfinite(water)
        assert (water[wet]==0).all()
        coast_z=np.where(wet,water,coast_z)
        edge=prior_z[-1 if north else 0]
        assert np.array_equal(edge,q['inherited_edge_m'])
        allz=np.vstack([coast_z,prior_z,z] if north else [z,prior_z,coast_z])
        height,width=allz.shape;hn,hp,hc=len(z),len(prior_z),len(coast_z)
        start=hc+hp if north else 0
        oldstart=0 if north else hn+hp
        active=np.ones_like(allz,bool);active[oldstart:oldstart+hc]=~wet
        ids=np.arange(allz.size,dtype=np.int32).reshape(allz.shape)
        rec=ids.copy();steep=np.zeros_like(allz)
        step=b['frame']['dlat_deg'];lat=q['latitude']
        first_lat=lat[0]+start*step
        all_lat=first_lat-step*np.arange(height)
        np.testing.assert_allclose(all_lat[start:start+hn],lat,rtol=0,atol=2e-12)
        dy=step*1000*planet.KM_PER_DEG
        dx=b['frame']['dlon_deg']*1000*planet.KM_PER_DEG*np.cos(np.radians(all_lat))
        # Derive the same pitches separately for each signed raster from its source frame.
        for raster in (ds,old,sea):
            y=raster.transform.f+raster.transform.e*(.5+np.arange(raster.height))
            begin=round((first_lat-y[0])/step)
            np.testing.assert_allclose(all_lat[begin:begin+len(y)],y,atol=5e-12,rtol=0)
            dx[begin:begin+len(y)]=b['frame']['dlon_deg']*1000*planet.KM_PER_DEG*np.cos(np.radians(y))
        pad=np.pad(allz,1,constant_values=np.nan)
        for dr,dc in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
            slopes=(allz-pad[1+dr:1+dr+height,1+dc:1+dc+width])/np.sqrt((dr*dy)**2+(dc*dx[:,None])**2)
            win=active&(slopes>steep);steep[win]=slopes[win];rec[win]=ids[win]+dr*width+dc
        assert (steep[active]>0).all()
        rr,cc=np.divmod(rec[start:start+hn],width)
        assert np.array_equal(rr-(start+np.arange(hn)[:,None]),q['receiver_delta_row'])
        assert np.array_equal(cc-np.arange(width),q['receiver_delta_col'])
        dest=rec.ravel()
        for _ in range(rec.size.bit_length()):dest=dest[dest]
        assert not active.ravel()[dest].any()
        end=dest.reshape(rec.shape)[start:start+hn]-oldstart*width
        assert np.array_equal(end,q['terminal_in_coast'])
        assert (end>=0).all() and (end<water.size).all() and (water.ravel()[end]==0).all()
        area=float(width*np.sum(dx[start:start+hn])*dy/1.e6)
        return dict(cells=int(z.size),joined_samples=int(allz.size),seam_max_jump_m=float(abs(z[0 if north else -1]-edge).max()),
                    outlets=int(len(np.unique(end))),area_km2=area)


def run(tmp):
    declared.require_inside('lp',WHOLE,root=Path(os.environ['CEAROI_ROOT']))
    publish_batch(tmp,reader=check,round_dir=HERE,extra_sources=[EV/'nj30/drain.py',EV/'la33/relief.py',
            EV/'la33/survey.py',EV/'la33/corridors.py',EV/'la33/verify.py'])

if __name__=='__main__':
    run(Path(sys.argv[1]))
