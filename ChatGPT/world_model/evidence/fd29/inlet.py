"""Build the ruled short tidewater inlet and positively drained dry floor of red 795 and its tributaries."""
import argparse
from collections import Counter
from importlib.util import spec_from_file_location,module_from_spec
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage,sparse
from scipy.sparse.csgraph import dijkstra
from world_model.lp_fjord_terrain import project,inverse,BLOCK,CRS
from world_model.obligations import declared
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from cearoi_native_geom_v1 import NativeTransform

HERE=Path(__file__).resolve().parent
E=HERE.parent
sys.path.insert(0,str(E/'nc29'))
sp=spec_from_file_location('registered_wet_atlas',E/'nc29/build.py');atlas=module_from_spec(sp);sp.loader.exec_module(atlas)
sp=spec_from_file_location('revised_crossing',E/'of28/build.py');shore=module_from_spec(sp);sp.loader.exec_module(shore)
INDEX='restart/fjords/s13/revised-795-dry-valley-v1.json'
TERRAIN='terrain/fjords/s13/revised-795-dry-valley-50m.npz'
SOURCE='drainage/fjords/s13/carve-profiles-v1.npz'

def save(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8')

def field(slots,tr,p,idx):
    a=p['feature_offsets']
    bounds=[]
    views={}
    for i in slots:
        sl=slice(a[i],a[i+1])
        ys,xs,sc=project(*tr.latlon(*p['native_yx'][sl].T))
        v=np.column_stack((ys,xs,sc,p['width_m'][sl],p['floor_m'][sl],p['chainage_m'][sl]))
        views[int(i)]=v
        rad=np.max(sc*v[:,3]/100)+3
        bounds.extend([v[:,:2].min(axis=0)-rad,v[:,:2].max(axis=0)+rad])
    lo=np.floor(np.min(bounds,axis=0)).astype(int);hi=np.ceil(np.max(bounds,axis=0)).astype(int)+1
    shp=tuple(hi-lo);count=int(np.prod(shp));assert count<=18000000,(shp,count)
    best=np.full(shp,np.inf,np.float32);which=np.full(shp,-1,np.int32);ice=np.full(shp,np.nan,np.float32)
    root_station=np.full(shp,np.nan,np.float32);root_wet_depth=np.full(shp,np.nan,np.float32)
    floor=np.zeros(shp,bool)
    for i in slots:
        for a,b in zip(views[i][:-1],views[i][1:]):
            radius=max(a[2]*a[3],b[2]*b[3])/100.
            y0,x0=np.maximum(lo,np.floor(np.minimum(a[:2],b[:2])-radius).astype(int));y1,x1=np.minimum(hi,np.ceil(np.maximum(a[:2],b[:2])+radius).astype(int)+1)
            if y0>=y1 or x0>=x1:continue
            yy,xx=np.ogrid[y0:y1,x0:x1];dy,dx=b[:2]-a[:2];den=dy*dy+dx*dx
            t=np.clip(((yy+.5-a[0])*dy+(xx+.5-a[1])*dx)/max(den,1.e-16),0,1)
            dd=np.hypot(yy+.5-a[0]-t*dy,xx+.5-a[1]-t*dx)*50/(a[2]+t*(b[2]-a[2]))
            half=(a[3]+t*(b[3]-a[3]))*.5;wet=dd<=half;width=half-dd
            reg=np.s_[y0-lo[0]:y1-lo[0],x0-lo[1]:x1-lo[1]]
            dist=best[reg];update=wet&(dd<dist)
            if i==idx:
                # Resolve multiple nearby segments of the same bent trunk by the closest centre.
                rs=root_station[reg];rs[update]=a[5]+t[update]*(b[5]-a[5])
                zz=root_wet_depth[reg];zz[update]=np.minimum(1,width[update]/100)*(a[4]+t[update]*(b[4]-a[4]))
            floor[reg]|=width>=100.
            dist[update]=dd[update];which[reg][update]=i
            ice[reg][update]=a[4]+t[update]*(b[4]-a[4])
    return lo,which,ice,root_station,root_wet_depth,floor,views

def coast(y,x,base,store,water,original,rows,cols):
    # Do not reapply the historical clear-sea rectangle over the author's redrawn bank.
    reg=load_json(shore.FR/'locate_r1/out/REGISTRATION.json');new=reg['revised'];image=shore.FR/'REVISED.png'
    assert file_identity(image)['sha256']==new['sha256']
    signed=shore.signed(shore.water_image(image)[0]);meta=load_json(store/'restart/fjords/r13-1/revised-grid.json');face=np.array(meta['face_native_yx'])
    y0,x0=np.floor(face-[130,200]).astype(int);src=(y0,x0,shore.signed(original[y0:y0+261,x0:x0+401]<=1))
    box=meta['circled_region_native_yxyx'];wet=shore.coastline(y,x,original,src,signed,new,box)
    c=original[np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)]
    fresh=(water.lake[np.floor(y+.5).astype(int),np.floor(x+.5).astype(int)]>0)|np.isin(c,[2,3])
    revised=(y>=box[0]-8)&(y<=box[2]+8)&(x>=box[1]-8)&(x<=box[3]+8)
    for b in water.boxes:
        wet|=~revised&(y>=b['y0'])&(y<=b['y1'])&(x>=b['x0'])&(x<=b['x1'])
    rwet_or_bed=np.full(len(y),np.nan,np.float32)
    for k in ['shelf','mouth']:
        # Use only literal occupied bed points; the fine revised mouth supersedes its shelf sample.
        with np.load(store/meta['products'][k]) as z:
            along,across,bed=z['along_m'],z['across_m'],z['bed_m']
        uv=(np.column_stack((y,x))-face)@meta['native_to_along_across_m']
        cidx=np.rint((uv[:,0]-along[0])/(along[1]-along[0])).astype(int)
        ridx=np.rint((uv[:,1]-across[0])/(across[1]-across[0])).astype(int)
        mask=np.flatnonzero((cidx>=0)&(ridx>=0)&(cidx<len(along))&(ridx<len(across)))
        vals=bed[ridx[mask],cidx[mask]];ok=np.isfinite(vals)
        rwet_or_bed[mask[ok]]=vals[ok]
    return wet,fresh,np.isfinite(rwet_or_bed),rwet_or_bed,meta

