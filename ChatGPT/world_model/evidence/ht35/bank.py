"""Read the signed northern fjord charts on the future geographic lattice and test actual open connections."""
import os
from pathlib import Path
import numpy as np
import rasterio
from rasterio.windows import Window
from scipy import ndimage as nd
from pyproj import Transformer
from cearoi_native_geom_v1 import NativeTransform
from geography import SR,TRANSFORM
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    src=HERE/'geo_r3/out/CONTACT.npz';receipt=load_json(src.with_name('GEOGRAPHY.json'))
    assert receipt['payload']==file_identity(src)
    with np.load(src) as f: data={k:f[k] for k in f}
    box=data['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    dry=data['dry'];marine=data['marine'];signed=data['signed'];old=data['existing_fine_contact'];throat=data['fjord_throat_guard'];step=data['step_km']
    active=dry|marine; tr=NativeTransform.from_json(root/TRANSFORM)
    ns,ew=tr.step_km(float(tr.latlon((np.argwhere(active)+box[:2])[:,0].max()+.5,box[1])[0]))
    h,w=np.ceil(np.array([ns,ew])*1000/50.).astype(int)
    h+=int(h%2==0);w+=int(w%2==0)
    lat0,lon0=tr.latlon(0,0);lat1,lon1=tr.latlon(1,1);dy=(lat0-lat1)/h;dx=(lon1-lon0)/w
    gr,gc=np.indices((h,w));r=(gr+.5)/h-.5;c=(gc+.5)/w-.5
    def ng(a):
        labels,n=nd.label(a);ids=np.unique(labels[signed]);assert len(ids)==1 and ids[0]
        return labels==ids[0]
    results={};domains=[]
    for name,guard in [('square_and_profile_guard',old|throat),('square_guard',old),('conservative_square_guard',nd.binary_dilation(old))]:
        owned=ng(dry&~guard)
        contacts=nd.binary_dilation(owned)&~owned
        results[name]=dict(reachable=int(owned.sum()),mapped_ocean_edges=(np.argwhere(contacts&marine)+box[:2]).tolist(),
               previous_adjacent=int((contacts&old).sum()),nearest_guarded_throat=int((contacts&throat).sum()))
        domains.append(owned)
    # Geographically resample only the exact true old footprint and its surrounding seam.
    pos=np.argwhere(nd.binary_dilation(old)&active);p=pos+box[:2]
    priorz=np.full((len(p),2,h,w),np.nan,dtype=np.float64)
    with rasterio.open(store/receipt['polar_master']) as ds:
        tf=Transformer.from_crs(SR,ds.crs,always_xy=True);t=ds.transform
        for k,(y,x) in enumerate(p):
            X,Y=tf.transform(lon0+(x+c)*(w*dx),lat0-(y+r)*(h*dy))
            cy=np.floor((Y-t.f)/t.e).astype(int);cx=np.floor((X-t.c)/t.a).astype(int)
            iy,ix=cy.min(),cx.min();lasty,lastx=cy.max()+1,cx.max()+1
            z=ds.read(window=Window(ix,iy,lastx-ix,lasty-iy),masked=True,boundless=True).astype('float64').filled(np.nan)
            priorz[k]=z[:,cy-iy,cx-ix]
    has_old=np.isfinite(priorz).any(axis=(1,2,3))
    has_wet=np.isfinite(priorz[:,1]).any(axis=(1,2));records=[]
    for domain in domains[:2]:
        edge=nd.binary_dilation(domain)&old;rows=[]
        for k in np.flatnonzero(edge[tuple(pos.T)]):
            z=priorz[k];closed=[]
            for a,b in [(-1,0),(1,0),(0,-1),(0,1)]:
                n=pos[k]+[a,b]
                if not domain[tuple(n)]:continue
                face=z[:,:,0 if b<0 else -1] if b else z[:,0 if a<0 else -1,:]
                if np.any(np.isfinite(face)):
                    bearing=[a,b];wet=np.isfinite(face[1]);land=np.isfinite(face[0])&~wet
                    closed.append(dict(direction=bearing,wet=int(wet.sum()),dry=int(land.sum()),wet_stages=np.unique(face[1][wet]).tolist(),
                      dry_low=float(face[0][land].min()) if land.any() else None))
            rows.append(dict(yx=p[k].tolist(),wet=int(np.isfinite(z[1]).sum()),dry=int((np.isfinite(z[0])&~np.isfinite(z[1])).sum()),
                    boundary=closed,lowest_terrain=float(np.nanmin(z[0])) if np.isfinite(z[0]).any() else None))
        records.append(rows)
    file=args.out/'FACES.npz'
    np.savez_compressed(file,coords=p,prior=priorz,ordinary_open=domains[0],unoccupied=domains[1],conservative=domains[2],bbox=box,subdivision=[h,w],
        lat=lat0,lon=lon0,dy=dy,dx=dx)
    write(args.out/'BANK.json',dict(status='PASS',domains=results,surveyed_native=len(p),with_real_source=int(has_old.sum()),
         with_wet=int(has_wet.sum()),adjacent=records,source=receipt['polar_master'],payload=file_identity(file)))
if __name__=='__main__':dispatch(main)
