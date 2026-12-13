"""Verify every joining height, native source cell and tributary receiver independently."""
import os
from pathlib import Path
import numpy as np
from numba import njit
from cearoi_metric_v1 import RADIUS_KM
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.lp_isthmus_valley import BOX
from world_model.lp_district_window import INPUTS,grid_window
from census import cli,HERE,EV,save

MOVES=np.array([(-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1),(0,0)],np.int32)
@njit(cache=False)
def contribute(rec,owned,area):
    h,w=rec.shape;n=h*w
    r=rec.ravel();indeg=np.zeros(n,np.uint8);total=np.zeros(n);outer=np.zeros(n)
    for j in range(n):
        k=r[j]
        if k<0:continue
        total[j]=area[j//w]
        if owned[j//w,j%w]:outer[j]=total[j]
        if j!=k:indeg[k]+=1
    queue=np.empty(n,np.int32);size=0
    for j in range(n):
        if r[j]>=0 and indeg[j]==0:queue[size]=j;size+=1
    i=0
    while i<size:
        j=queue[i];i+=1;k=r[j]
        if j==k:continue
        total[k]+=total[j];outer[k]+=outer[j];indeg[k]-=1
        if indeg[k]==0:queue[size]=k;size+=1
    return total,outer,size

def joined(store,b,q):
    src=load_json(store/'restart/P9/east-shore/build.json')
    a,bx,c,d=b['native_bbox'];ia,ib,ic,id_=src['inputs']['native_bbox']
    sy,sx=b['frame']['sub_y'],b['frame']['sub_x'];hh,ww=(c-a)*sy,(d-bx)*sx
    assert a<=ia and bx<=ib and c>=ic and d>=id_
    paste=np.s_[(ia-a)*sy:(ic-a)*sy,(ib-bx)*sx:(id_-bx)*sx]
    with np.load(q) as outer:
        terrain=outer['land_height_m'];new=np.isfinite(terrain);code=outer['receiver_code']
        lat=outer['latitude'];lon=outer['longitude']
    wet=np.zeros(new.shape,bool);old=np.zeros(new.shape,bool)
    with np.load(store/'restart/P9/east-shore/terrain.npz') as inner:
        zs=inner['water_surface_m'];zi=inner['terrain_m'];oc=inner['receiver_code']
    original=np.isfinite(zi)
    assert not np.any(new[paste]&original)
    assert np.array_equal(code==255,~new)
    old[paste]=original;wet[paste]=np.isfinite(zs);view=terrain[paste]
    view[original]=np.where(np.isfinite(zs),zs,zi)[original]
    codes=code[paste];codes[original]=oc[original]
    return terrain,new,old,wet,code,lat,lon

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    packet=sorted(HERE.glob('outer_r*/out/OUTER.json'))[-1]
    b=load_json(packet);declared.require_inside('lp',b['native_bbox'],root=root)
    extra=packet.parent/'HILLS.npz';assert file_identity(extra)==b['result']
    field,new,old,wet,code,lat,lon=joined(store,b,extra)
    a,bx,c,d=b['native_bbox'];h,w=code.shape
    f=b['frame'];sy,sx=f['sub_y'],f['sub_x']
    with np.load(HERE/'outercensus_r1/out/CONTROLS.npz') as z:
        eligible=z['valid'];source=z['source'];coarse=z['route']
        plain=z['expected_plain_m'];amplitude=z['envelope_m'];peak=plain+.35*amplitude
    control=load_json(EV/'pi27/build_r3/out/0f/journal/commit-000001.json')
    with np.load(EV/'pi27/build_r3/out/0f/journal'/control['blob']['path']) as z:
        orig=(np.isfinite(z['surface_m'])&~z['original_ocean'])
        assert np.array_equal(eligible,orig[a-BOX[0]:c-BOX[0],bx-BOX[1]:d-BOX[1]])
    assert eligible.sum()==2231 and np.count_nonzero(eligible&source)==274
    halo=[a-1,bx-1,c+1,d+1];declared.require_inside('lp',halo,root=root)
    partition=root/INPUTS['partition'][0]
    sea_native=(grid_window(partition,'cls',halo)==0)&(grid_window(partition,'lake_id',halo)==0)
    extra_shores=[]
    for vr,vc in MOVES[:4]:
        near=sea_native[1+vr:c-a+1+vr,1+vc:d-bx+1+vc]&eligible
        for y,x in np.argwhere(near):
            water_yx=[int(a+y+vr),int(bx+x+vc)]
            extra_shores.append(dict(dry_yx=[int(a+y),int(bx+x)],water_yx=water_yx,
                within_actual_source=bool(source[y,x]),contains_signed_mouth=water_yx==coarse[-1].tolist()))
    # Independently reconstitute all native ownership, the marine face and ordinary height scale.
    ns=RADIUS_KM*1000*np.radians(-np.diff(lat).mean())
    ew=RADIUS_KM*1000*np.cos(np.radians(lat))*np.radians(np.diff(lon).mean())
    row_area=RADIUS_KM**2*np.radians(f['dlon_deg'])*(np.sin(np.radians(lat+f['dlat_deg']/2))-np.sin(np.radians(lat-f['dlat_deg']/2)))
    recipient=np.full(field.shape,-1,np.int32)
    count={};areas={};joins=0;maxgrade=0.;maxjoin=0.;source_new=0;seams={256:0,640:0}
    cap_residual=-np.inf;checked_cap=0;old_cap_residual=-np.inf;actual_relief=0.;support_relief=0.
    for top in range(0,h,72):
        end=min(h,top+72);r,s=np.where(code[top:end]!=255);r+=top
        u=a+r//sy;v=bx+s//sx;is_new=new[r,s];is_sea=code[r,s]==8
        expected=eligible[(u-a,v-bx)]|((u==coarse[-1,0])&(v==coarse[-1,1])&is_sea)
        assert expected.all()
        # Compute each cell's local R102 height ceiling independently of the builder.
        py=np.clip((r+.5)/sy-.5,0,peak.shape[0]-1);px=np.clip((s+.5)/sx-.5,0,peak.shape[1]-1)
        by=py.astype(int);bx0=px.astype(int);fy=py-by;fx=px-bx0
        ey=np.minimum(by+1,peak.shape[0]-1);ex=np.minimum(bx0+1,peak.shape[1]-1)
        interp=lambda z:(1-fy)*((1-fx)*z[by,bx0]+fx*z[by,ex])+fy*((1-fx)*z[ey,bx0]+fx*z[ey,ex])
        weight=np.maximum(interp(eligible),1e-30)
        high=interp(peak*eligible)/weight
        base=interp(plain*eligible)/weight;env=interp(amplitude*eligible)/weight
        actual_relief+=float(np.dot((field[r,s]-base)[is_new],row_area[r[is_new]]))
        support_relief+=float(np.dot(env[is_new],row_area[r[is_new]]))
        margin=field[r,s]-high
        if is_new.any():cap_residual=max(cap_residual,float(margin[is_new].max()));checked_cap+=int(is_new.sum())
        prior=old[r,s]&~wet[r,s]
        if prior.any():old_cap_residual=max(old_cap_residual,float(margin[prior].max()))
        eligible_here=eligible[np.ix_(np.arange(top,end)//sy,np.arange(w)//sx)]
        assert np.all(code[top:end][eligible_here]!=255)
        k=code[r,s];dy,dx=MOVES[k].T;rr,ss=r+dy,s+dx
        assert np.all(code[rr,ss]!=255)
        recipient[r,s]=rr*w+ss
        norm=np.maximum(.001,np.hypot(dy*ns,dx*ew[r]))
        descent=(field[r,s]-field[rr,ss])/norm
        assert np.all(descent[~is_sea]>0) and np.all(field[r[is_sea],s[is_sea]]==0)
        join=is_new&old[rr,ss];joins+=int(join.sum())
        if join.any():maxjoin=max(maxjoin,float(np.max(descent[join])))
        assert not np.any(old[r,s]&new[rr,ss])
        for size in seams:
            seams[size]+=int((is_new&((r//size!=rr//size)|(s//size!=ss//size))).sum())
        for dr,dc in MOVES[:-1]:
            nr,nc=r+dr,s+dc;ok=(nr>=0)&(nr<h)&(nc>=0)&(nc<w)&~is_sea
            j=np.flatnonzero(ok);j=j[code[nr[j],nc[j]]!=255]
            alt=(field[r[j],s[j]]-field[nr[j],nc[j]])/np.hypot(dr*ns,dc*ew[r[j]])
            assert np.all(alt<=descent[j]+1e-9)
        if is_new.any():maxgrade=max(maxgrade,float(descent[is_new].max()))
        for key in np.unique(u[is_new]//96*1000+v[is_new]//96):
            group=is_new&(u//96*1000+v//96==key);name=f'{key//1000}/{key%1000}'
            count[name]=count.get(name,0)+int(group.sum());areas[name]=areas.get(name,0)+float(row_area[r[group]].sum())
        source_new+=int((is_new&source[u-a,v-bx]).sum())
    assert sum(count.values())==b['added_dry']==checked_cap and joins>0
    assert cap_residual<=1e-6,(cap_residual,old_cap_residual)
    total,outer,processed=contribute(recipient,new,row_area)
    assert processed==np.count_nonzero(code!=255)
    sea=code.ravel()==8;new_area=sum(areas.values())
    assert np.isclose(outer[sea].sum(),new_area,rtol=1e-10)
    # Identify the greatest independently reconstructed side tributaries entering the
    # watered main stem, with at least 2 km of spacing between reported junctions.
    ir=np.flatnonzero((~wet&(code!=255)).ravel());j=ir[wet.ravel()[recipient.ravel()[ir]]]
    ranked=j[np.argsort(outer[j])[::-1]]
    arms=[];features=[]
    for donor in ranked:
        if outer[donor]<1 or len(arms)>=12:break
        sink=recipient.ravel()[donor];r,x=divmod(int(sink),w)
        if any(np.hypot((r-g[0])*ns,(x-g[1])*ew[r])<2000 for g in [v['junction_fine_yx'] for v in arms]):continue
        line=[int(sink),int(donor)];current=int(donor);length=0.
        while True:
            y,col=divmod(current,w)
            inlet=[]
            for v,u in MOVES[:-1]:
                yy,xx=y+int(v),col+int(u)
                if 0<=yy<h and 0<=xx<w and recipient[yy,xx]==current:
                    inlet.append(yy*w+xx)
            if not inlet:break
            prev=max(inlet,key=lambda i:total[i])
            yy,xx=divmod(prev,w);length+=np.hypot((yy-y)*ns,(xx-col)*ew[y])
            line.append(prev);current=prev
        y0,x0=divmod(current,w)
        path=np.array(line[::-1]);rawy,rawx=np.divmod(path,w)
        assert np.all(np.diff(field[rawy,rawx])<0.)
        name=f'P9-side-{len(arms)+1:02d}'
        properties=dict(name=name,junction_fine_yx=[r,x],contributing_new_area_km2=float(outer[donor]),
            full_drainage_area_km2=float(total[donor]),head_m=float(field[y0,x0]),junction_stage_m=float(field[r,x]),
            dominant_upstream_path_km=float(length/1000),verified_flow_edges=len(line)-1)
        arms.append(properties)
        features.append(dict(type='Feature',properties=properties,geometry=dict(type='LineString',
            coordinates=np.column_stack((lon[rawx],lat[rawy],field[rawy,rawx])).tolist())))
    assert arms and max(v['dominant_upstream_path_km'] for v in arms)>10.
    # Coordinates are geographic angles on the Cëaroi sphere, not terrestrial WGS84.
    save(out/'TRIBUTARIES.json',dict(schema='cearoi-lp-drainage-lines-v1',crs='Cearoi geographic, 10512070 m sphere',
        columns=['longitude_deg','latitude_deg','surface_m'],features=features))
    save(out/'CHECK.json',dict(status='PASS',construction=packet.relative_to(HERE).as_posix(),result=file_identity(extra),
        dry_samples=sum(count.values()),dry_area_km2=new_area,dry_samples_by_block=count,dry_area_by_block_km2=areas,
        complete_native_eligible_hills=int(eligible.sum()),complete_native_source_hill_cells=274,source_new_fine_samples=source_new,
        all_combined_terrain_flows_to_verified_east_shore=True,all_original_receivers_and_heights_preserved=True,
        independently_checked_outer_peak_limits=checked_cap,max_outer_above_own_R102_peak_m=cap_residual,
        sampled_new_area_mean_rise_fraction=actual_relief/support_relief,
        max_installed_inner_above_expanded_reference_peak_m=old_cap_residual,
        downstream_boundary_crossings=joins,maximum_raw_downhill_grade=maxgrade,maximum_join_downhill_grade=maxjoin,
        native_marine_contacts=extra_shores,independent_tile_crossings=seams,marine_terminals=int(sea.sum()),joined_cells=processed,
        added_area_at_terminals_km2=float(outer[sea].sum()),tributaries=arms,tributary_lines=file_identity(out/'TRIBUTARIES.json')))

if __name__=='__main__':cli(run)