def mask_atlas(seg,water,grid):
    by_bx=grid//BLOCK;tile_names,group=np.unique(by_bx,axis=0,return_inverse=True)
    roles=np.zeros(len(grid),np.uint8);owners=np.full(len(grid),-1,np.int32)
    for i,(by,bx) in enumerate(tile_names):
        pos=np.flatnonzero(group==i)
        if not len(seg.members(by,bx)):continue
        bed,win,other,alt,_=seg.render(by,bx)
        role,features,_,_=water.roles(by,bx,bed,win,other,alt,seg.stage)
        yy,xx=(grid[pos]%BLOCK).T;roles[pos]=role[yy,xx]
        fw=np.full(role.shape,-1,np.int32);fw[role==1]=features
        owners[pos]=fw[yy,xx]
    return roles,owners

def graph(allowed,lo,head,scale,grade):
    rr,cc=np.where(allowed);indices=np.full(allowed.shape,-1,np.int32);indices[rr,cc]=np.arange(len(rr))
    links=[];terms=[];cost=[]
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
        nr=rr+dy;nc=cc+dx
        ok=(nr>=0)&(nc>=0)&(nr<allowed.shape[0])&(nc<allowed.shape[1]);src=np.flatnonzero(ok)
        dest=indices[nr[ok],nc[ok]];keep=dest>=0;src=src[keep];dest=dest[keep]
        if dy and dx:
            # No point connection between two touching corners of otherwise separated valleys.
            keep=allowed[rr[src]+dy,cc[src]]|allowed[rr[src],cc[src]+dx]
            src,dest=src[keep],dest[keep]
        step=50*np.hypot(dy,dx)/(.5*(scale[rr[src],cc[src]]+scale[rr[dest],cc[dest]]))
        rates=.5*(grade[rr[src],cc[src]]+grade[rr[dest],cc[dest]])
        links.append(src);terms.append(dest);cost.append(step*rates*.001)
    network=sparse.coo_matrix((np.concatenate(cost),(np.concatenate(links),np.concatenate(terms))),shape=(len(rr),len(rr))).tocsr()
    seed=int(indices[tuple(head)]);assert seed>=0
    z,prev=dijkstra(network,directed=False,indices=seed,return_predecessors=True)
    ok=np.isfinite(z);linear=np.flatnonzero(ok);lookup=np.full(len(z),-1,np.int32);lookup[linear]=np.arange(len(linear))
    pred=prev[ok].astype(np.int64);normal=pred>=0;pred[normal]=lookup[pred[normal]];pred[~normal]=-1
    return np.column_stack((rr[ok]+lo[0],cc[ok]+lo[1])),z[ok],pred,ok,rr,cc

