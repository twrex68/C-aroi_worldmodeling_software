"""Adapters for the remaining selected native charts and rectangular products."""
import numpy as np
from graph import edges,R

def run(paths,verified,out,process):
    def load(i):
        return np.load(verified(paths[i]))
    with load(12) as f:
        lat0,lon0,south,east=map(float,f['transform'])
    assert south<0<east
    def measure(k,i):
        info=dict(source=paths[i])
        links=None
        with load(i) as f:
            if 'coords' in f:
                p=f['coords'].astype(int)
                z=f[next(key for key in ('height','height_m','ground_or_bed_m') if key in f)].astype(float)
                if i==14:
                    with np.load(verified('restart/northeastern-drawn-river/lake-to-estuary-v1/terrain-controls.npz')) as controls:
                        old=controls['coords']
                        stages=controls['water_m']
                    merged,ids=np.unique(np.vstack((p,old)),axis=0,return_inverse=True)
                    ids=ids.ravel()
                    combined=np.full((len(merged),*z.shape[1:]),np.nan)
                    combined[ids[:len(p)]]=z
                    water=np.full_like(combined,np.nan)
                    water[ids[len(p):]]=stages
                    p=merged
                    wet=np.isfinite(water)
                    assert not (np.isfinite(combined)&wet).any()
                    z=np.where(wet,water,combined)
                n,h,w=z.shape
                index={tuple(q):j for j,q in enumerate(p.tolist())}
                assert n==len(index)
                links=np.array([[[index.get((y+a,x+b),-1) for b in (-1,0,1)]
                                 for a in (-1,0,1)] for y,x in p.tolist()],np.int32)
                lat=lat0+(p[:,0,None]+(np.arange(h)+.5)/h-.5)*south
                da,db=-south/h,east/w
                if 'stage_m' in f:
                    stage=f['stage_m']
                    wet=np.isfinite(stage)
                    z[wet]=stage[wet]
                    info['stage_range']=[float(stage[wet].min()),float(stage[wet].max())]
                    if 'sea_wet' in f:assert np.all(stage[f['sea_wet'].astype(bool)]==0)
                    if 'lake_wet' in f:info['lake_stages']=np.unique(stage[f['lake_wet'].astype(bool)]).tolist()[:12]
                elif i==9:
                    t=int(f['terminal_index'])
                    z[t,~f['terminal_valid'].astype(bool)]=np.nan
                    wet=np.zeros(z.shape,bool)
                    wet[t]=f['terminal_wet']
                elif i==7:
                    t=int(f['terminal_index'])
                    wet=np.zeros(z.shape,bool)
                    y,x=f['terminal_rc']
                    wet[t,y,x]=True
                    assert np.isfinite(z[t]).sum()==1
                    info['inherited_m']=float(z[t,y,x])
                elif i==14:
                    assert wet.any()
                elif 'wet' in f:
                    wet=f['wet'].astype(bool)
                else:
                    wet=np.broadcast_to(f['marine'].astype(bool)[:,None,None],z.shape)
                if i not in (7,13,14,17,18,19):
                    info['marine_heights']=np.unique(z[wet]).tolist()[:5]
                    assert np.all((z[wet]==0)|np.isnan(z[wet])),info
                    z[wet]=0
            elif i==16:
                _,a,_,b,_,e=f['affine']
                stage=f['stage']
                wet=np.isfinite(stage)
                z=np.where(wet,stage,f['elevation'])
                lat=b+(np.arange(len(z))+.5)*e
                da,db=-e,a
            else:
                lat,lon=f['latitude'],f['longitude']
                da,db=-np.mean(np.diff(lat)),np.mean(np.diff(lon))
                z=f['land_height_m'].astype(float)
                if i==5:
                    wet=np.zeros(z.shape,bool)
                    with load(4) as inner,load(3) as delta:
                        y,x=[np.argmin(abs(v-inner[q][0])) for v,q in [(lat,'latitude'),(lon,'longitude')]]
                        s=inner['water_surface_m']
                        a=inner['terrain_m']
                        region=np.s_[y:y+len(a),x:x+a.shape[1]]
                        assert np.allclose(lat[y:y+len(a)],inner['latitude'],rtol=0,atol=1e-9)
                        assert np.allclose(lon[x:x+a.shape[1]],inner['longitude'],rtol=0,atol=1e-9)
                        valid=np.isfinite(a)
                        assert np.isnan(z[region][valid]).all()
                        wet[region]=np.isfinite(s)
                        z[region][valid]=np.where(np.isfinite(s),s,a)[valid]
                        z.flat[delta['changed_land_flat']]=delta['regraded_land_m']
                        z.flat[delta['new_sea_flat']]=0
                        wet.flat[delta['new_sea_flat']]=True
                        info['fresh_water']=int((z[wet]>0).sum())
                else:
                    stage=f['water_surface_m']
                    wet=np.isfinite(stage)
                    z[wet]=stage[wet]
        dry=np.isfinite(z)&~wet
        r,data,_=edges(k,z,dry,wet,lat,R*np.deg2rad(da),db,links)
        np.savez_compressed(out/(k+'.npz'),**data)
        r.update(info)
        return r
    process({'chart'+str(i):i for i in [5,14,16]},measure)

