import numpy as np
from graph import edges,accumulate,R

def finish(EV,root,read,check,verified,paths,out,write,process):
    def measure(k,v):
        if k=='fjord':
            prefix='terrain/fjords/s13/'
            with np.load(verified(prefix+'revised-795-dry-valley-50m.npz')) as a, np.load(verified(prefix+'exposed-thalwegs-50m-v8.npz')) as b, np.load(verified(prefix+'revised-795-dry-flanks-50m.npz')) as c:
                p=np.vstack([a['dry_grid_rc'],b['grid_rc'],c['grid_rc']])
                z=np.concatenate([a['dry_height_m'],b['height_m'],c['height_m']])
                assert np.all(b['terminal_water_stage_m']==0) and np.all(a['inlet_bed_m']<0)
                water=np.unique(np.vstack([a['inlet_grid_rc'],b['terminal_water_grid_rc']]),axis=0)
                assert len(p)==304080
                q=np.vstack((p,water)).astype(int)
                index={tuple(row):i for i,row in enumerate(q.tolist())}
                assert len(index)==len(q)
                links=np.array([[[index.get((y+dy,x+dx),-1) for dx in (-1,0,1)] for dy in (-1,0,1)] for y,x in q.tolist()],np.int32)
                z=np.r_[z,np.zeros(len(water))][:,None,None]
                dry=(np.arange(len(q))<len(p))[:,None,None]
                r,data,_=edges(k,z,dry,~dry,np.zeros(len(q)),50.,np.rad2deg(50/R),links)
                data['grid_rc']=q
        elif k=='north':
            with np.load(verified(paths[13])) as f,np.load(verified('restart/northeastern-drawn-river/north-arm-v2-shore-mask/single-cell.npz')) as mask:
                p=f['coords'].astype(int)
                stage=f['stage_m']
                z=np.where(np.isfinite(stage),stage,f['ground_or_bed_m']).astype(float)
                t,=np.flatnonzero((p==mask['native_cell']).all(axis=1))
                z[t,mask['held_dry']|mask['remove_lake_wet']]=np.nan
                wet=np.isfinite(stage)&np.isfinite(z)
                dry=np.isfinite(z)&~wet
                assert dry.sum()==4104410
                index={tuple(row):i for i,row in enumerate(p.tolist())}
                links=np.array([[[index.get((y+dy,x+dx),-1) for dx in (-1,0,1)] for dy in (-1,0,1)] for y,x in p.tolist()],np.int32)
                with np.load(verified(paths[12])) as base:lat0,_,south,east=base['transform']
                n,h,w=z.shape
                lat=lat0+(p[:,0,None]+(np.arange(h)+.5)/h-.5)*south
                r,data,_=edges(k,z,dry,wet,lat,-R*np.deg2rad(south/h),east/w,links)
        elif k=='coast':
            with np.load(verified(paths[1])) as a,np.load(verified(paths[2])) as b:
                h,w=a['land_height_m'].shape
                m,n=b['land_height_m'].shape
                lat=np.r_[a['latitude'],b['latitude'][1:]]
                lon=a['longitude']
                def join(key):
                    z=np.full((h+m-1,w),np.nan)
                    z[:h]=a[key]
                    np.testing.assert_array_equal(z[h-1,-n:],b[key][0])
                    z[h-1:,-n:]=b[key]
                    return z
                land=join('land_height_m')
                s=join('water_surface_m')
                wet=np.isfinite(s)
                assert np.all(s[wet]==0)
                boundary=np.zeros_like(wet)
                boundary[h-1]=True
                boundary[h-1:,-n]=True
                r,data,_=edges(k,np.where(wet,s,land),np.isfinite(land),wet,lat,-R*np.deg2rad(np.diff(lat).mean()),np.diff(lon).mean(),border=boundary)
                assert r['dry']==33940
        else:
            from world_model.lp_district_window import grid_window,INPUTS
            classes=grid_window(check(root/INPUTS['partition'][0],INPUTS['partition'][1]),'cls',(2303,7103,2401,7201))
            state=read(check(EV/'ba28/build_r5/out/terrain/journal/commit-000001.json','e15941275b041dc1abda7e9991288bde31a1e0378b9c43bbd26bdf275321f965'))['state']
            routes=state['eastern_handoffs_by_row']
            with np.load(check(EV/'ro28/region_r1/out/REGIONAL_BASE.npz','6d433b9ce234a54bfda286a73527f136216d8907acffec1287b02d7b0af505cd')) as f:
                regional=f['regional_ground_m']
            with np.load(verified(paths[0])) as f:
                land=f['land_height_m']
                s=f['water_surface_m']
                lat=f['latitude']
                lon=f['longitude']
            dry=np.isfinite(land)
            wet=np.isfinite(s)
            assert len(routes)==len(land)==91
            z=np.where(wet,s,land)
            dy=-R*np.deg2rad(np.diff(lat).mean())
            db=np.diff(lon).mean()
            _,data,rec=edges(k,z,dry,wet,lat,dy,db)
            ends=[]
            for i,path in enumerate(routes):
                assert len(path)>1 and land[i,-1]>path[0][2]
                for (y,x,a),(yy,xx,b) in zip(path,path[1:]):
                    assert abs(y-yy)+abs(x-xx)==1 and a>b and regional[y-1720,x-6120]==a
                assert b==0 and classes[yy-2303,xx-7103]==0
                ends.append((yy,xx))
            marine,idx=np.unique(ends,axis=0,return_inverse=True)
            assert len(marine)==3
            rec=rec.reshape(z.shape)
            rec[:,-1]=z.size+idx.ravel()
            links=np.r_[rec.ravel(),np.full(3,-1,np.int32)]
            area,end,n=accumulate(links,np.r_[dry.ravel(),np.zeros(3,bool)],np.r_[wet.ravel(),np.ones(3,bool)],R*np.deg2rad(db)*np.cos(np.deg2rad(lat))*dy/1e6,z.shape[1])
            assert n==20566 and np.all(end[:z.size][dry.ravel()]>=0)
            assert (end[:z.size]>=z.size).sum()==17927
            edge=data['edge']
            data=dict(edge=edge,receiver=links[edge],area=area[edge],terminal=end[edge],marine=marine,delivered=area[-3:],failed=np.empty(0,int),sinks=np.empty(0,int))
            r=dict(name=k,dry=n,failed=0,sinks=0,edge_samples=len(edge),marine=marine.tolist(),marine_km2=area[-3:].tolist(),handoffs=len(routes))
        np.savez_compressed(out/(k+'.npz'),**data)
        return r
    process(dict.fromkeys(['bank','coast','north','fjord']),measure)
