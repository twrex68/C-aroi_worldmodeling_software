"""Replay mixed-pitch eastern junctions at actual centres, without resampling."""
import numpy as np
from graph import R,accumulate,D8

def run(rows,verified,out,process,prior):
    by_tile={tile:r for r in prior if 'error' not in r for tile in r['packets']}
    def load(k):
        with np.load(verified(rows[k]['path'])) as f:
            return dict(f)
    def measure(k,parts):
        base=load(k)
        tiles=sorted([load(t) for t in parts],key=lambda t:-t['latitude'][0])
        def stack(field):return np.concatenate([t[field] for t in tiles])
        a=stack('land_height_m')
        b=base['land_height_m']
        stage=base['water_surface_m']
        h,w=a.shape
        assert np.isfinite(a).all() and np.all(stage[np.isfinite(stage)]==0)
        z=np.column_stack((a,np.where(np.isfinite(b),b,stage))).astype(float)
        dry=np.column_stack((np.ones_like(a,bool),np.isfinite(b)))
        wet=np.isfinite(z)&~dry
        y=np.concatenate([np.broadcast_to(t['latitude'][:,None],t['land_height_m'].shape) for t in tiles])
        x=np.concatenate([np.broadcast_to(t['longitude'],t['land_height_m'].shape) for t in tiles])
        da=np.concatenate([np.full(len(t['latitude']),-np.mean(np.diff(t['latitude']))) for t in tiles])
        db=np.diff(x,axis=1).mean(axis=1)
        west=x[:,0]-db/2
        Y=np.column_stack((y,np.broadcast_to(base['latitude'][:,None],b.shape)))
        X=np.column_stack((x,np.broadcast_to(base['longitude'],b.shape)))
        scale=R*np.pi/180
        area=np.column_stack((np.broadcast_to((da*db)[:,None],a.shape),
            np.full(b.shape,-np.diff(base['latitude']).mean()*np.diff(base['longitude']).mean())))
        area*=scale**2*np.cos(np.deg2rad(Y))/1e6
        ids=np.arange(z.size,dtype=np.int32).reshape(z.shape)
        rec=np.full_like(ids,-1)
        best=np.zeros_like(z)
        for dy,dx in D8:
            p=np.s_[max(0,-dy):min(h,h-dy),max(0,-dx):min(z.shape[1],z.shape[1]-dx)]
            q=np.s_[max(0,dy):min(h,h+dy),max(0,dx):min(z.shape[1],z.shape[1]+dx)]
            dist=np.hypot(Y[p]-Y[q],(X[p]-X[q])*np.cos(np.deg2rad((Y[p]+Y[q])/2)))
            slope=(z[p]-z[q])/dist
            take=dry[p]&(slope>best[p])
            rec[p][take]=ids[q][take]
            best[p][take]=slope[take]
        targets={}
        for name,r in rows.items():
            if 'grid' not in r or name not in by_tile or not r.get('source'):continue
            f=r['grid']
            east=f['lon_w']+f['W']*f['dlon_deg']
            d=max(da.max(),f['dlat_deg'])
            # On the variable-width join a neighbor also touches the next
            # row across the band transition (ec35/coast.py receiving_west).
            touch=abs(east-west)<1e-8
            if len(tiles)>1:
                touch=touch|np.r_[False,touch[:-1]]|np.r_[touch[1:],False]
            possible=np.flatnonzero(touch&(y[:,0]<=f['lat_n']+d)&
                                    (y[:,0]>=f['lat_n']-f['H']*f['dlat_deg']-d))
            if not len(possible):continue
            t=load(name)
            parent=by_tile[name]
            with np.load(out.parents[1]/'plains_r2/out'/(parent['name']+'.npz')) as data:
                end=dict(zip(data['edge'].tolist(),data['terminal'].tolist()))
            top,left,hh,ww=parent['packets'][name]
            for i in possible:
                for j in np.flatnonzero(abs(t['latitude']-y[i,0])<=1.05*d):
                    height=t['land_height_m'][j,-1]
                    dist=np.hypot(t['latitude'][j]-y[i,0],(t['longitude'][-1]-x[i,0])*
                                  np.cos(np.deg2rad((t['latitude'][j]+y[i,0])/2)))
                    slope=(a[i,0]-height)/dist
                    if slope>best[i,0]:
                        idx=(top+j)*parent['shape'][-1]+left+ww-1
                        assert end[idx]>=0
                        targets[int(i)]=(parent['name'],int(idx),int(end[idx]))
                        best[i,0]=slope
        ext=[]
        for i,t in targets.items():
            rec[i,0]=z.size+len(ext)
            ext.append(t)
        links=np.r_[rec.ravel(),np.full(len(ext),-1,np.int32)]
        land=np.r_[dry.ravel(),np.zeros(len(ext),bool)]
        sea=np.r_[wet.ravel(),np.ones(len(ext),bool)]
        flux,end,n=accumulate(links,land,sea,area.ravel(),1)
        assert n==int(dry.sum())==rows[k]['count']+sum(rows[t]['count'] for t in parts)
        bad=np.flatnonzero(land&(end<0))
        pits=np.flatnonzero(land&(links<0))
        assert np.isclose(flux[sea].sum()+flux[pits].sum(),area[dry].sum(),rtol=1e-10)
        boundary=np.zeros_like(dry)
        boundary[:,[0,w-1,w,-1]]=True
        cuts=np.cumsum([0]+[len(t['latitude']) for t in tiles])
        boundary[cuts[:-1]]=boundary[cuts[1:]-1]=True
        boundary[:,::512]=boundary[:,511::512]=True
        edge=ids[boundary&(dry|wet)]
        np.savez_compressed(out/(k+'.npz'),edge=edge,receiver=links[edge],area=flux[edge],terminal=end[edge],
                            failed=bad,sinks=pits,export_km2=flux[z.size:])
        return dict(name=k,dry=n,failed=len(bad),sinks=len(pits),edge_samples=len(edge),shape=list(z.shape),
            external=ext,external_area_km2=float(flux[z.size:].sum()),area_km2=float(area[dry].sum()),
            saved_external_cells=int((stack('outlet_coast')>0).sum()),
            external_cells=int((end[:z.size]>=z.size).sum()))
    process({r['name']:[t for t in rows if t.startswith(r['name']+'#')] for r in prior if 'error' in r},measure)


