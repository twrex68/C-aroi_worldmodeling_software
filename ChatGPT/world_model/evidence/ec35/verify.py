"""Reopen both physical charts and independently measure geographic coverage, grades and all routes."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import rasterio
from PIL import Image

from coast import HERE,HELD,NAME,gather,bounds,PREC,DEG_M,receiving_west
from install import raw_receivers
from edge_install import interval_area
from world_model.evidence.la33.verify import neighbour_faces
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.lp_production_store import publish


def check_area(original, charts, overlaps):
    bbox=bounds(original)
    rectangles=[bounds(c) for c in charts]+[dict(zip(('W','S','E','N'),c['intersection'])) for c in overlaps]
    yy=sorted({p[d] for p in rectangles for d in ('S','N')})
    for a,b in zip(yy,yy[1:]):
        if b-a<PREC:continue
        active=sorted((r['W'],r['E']) for r in rectangles if r['S']<(a+b)/2<r['N'])
        assert active and abs(active[0][0]-bbox['W'])<PREC and abs(active[-1][1]-bbox['E'])<PREC
        assert all(abs(first[1]-second[0])<PREC for first,second in zip(active,active[1:]))
    assert abs(yy[0]-bbox['S'])<PREC and abs(yy[-1]-bbox['N'])<PREC
    return sum(interval_area(rect['W'],rect['S'],rect['E'],rect['N']) for rect in rectangles[:len(charts)])


def inspect_route(z,X,Y,packet,source,source_npz,source_frame,western):
    h,w=z.shape
    with rasterio.open(source) as ds:
        orig=ds.read(1);sea=ds.read(2)
        lon=ds.transform.c+(np.arange(ds.width)+.5)*ds.transform.a
        lat=ds.transform.f+(np.arange(ds.height)+.5)*ds.transform.e
    ow=orig.shape[1]
    dry=np.isfinite(orig);height=np.where(dry,orig,sea)
    local=raw_receivers(height,dry,source_frame['dlat_deg']*DEG_M,source_frame['dlon_deg']*DEG_M*np.cos(np.radians(lat)))
    ids=np.arange(orig.size).reshape(orig.shape)
    def endings(ptr):
        flat=np.where(dry,ptr,ids).ravel()
        for _ in range(len(flat).bit_length()):flat=flat[flat]
        return flat.reshape(orig.shape)
    outlet=endings(local)
    with np.load(source_npz) as q:
        assert np.array_equal(outlet,endings(q['receiver'])) and np.all(sea.ravel()[outlet]==0.)
    # All new cells lie true east of the western sample faces, and all original
    # donors must retain their actual downhill entry even across the redrawn edge.
    coords=np.column_stack((X,np.broadcast_to(lon,(h,ow))))
    lats=np.column_stack((Y,np.broadcast_to(lat[:,None],(h,ow))))
    heights=np.column_stack((z,height))
    W=w+ow
    stored=packet['receiver_in_join']
    selected=np.zeros(z.shape)
    steepest=np.zeros(z.shape)
    rr,cc=np.indices(z.shape);flat=rr*W+cc
    mapped=np.zeros(z.shape,bool)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if not (dy or dx):continue
            dest_r=rr+dy;dest_c=cc+dx
            ok=(dest_r>=0)&(dest_r<h)&(dest_c>=0)&(dest_c<W)
            r=np.clip(dest_r,0,h-1);c=np.clip(dest_c,0,W-1)
            distance=DEG_M*np.hypot(Y-lats[r,c],(X-coords[r,c])*np.cos(np.radians(.5*(Y+lats[r,c]))))
            slope=np.divide(z-heights[r,c],distance,out=np.zeros_like(z),where=ok)
            steepest=np.maximum(steepest,slope)
            match=ok&(stored==(r*W+c));mapped|=match;selected[match]=slope[match]
    external=packet['external_receivers']
    for i,opts in enumerate(western):
        j=int(stored[i,0]-h*W)
        for ly,lx,zh,which,term in opts:
            assert zh<=z[i,0]
            d=DEG_M*np.hypot(Y[i,0]-ly,(X[i,0]-lx)*np.cos(np.radians(.5*(Y[i,0]+ly))))
            slope=(z[i,0]-zh)/d;steepest[i,0]=max(steepest[i,0],slope)
            if j>=0 and tuple(external[j])==(which+1,term):
                selected[i,0]=max(selected[i,0],slope);mapped[i,0]=True
    assert mapped.all() and np.min(selected)>0
    error=float(np.max(np.abs(steepest-selected)))
    assert error<1.e-10,(error,np.unravel_index(np.argmax(abs(steepest-selected)),z.shape))
    # Prove that no existing coastal donor gets a steeper path into the new heights.
    oldr,oldc=np.divmod(np.maximum(local[:,0],0),ow)
    distance=DEG_M*np.hypot(lat-lat[oldr],(lon[0]-lon[oldc])*np.cos(np.radians(.5*(lat+lat[oldr]))))
    oldgrade=np.divide(height[:,0]-height[oldr,oldc],distance,out=np.zeros(h),where=distance>0)
    for shift in (-1,0,1):
        rr0=np.arange(h);dest=rr0+shift;ok=(dest>=0)&(dest<h)&dry[:,0]
        r0=rr0[ok];j=dest[ok];d=DEG_M*np.hypot(lat[r0]-Y[j,-1],(lon[0]-X[j,-1])*np.cos(np.radians(.5*(lat[r0]+Y[j,-1]))))
        assert np.all((height[r0,0]-z[j,-1])/d<=oldgrade[r0]+1.e-12)
    # Resolve via an independent topological sweep from the lowest new sample upward.
    rr0,cc0=np.divmod(stored,W);inside=stored<h*W;coastal=inside&(cc0>=w);west=~inside
    ext_ids=stored[west]-h*W
    which=np.full(z.shape,-1,np.int32);end=np.full(z.shape,-1,np.int32)
    which[coastal]=0;end[coastal]=outlet[rr0[coastal],cc0[coastal]-w]
    if ext_ids.size:which[west],end[west]=external[ext_ids].T
    next_idx=np.where((inside&~coastal),rr0*w+cc0,np.arange(z.size).reshape(z.shape)).ravel()
    jump=next_idx.copy()
    for _ in range(z.size.bit_length()):jump=jump[jump]
    which=which.ravel()[jump].reshape(z.shape);end=end.ravel()[jump].reshape(z.shape)
    assert (which>=0).all() and np.array_equal(which,packet['outlet_coast']) and np.array_equal(end,packet['terminal_in_coast'])
    return dict(dry_checked=int(z.size),western_destinations=int(np.count_nonzero(which)),old_eastern_positions=int(orig.size),
                worst_steepest_grade_residual=error,minimum_downhill_grade=float(selected.min()))


def shaded(z,bands,site,store,out):
    f=bands[0];lat=f['lat_n']-(np.arange(z.shape[0])+.5)*f['dlat_deg']
    xx=f['lon_w']+(np.arange(-48,210)+.5)*f['dlon_deg']
    physical=np.full((len(lat),len(xx)),np.nan)
    for c in site['contacts']:
        with rasterio.open(store/c['source']) as ds:
            for yi,yy in enumerate(lat):
                if not ds.bounds.bottom<=yy<ds.bounds.top:continue
                sample=np.flatnonzero((xx>=ds.bounds.left)&(xx<ds.bounds.right))
                if not len(sample):continue
                row,col=rasterio.transform.rowcol(ds.transform,xx[sample],np.full(sample.shape,yy))
                rr=int(row[0]);cc=np.asarray(col);a=int(cc.min());b=int(cc.max())+1
                elev=ds.read(1,window=rasterio.windows.Window(a,rr,b-a,1))
                physical[yi,sample]=elev[0,cc-a]
    physical[:,48:]=z[:,:len(xx)-48]
    dx=f['dlon_deg']*DEG_M*np.cos(np.radians(lat))[:,None];dy=f['dlat_deg']*DEG_M
    gy,gx=np.gradient(physical);gx=gx/dx*15.;gy=gy/dy*15.
    light=(.75-.45*gx+.48*gy)/np.sqrt(1.+gx*gx+gy*gy)
    t=np.clip(np.nan_to_num(light,nan=.75)*1.15,.20,1.)
    color=t[:,:,None]*np.array([222.,224.,204.]);alpha=np.where(np.isfinite(physical),255,0)
    Image.fromarray(np.dstack((color,alpha)).astype('uint8')).save(out)


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    old,eastern,sites=gather(store);holds=load_json(HELD)['held'];results={};rows={};outstanding={}
    for tile,hold in holds.items():
        site=sites[tile];row=site['source'];declared.require_inside('lp',row['native_bbox'],root=root)
        sid=tile.rsplit('-',1)[-1];manifest=store/'releases'/(NAME+sid+'.json')
        if not manifest.exists():
            outstanding[tile]='construction pending';continue
        m=load_json(manifest)
        for name,identity in m['files'].items():assert file_identity(store/name)==identity
        result=load_json(store/m['summary']['report']);bind=load_json(store/row['construction'])
        assert result['source_site']==file_identity(store/row['terrain'])
        bands=[c['frame'] for c in result['charts']];data=[];packets=[];xs=[];ys=[]
        for i,c in enumerate(result['charts']):
            f=c['frame'];r=store/c['terrain'];p=store/c['restart']
            with rasterio.open(r) as ds,np.load(p) as pack:
                zz=ds.read(1);assert np.isfinite(zz).all() and np.isnan(ds.read(2)).all() and ds.units==('m','m')
                assert ds.descriptions==('land_height_m','water_surface_m') and '10512070' in ds.crs.to_wkt()
                assert np.array_equal(zz,pack['land_height_m'])
                x=ds.transform.c+(np.arange(ds.width)+.5)*ds.transform.a
                y=ds.transform.f+(np.arange(ds.height)+.5)*ds.transform.e
                assert np.array_equal(x,pack['longitude']) and np.array_equal(y,pack['latitude'])
                np.testing.assert_allclose([ds.bounds.left,ds.bounds.bottom,ds.bounds.right,ds.bounds.top],
                      [bounds(f)[k] for k in 'WSEN'],atol=1.e-11,rtol=0)
                data.append(zz);xs.append(np.broadcast_to(x,zz.shape));ys.append(np.broadcast_to(y[:,None],zz.shape))
                packets.append({k:pack[k] for k in ('receiver_in_join','outlet_coast','terminal_in_coast','external_receivers')})
            rows[sid+'-'+str(i+1)]=dict(row,frame=f,terrain=c['terrain'])
        z=np.vstack(data);X=np.vstack(xs);Y=np.vstack(ys)
        assert np.array_equal(packets[0]['external_receivers'],packets[1]['external_receivers'])
        arrays={k:(np.vstack([v[k] for v in packets]) if k!='external_receivers' else packets[0][k]) for k in packets[0]}
        _,options,_=receiving_west(store,old,site['contacts'],bands)
        routes=inspect_route(z,X,Y,arrays,store/bind['source_terrain'],store/bind['source_packet'],old[bind['source_tile']]['frame'],options)
        a=check_area(row['frame'],bands,site['contacts']);assert abs(a-result['area_km2'])<1.e-7
        with tempfile.TemporaryDirectory(dir=args.work) as tmp:
            tmp=Path(tmp);np.save(tmp/'readback.npy',z);write(tmp/'charts.json',bands)
            child=subprocess.run([str(root/'ChatGPT/world_model/.venv/Scripts/python.exe'),'-B',str(HERE/'measure.py'),str(tmp)],capture_output=True,text=True)
            if child.returncode:raise RuntimeError(child.stderr)
            metrics=load_json(tmp/'measures.json')
        shaded(z,bands,site,store,args.out/(sid+'-west.png'))
        if metrics['native_failed'] or metrics['common_grid_failed']:
            outstanding[tile]=metrics;continue
        results[tile]=dict(site=sid,block=row['block'],area_km2=a,samples=z.size,charts=result['charts'],
                    route=routes,metrics=metrics,manifest=manifest.name,manifest_identity=file_identity(manifest))
    context=old|{k:v for k,v in eastern.items() if k not in holds}|rows
    joins=neighbour_faces(rows,context,store)
    assert joins and all(j['max_step_m']<=.800001 for j in joins)
    for name,v in rows.items():
        a=bounds(v['frame'])
        for other,q in context.items():
            if other==name:continue
            b=bounds(q['frame'])
            assert min(a['E'],b['E'])-max(a['W'],b['W'])<=PREC or min(a['N'],b['N'])-max(a['S'],b['S'])<=PREC,(name,other)
    result=dict(status='PASS' if not outstanding else 'PARTIAL',complete=results,held=outstanding,
                samples=sum(r['samples'] for r in results.values()),area_km2=sum(r['area_km2'] for r in results.values()),
                joins=joins,maximum_face_step_m=max(j['max_step_m'] for j in joins),registry=declared.record()['registry_sha256'])
    id_=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()[:12]
    out=args.out/'VERIFIED.json';write(out,result);rel='restart/eastern-coastal-joins/check-'+id_+'.json'
    rec=publish(store,'five-eastern-coastal-joins-'+id_,{rel:(out,file_identity(out))},dict(index=rel,
                verified=len(results),held=len(outstanding),dry_samples=result['samples'],area_km2=result['area_km2']),policy,args.work)
    write(args.out/'INDEX.json',dict(index=rel,manifest=rec['manifest'],sha256=rec['sha256']))


if __name__=='__main__':dispatch(main)