def main(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,policy,seg,water,_,ident,key=atlas.get_inputs()
    tr=NativeTransform.from_json(base/atlas.FRAME)
    with np.load(store/SOURCE) as z:
        p={k:z[k] for k in ('root_index','feature_id','feature_offsets','native_yx','width_m','floor_m','chainage_m','grade_m_per_km','source_role','parent_index')}
    i=np.flatnonzero(p['feature_id']=='LP_trunk_795').item()
    slots=np.flatnonzero(p['root_index']==i);assert len(slots)==76
    assert not np.isin(seg.owner,slots).any(),'Wet atlas must reserve this whole family'
    lo,owner,ice,station,ice_root,floor,views=field(slots,tr,p,i)
    regs=np.column_stack(np.where(owner>=0));rg,cg=regs.T;grid=regs+lo
    lat,lon=inverse(grid[:,0]+.5,grid[:,1]+.5)
    y=(lat-water.y0)/water.dy;x=(lon-water.x0)/water.dx
    nb=[int(np.floor(y.min())),int(np.floor(x.min())),int(np.ceil(y.max()+1)),int(np.ceil(x.max()+1))]
    declared.require_inside('lp',nb,root=base)
    with np.load(base/shore.NATIVE) as z:original=z['cls']
    wet,fresh,prior_marine,prior_bed,meta=coast(y,x,base,store,water,original,rg,cg)
    del original
    roles,foreign_owner=mask_atlas(seg,water,grid)
    blocked=np.zeros_like(owner,bool);blocked[rg,cg]=wet|fresh|prior_marine|np.isin(roles,[1,2,4,5,6])
    salt=np.zeros_like(blocked);salt[rg,cg]=wet&~fresh
    # The authenticated mouth cap is connected to the proved tidal pocket. Grow only inside
    # the root envelope; a disconnected salt spot along the remaining valley cannot enter the inlet.
    confirmed=load_json(E/'fm29/north_r1/out/NORTHERN.json')['closest_connected_wet_native_yx']
    srow,scol,_=project(*tr.latlon(*confirmed));ds=(rg+lo[0]+.5-srow)**2+(cg+lo[1]+.5-scol)**2
    yes=np.flatnonzero(wet&np.isfinite(station[rg,cg])&(station[rg,cg]<1000))
    j=yes[int(np.argmin(ds[yes]))];assert np.sqrt(ds[j])*50<200
    start=np.zeros_like(blocked);start[rg[j],cg[j]]=True
    inlet=ndimage.binary_propagation(start,mask=np.isfinite(station)&salt)
    assert 1500<station[inlet].max()<2600
    far=float(station[inlet].max())
    # The short inlet occupies the true sea side of the revised shore. A small graded land tie extends
    # between its tidal head and the original flat valley floor inside the marked mouth corridor.
    heads=inlet&(station>=far-100)
    nearhead=ndimage.distance_transform_edt(~heads)
    core=(floor|(np.isfinite(station)&(nearhead<=32)))&~blocked
    adjacent=ndimage.binary_dilation(heads)&core
    if not np.any(adjacent):raise ValueError('No allowed dry cell touches the short inlet head')
    jj=np.flatnonzero(adjacent);kk=jj[np.nanargmax(np.nan_to_num(station.flat[jj],nan=-1))]
    hy,hx=np.unravel_index(kk,owner.shape)
    oy,ox=np.where(heads[max(0,hy-1):hy+2,max(0,hx-1):hx+2]);oy+=hy-1;ox+=hx-1
    tide_i=np.argmin(np.hypot(oy-hy,ox-hx));tide=np.array([oy[tide_i],ox[tide_i]])
    sc=np.full(owner.shape,1.,np.float32);sc[rg,cg]=project(lat,lon)[2]
    grade=np.zeros_like(sc);grade[rg,cg]=p['grade_m_per_km'][owner[rg,cg]]
    dry,z,pred,ok,rr,cc=graph(core,lo,(hy,hx),sc,grade)
    dy,dx=(dry-lo).T;z+=float(np.hypot(*(tide-[hy,hx]))*50/sc[hy,hx]*grade[hy,hx]*.001)
    z=z.astype('float32');kids=np.flatnonzero(pred>=0);assert (z[kids]>z[pred[kids]]).all()
    assert (np.max(np.abs(dry[kids]-dry[pred[kids]]),axis=1)<=1).all()
    other_wet={str(r):int(np.sum(roles==r)) for r in np.unique(roles) if r}
    wr,wc=np.where(inlet);wn=np.column_stack((wr,wc))+lo
    # Both bank walls and the landward end of the tidal pocket terminate at 0 m.
    shore_dist=ndimage.distance_transform_edt(inlet)[wr,wc]*50/sc[wr,wc]
    damp=np.minimum(np.clip(shore_dist/100,0,1),np.clip((far-station[wr,wc]+25)/300,0,1))
    marine_bed=np.minimum(-.015,ice_root[wr,wc]*damp).astype('float32')
    previous=np.full(owner.shape,np.nan,np.float32);previous[rg,cg]=prior_bed
    take=np.isfinite(previous[wr,wc]);marine_bed[take]=previous[wr[take],wc[take]]
    # A distinct existing atlas candidate retains its own bed in stack composition.
    ix=np.full(owner.shape,-1,np.int32);ix[rg,cg]=roles;wet_role=ix[wr,wc]
    active=wet_role==1
    # Exact inherited bed for already installed co-occupants from the published wet atlas constructor.
    for by,bx in np.unique(wn[active]//BLOCK,axis=0):
        k=np.flatnonzero(active&np.all(wn//BLOCK==[by,bx],axis=1));yy,xx=(wn[k]%BLOCK).T
        bb,win,ot,alt,_=seg.render(by,bx);ro,_,val,_=water.roles(by,bx,bb,win,ot,alt,seg.stage)
        restored=np.full(ro.shape,np.nan,np.float32);restored[ro==1]=val;marine_bed[k]=restored[yy,xx]
    assert np.all(np.isfinite(marine_bed)&(marine_bed<0)) and not blocked[dy,dx].any()
    fields=dict(dry_grid_rc=dry.astype(np.int32),dry_height_m=z,dry_receiver_index=pred.astype(np.int32),dry_feature=owner[dy,dx],
        ancient_center_floor_m=ice[dy,dx],inlet_grid_rc=wn.astype(np.int32),inlet_bed_m=marine_bed,inlet_stage_m=np.zeros(len(wn),np.float32),
        terminal_wet_grid_rc=(tide+lo).astype(np.int32),source_family_features=slots.astype(np.int32),dry_source_role=p['source_role'][owner[dy,dx]])
    dest=args.work/'inlet.npz';np.savez_compressed(dest,**fields)
    reached=set(owner[dy,dx].tolist());dryfeat=Counter(map(int,owner[dy,dx]));plate=Counter(map(int,p['source_role'][owner[dy,dx]]))
    record=dict(schema='revised-lp-795-present-valley-v1',ruling='Keep my revised bank. Let the short inlet end there and continue inland as a dry glacial valley.',
         decision='D-121',supersedes={'wet_family_root_id':int(i),'wet_family_source_slots':slots.tolist()},terrain=TERRAIN,
         source_ice_bed=SOURCE,profile_identity=ident,wet_atlas=key,registration=meta['shore_source_sha256'],native_bbox=nb,
         grid_bbox=[*lo.tolist(),*(lo+owner.shape).tolist()],crs=CRS,cell_corner_convention='Centre of cell r,c is at 50*(r+0.5), 50*(c+0.5) in the registered LP fjord atlas row/column projection.',
         dry_drainage='Each dry cell has one strictly lower eight-neighbour receiver. Exactly one terminal dry cell drops into the saved tidewater head. The positive drop uses the measured distance between the two cells and the local registered branch grade.',
         dry_surface='Connected floor more than 100 m inboard of the historic trend-line waterline, plus the short terrestrial approach at the tidal head. The map supersedes historic water and trough-bed assumptions for this family. Flanks outside the supported floor remain a separate construction.',
         authority_groups={'1':'red main','2':'drawn red side','3':'orange main','4':'drawn orange side','5':'generated secondary','6':'generated tertiary'},
         family_members=len(slots),members_with_draining_floor=len(reached),unrepresented_members=[p['feature_id'][q].item() for q in slots if q not in reached],
         physical_dry_cells=len(dry),hydraulic_outlet_count=int((pred<0).sum()),positive_grade_m_per_km=[float(grade[dy,dx].min()),float(grade[dy,dx].max())],
         dry_height_m_range=[float(z.min()),float(z.max())],inlet_cells=len(wn),inward_trim_km=far/1000,
         inlet_bed_m_range=[float(marine_bed.min()),float(marine_bed.max())],dry_owner_cells=dict(dryfeat),dry_cells_by_source_role=dict(plate),
         actual_sea_or_freshwater_masked=int(np.sum(wet|fresh)),wet_atlas_roles_masked=other_wet,disconnected_dry_floor_cells=int((~ok).sum()),
         former_floor_candidates=int(floor.sum()),unresolved_outer_flank_or_bank_cells=int(np.sum((owner>=0)&~floor&~blocked)),
         terminal_wet_grid_rc=fields['terminal_wet_grid_rc'].tolist(),retained_d120_bed_cells=int(take.sum()),existing_atlas_wet_samples=int(active.sum()))
    assert record['hydraulic_outlet_count']==1
    save(args.out/'OVERRIDE.json',record)
    files={TERRAIN:(dest,file_identity(dest)),INDEX:(args.out/'OVERRIDE.json',file_identity(args.out/'OVERRIDE.json'))}
    receipt=publish(store,'lp-fjord-revised-795-dry-valley-v1',files,dict(dry_cells=len(dry),wet_cells=len(wn),family=len(slots)),policy,args.work)
    save(args.out/'BUILD.json',dict(status='PASS',index=INDEX,terrain=TERRAIN,manifest=receipt['manifest'],manifest_sha256=receipt['sha256']))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);a.work.mkdir(exist_ok=True,parents=True)
    try:main(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
