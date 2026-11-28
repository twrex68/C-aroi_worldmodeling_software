"""Review-only carving of the actual LP-F3 531 family. All dimensions are projected metres."""
import hashlib
import math
import numpy as np
from scipy import ndimage
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial import cKDTree
from rasterio.transform import rowcol
from rasterio.windows import from_bounds
from world_model.lp_production_store import publish
from scout import *
from world_model.obligations import declared

FAMILY='LP_trunk_531'
ORANGE='LP_branch_o1605'
# Follows the three drawn approaches above the sea contact and preserves a collar around the cut.
BOUNDS=(239000,807250,265000,829250)
NATIVE='v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
NO=-9999.
PITCH=50.
KEYS=('root_index','parent_index','source_role','feature_id','feature_offsets','native_yx','chainage_m','width_m','floor_m','stage_m','source_start_m','parent_station_m','grade_m_per_km','plate')
def norm(x):return np.linalg.norm(x,axis=-1)
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def vector(x):
    return x/np.maximum(norm(x)[:,None],1.e-12)
def write_tile(path,data,crs,aff,names):
    with rasterio.open(path,'w',driver='GTiff',width=data.shape[2],height=data.shape[1],count=len(data),
           dtype='float32',crs=crs,transform=aff,nodata=NO,tiled=True,blockxsize=128,blockysize=128,compress='deflate',predictor=3) as ds:
        ds.write(data.astype('float32'))
        for i,label in enumerate(names,1):ds.set_band_description(i,label)

def oldcut(t,xy,s,w,z,scale,root,first_root):
    best=np.full(t.shape[:-1],np.inf);result=best.copy()
    for j,(a,b) in enumerate(zip(xy[:-1],xy[1:])):
        ab=b-a;den=ab@ab
        if den<1.e-9:continue
        radius=max(w[j],w[j+1])*.5*scale
        inside=(abs(t[:,:,0]-(a[0]+b[0])*.5)<abs(ab[0])*.5+radius)&(abs(t[:,:,1]-(a[1]+b[1])*.5)<abs(ab[1])*.5+radius)
        yy,xx=np.where(inside)
        if not len(yy):continue
        v=t[yy,xx]-a;q=v@ab/den;f=np.clip(q,0,1);dist=norm(v-f[:,None]*ab)
        rad=(w[j]+f*(w[j+1]-w[j]))*.5*scale
        ok=(dist<rad)&(dist<best[yy,xx])
        if first_root and j==0:ok&=q>=0
        if not ok.any():continue
        y,x=yy[ok],xx[ok];best[y,x]=dist[ok]
        result[y,x]=(z[j]+f[ok]*(z[j+1]-z[j]))*np.minimum(1,(rad[ok]-dist[ok])/scale/100)
    return result

def curve(xy,s,w,z,forks,scale):
    # Mandatory source vertices and all child attachments remain exact interpolants, including turns.
    q=np.unique(np.clip(np.r_[s,forks],s[0],s[-1]))
    q=q[np.r_[True,np.diff(q)>1.e-3]]
    pts=np.column_stack([np.interp(q,s,xy[:,k]) for k in range(2)])
    leg=np.diff(pts,axis=0);dx=np.diff(q);v=leg/dx[:,None]
    tang=np.vstack((v[0],(v[:-1]*dx[1:,None]+v[1:]*dx[:-1,None])/(dx[1:]+dx[:-1])[:,None],v[-1]))
    # A cusp in the marked stroke slows the tangent instead of cutting across the inner spur.
    bend=np.sum(vector(leg[:-1])*vector(leg[1:]),axis=1)
    tang[1:-1]*=np.clip((1+bend)/1.4,.15,1)[:,None]
    inter=CubicHermiteSpline(q,pts,tang,axis=0)
    stations=np.unique(np.r_[q,np.arange(0,q[-1],18.)])
    linear=np.column_stack([np.interp(stations,q,pts[:,k]) for k in range(2)])
    delta=inter(stations)-linear
    limit=np.minimum(210.,np.interp(stations,s,w)*.12)*scale
    delta*=np.minimum(1.,limit/np.maximum(norm(delta),1.e-12))[:,None]
    axis=linear+delta
    return stations,axis,np.interp(stations,s,w),np.interp(stations,s,z),float(norm(delta).max())

def close_range(t,bb):
    inside=(t[:,:,0]>=bb[0])&(t[:,:,0]<=bb[2])&(t[:,:,1]>=bb[1])&(t[:,:,1]<=bb[3])
    iy,ix=np.where(inside)
    if not len(ix):return None
    return np.s_[iy.min():iy.max()+1,ix.min():ix.max()+1]

def build(a):
    base=Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp",[0,0,7572,8192],root=base)
    tf=NativeTransform.from_json(base/FRAME)
    with np.load(STORE/PRO) as f:p={k:f[k] for k in KEYS}
    with rasterio.open(STORE/VRT) as ds:
        win=from_bounds(*BOUNDS,ds.transform).round_offsets().round_lengths()
        old=ds.read(window=win);aff=ds.window_transform(win);crs=ds.crs
    yy,xx=np.indices(old.shape[1:]);X=aff.c+(xx+.5)*50;Y=aff.f-(yy+.5)*50
    t=np.stack([X,Y],axis=-1);H,W=xx.shape
    lo,la=transform(crs,GEOG,X.ravel(),Y.ravel())
    la=np.reshape(la,(H,W));lo=np.reshape(lo,(H,W))
    lat0,lon0=tf.latlon(0,0);lat1,lon1=tf.latlon(1,1)
    ny=(la-lat0)/(lat1-lat0);nx=(lo-lon0)/(lon1-lon0)
    ry,rx=np.floor(ny+.5).astype(int),np.floor(nx+.5).astype(int)
    with np.load(base/NATIVE) as orig:
        cls=orig['cls'][ry,rx];lake=orig['lake_id'][ry,rx]
    protected=(cls<=3)|(lake>0)
    # Compare each different registered family against the candidate on its unchanged, physical original cut.
    off=p['feature_offsets']; feat=np.repeat(np.arange(len(off)-1),np.diff(off))
    g=p['native_yx']; nearby=(g[:,0]>ny.min()-22)&(g[:,0]<ny.max()+22)&(g[:,1]>nx.min()-32)&(g[:,1]<nx.max()+32)
    ids=np.unique(feat[nearby]);root=np.flatnonzero(p['feature_id']==FAMILY).item()
    assert p['plate'][root]==3 and np.all(p['stage_m'][ids]==0)
    target=np.full((H,W),np.inf);foreign=target.copy();proposed=target.copy()
    dry=target.copy();limit_own=np.zeros_like(dry);oldown=np.full((H,W),-1,np.int32)
    signed=np.full((H,W),-np.inf);pilot_owner=oldown.copy()
    rec=[];pack={}
    norway_check=HERE/'check_r1/out/CHECK.json'
    analogue=load_json(norway_check)['norway']
    # Invert the dimensionless Norwegian median across-channel shoulder depth at 68% of half-width.
    shape_power=np.log1p(-analogue['shoulder_depth_ratio_p10_p50_p90'][1])/np.log(.68)
    for i in ids:
        a0,b=off[i:i+2];sl=slice(a0,b)
        xy=worldxy(tf,crs,g[sl]);s=p['chainage_m'][sl];w=p['width_m'][sl];z=p['floor_m'][sl]
        keep=np.r_[True,np.diff(s)>.002]
        xy,s,w,z=(v[keep] for v in (xy,s,w,z))
        if len(s)<2:continue
        own=p['root_index'][i]==root
        margin=w.max()*.53+(2400 if own else 0)+300
        sel=close_range(t,(*tuple(xy.min(axis=0)-margin),*tuple(xy.max(axis=0)+margin)))
        if sel is None:continue
        pos=t[sel]
        # Ground correction in a small conformal chart; use the actual per-feature midlatitude.
        lat=float(np.mean(tf.latlon(*g[sl].T)[0]));n=np.sin(np.deg2rad(70))
        local_scale=(np.cos(np.deg2rad(70))/np.cos(np.deg2rad(lat)))*(np.tan(np.pi/4+np.deg2rad(70)/2)/np.tan(np.pi/4+np.deg2rad(lat)/2))**n
        oldz=oldcut(pos,xy,s,w,z,local_scale,own,p['parent_index'][i]<0)
        if not own:
            np.minimum(foreign[sel],oldz,out=foreign[sel]);continue
        ident=str(p['feature_id'][i]);role=int(p['source_role'][i]);oldown[sel][oldz<target[sel]]=i
        np.minimum(target[sel],oldz,out=target[sel])
        forkids=np.flatnonzero(p['parent_index']==i)
        stations,axis,width,floor,deviation=curve(xy,s,w,z,p['parent_station_m'][forkids],local_scale)
        if role>=5:
            # These are generated tributaries. Keep the attachment and head, but
            # allow their axes to swing along a bedrock spur between those points.
            u0=stations/stations[-1]
            chord=axis[-1]-axis[0];unit=chord/max(np.linalg.norm(chord),1.)
            normal=np.array([-unit[1],unit[0]])
            phase=(int(i)*.61803398875%1)*2*np.pi
            bow=np.sin(np.pi*u0)**2*(.12*np.sin(phase)+.052*np.sin(2*np.pi*u0+phase))
            axis=(1-u0[:,None])*axis[0]+u0[:,None]*axis[-1]+bow[:,None]*np.linalg.norm(chord)*normal
        dirn=vector(np.gradient(axis,axis=0));delta=pos.reshape(-1,2)
        dist,near=cKDTree(axis).query(delta,workers=1)
        offxy=delta-axis[near];direction=dirn[near]
        along=np.sum(offxy*direction,axis=1)/local_scale
        lateral=(offxy[:,0]*direction[:,1]-offxy[:,1]*direction[:,0])/local_scale
        st=np.clip(stations[near]+along,0,s[-1]);rad=np.interp(st,s,w)/2
        frac=st/s[-1];phase=(int(i)*.61803398875%1)*2*np.pi
        # Broad erosion bays between the registered mouth, midpoint and head width stations.
        # The eye of the O1605 branch has two distinct rock noses; the main 531 neck opens inland.
        source=p['source_start_m'][i];mid=s[np.argmin(abs(w-(.5*(w[0]+w[-1]))))]
        # Middle control is the break of the two linear source-width trends, not half the physical length.
        dw=np.diff(w)/np.diff(s);interior=np.arange(1,len(s)-1)
        change=abs(np.diff(dw));choice=interior[(s[interior]>source+1)&(s[interior]<s[-1]-1)]
        if len(choice):mid=s[choice[np.argmax(change[choice-1])]]
        if not source+.01<mid<s[-1]-.01:mid=(source+s[-1])/2
        part=np.interp(st,[source,mid,s[-1]],[0,.5,1.])
        gate_w=np.sin(2*np.pi*part)**2
        if ident==ORANGE:
            bank_shape=.15*np.exp(-((st-5200)/2300)**2)-.16*np.exp(-((st-10100)/1800)**2)+.11*np.exp(-((st-15700)/2400)**2)
            skew=.18*np.tanh((st-8200)/3200)
        elif ident==FAMILY:
            bank_shape=.13*np.exp(-((st-10200)/3400)**2)-.09*np.exp(-((st-16500)/3000)**2)
            skew=.14*np.sin(st/4750-.3)
        else:
            bank_shape=.115*np.sin(st/1430+phase)+.045*np.sin(st/545+phase*.6)
            skew=.14*np.sin(st/2050+phase)
        # Conjugate outward/inward margins preserve each surveyed full width at its signed station.
        side=np.sign(lateral);rr=rad*(1+gate_w*(bank_shape+side*skew))
        if role>=5:
            # Major drawn valleys carry most of the ice. Give subordinate arms
            # a converging head and a hanging floor above the parent upstream.
            rr*=np.maximum(.16,(.84-.59*smooth(frac))*(1+.13*np.sin(st/1040+phase)))
        cross=abs(lateral)/rr
        beyond=np.maximum(0,along)*(near==len(stations)-1)
        before=np.maximum(0,-along)*(near==0)
        # Ends rise up a recessed, rounded valley head along flow, narrower than a circular stamp.
        axial=beyond/np.maximum(1,rr*(.68 if role<=4 else .50))
        if p['parent_index'][i]<0:axial+=before/1.
        else:axial+=before/np.maximum(1,rr*.76)
        u=np.hypot(cross,axial);margin_m=(1-u)*rr
        f=np.interp(st,s,z);ridge=np.sin(st/510.+phase+2.4*side*cross)*np.sin(st/1170.+phase*.7)
        exponent=shape_power+.27*np.tanh(side*.55+np.sin(st/2540+phase))
        if role>=5:
            f*=1.-(.46+.16*np.sin(phase))*smooth(frac)
        bed=f*(1-np.minimum(1,u)**exponent)
        bed+=(-f)*.07*ridge*np.clip(u,0,1)**1.2*(1-np.clip(u,0,1))
        # Shape up to 2.2 km of glacial wall. Spurs are strongest between adjacent valley incisions.
        uphill=np.maximum(0,-margin_m)
        slope=.335+.074*np.sin(st/1540+phase)+.037*side
        gully=(.5+.5*np.cos(st/630+side*uphill/1050+phase+1.48*np.sin(st/1840)))**5
        rock=(.5+.5*np.sin(st/206+uphill/375+phase))*(.5+.5*np.cos(st/710-uphill/1460+phase))
        height=uphill*slope*(1-.36*gully+.105*rock)*(1-.105*smooth(uphill/2200))
        zz=np.where(u<1,bed,np.inf).reshape(pos.shape[:2])
        proposed[sel]=np.minimum(proposed[sel],zz)
        take=margin_m.reshape(zz.shape)>signed[sel];pilot_owner[sel][take]=i
        signed[sel]=np.maximum(signed[sel],margin_m.reshape(zz.shape))
        wall=np.where((uphill>0)&(uphill<=2200),height,np.inf).reshape(zz.shape)
        dry[sel]=np.minimum(dry[sel],wall)
        pack[str(i)]=np.column_stack([stations,axis,floor,width])
        rec.append(dict(id=ident,i=int(i),role=role,knots=len(s),samples=len(stations),length_m=float(s[-1]),max_curve_departure_m=deviation/local_scale,
            width_station_m=[float(source),float(mid),float(s[-1])]))
    prior=old[0];oldwet=old[1]!=NO
    reconstructed=np.minimum(target,foreign)
    both=np.isfinite(reconstructed)&oldwet
    residual=np.zeros_like(dry);residual[both]=abs(reconstructed[both]-prior[both])
    mismatch=(np.isfinite(reconstructed)!=oldwet)|(residual>.10)
    keep_other=(foreign<=target+.0001)&np.isfinite(foreign)
    protected|=mismatch|keep_other|((prior!=NO)&~oldwet)
    edge=np.minimum.reduce((xx,yy,W-1-xx,H-1-yy));blend=smooth((edge-6)/30)
    protected|=(blend==0)
    solid=np.isfinite(proposed);old_margin=(ndimage.distance_transform_edt(oldwet)-ndimage.distance_transform_edt(~oldwet))*50
    # A glacier flowing through a fork erodes the shared rock nose. Blend the
    # two approaching margins across a few cells so their intersection is rounded.
    distfield=np.clip(signed,-6000,6000)
    softened=ndimage.gaussian_filter(distfield,5.0,mode='nearest')
    shore=.22*distfield+.78*softened
    wet=((1-blend)*old_margin+blend*shore>0)&~protected
    wet|=protected&oldwet
    # Where a proposed shore retreats over an overlapping established valley, retain that valley at its own depth.
    foreignonly=np.isfinite(foreign)&~protected
    wet|=foreignonly
    nextbed=np.full_like(prior,NO);nextstage=np.full_like(prior,NO)
    prior_ext=np.where(oldwet,prior,old_margin*-0.30)
    newland=np.where(np.isfinite(dry),dry,np.maximum(0,-np.maximum(-6000.,signed))*.30)
    # Form one submarine floor through overlapping tributaries. Smooth only
    # valid submerged samples and preserve the full depth on the authored axes.
    smooth_z=ndimage.gaussian_filter(np.where(solid,proposed,0.),8.0)
    support=ndimage.gaussian_filter(solid.astype(float),8.0)
    smooth_z/=np.maximum(1.e-6,support)
    floor=np.where(solid,.20*proposed+.80*smooth_z,newland)
    for feat in rec:
        if feat['role']>4:continue
        line=pack[str(feat['i'])]
        dist,ix=cKDTree(line[:,1:3]).query(t,workers=1)
        lock=1.-smooth(dist/np.maximum(325.,line[ix,4]*.17))
        floor=np.where(solid& (lock>0),np.minimum(floor,(1-lock)*floor+lock*line[ix,3]),floor)
    trial=np.where(solid,floor,newland)
    shape=(1-blend)*prior_ext+blend*trial
    wetwork=wet&~protected
    nextbed[wetwork]=np.minimum(-.005,np.minimum(shape[wetwork],foreign[wetwork]))
    nextstage[wetwork]=0.
    construct=(~wet)&~protected&np.isfinite(dry)&(signed>=-2200)&(blend>0)
    nextbed[construct]=np.maximum(.005,((1-blend)*np.maximum(0,prior_ext)+blend*newland)[construct])
    nextbed[protected]=prior[protected];nextstage[protected]=old[1,protected]
    # Bounded, bit-exact review alternatives. Both rasters use the original CRS, grid and NoData.
    prefix='fjord-review/LP-F3-531-v3'
    files={};names=('Terrain or submerged bed (m)','Water surface (m)')
    for key,data in [('current',old),('candidate',np.stack([nextbed,nextstage]))]:
        path=a.work/(key+'.tif');write_tile(path,data,crs,aff,names)
        files['terrain/'+prefix+'/'+key+'.tif']=(path,file_identity(path))
    path=a.work/'source-and-restart.npz';np.savez_compressed(path,**pack,protected=protected,collar=(edge<=6),native_marine=(cls<=1),fresh=((cls==2)|(cls==3)|(lake>0)),
        old_family_owner=oldown,foreign_bed_m=np.where(np.isfinite(foreign),foreign,NO).astype('float32'),foreign_wins=keep_other,
        proposal_owner=pilot_owner,plate_count=np.unique(p['plate'][p['root_index']==root]))
    files['restart/'+prefix+'/source-and-restart.npz']=(path,file_identity(path))
    mark=next(q for q in load_json(MARKS) if q['trunk']['id']==FAMILY);place=tf.latlon(mark['branch']['centreline_native'][-1]['y'],mark['branch']['centreline_native'][-1]['x'])
    opened=wet&~oldwet;closed=oldwet&~wet
    report=dict(status='PASS',active=False,plate='LP-F3',family=FAMILY,orange=ORANGE,projected_bounds_m=BOUNDS,shape=[H,W],pitch_m=PITCH,raw_ink_hits=[q['raw_ink_hits'] for q in mark['original_sources']],
      sources=dict(vrt=VRT,vrt_sha256=file_identity(STORE/VRT)['sha256'],profiles=PRO,profiles_sha256=file_identity(STORE/PRO)['sha256'],marks_sha256=file_identity(MARKS)['sha256'],
       norway_source=load_json(base/NORWAY)['source'],norway_branch_stats_sha256=file_identity(base/NORWAY)['sha256'],
       norway_section_evidence_sha256=file_identity(norway_check)['sha256'],norway_section_dem_sha256=analogue['sha256'],
       builder_sha256=file_identity(Path(__file__))['sha256'],geometry_helpers_sha256=file_identity(HERE/'scout.py')['sha256']),
      representative_norway_shoulder_ratio=analogue['shoulder_depth_ratio_p10_p50_p90'][1],cross_section_exponent=float(shape_power),
      latitude_longitude=list(map(float,place)),features=rec,neighbor_candidates=len(ids),unmodified_foreign_winners=int(keep_other.sum()),baseline_mismatch_protected=int(mismatch.sum()),
      original_wet=int(oldwet.sum()),proposed_wet=int(wet.sum()),opened=int(opened.sum()),closed=int(closed.sum()),review_dry_wall_samples=int(construct.sum()),retained_protections=int(protected.sum()),
      changed_bed=int(np.sum((prior!=nextbed)&oldwet&wet)),dry_wall_height_range=[float(nextbed[construct].min()),float(nextbed[construct].max())],paths=list(files))
    index=a.work/'restart.json';save(index,report);files['restart/'+prefix+'/restart.json']=(index,file_identity(index))
    batch='fjord-visual-review-lp-f3-531-v3'
    receipt=publish(STORE,batch,files,dict(review_only=True,activation=False,plate='LP-F3',junction=FAMILY),load_json(POLICY),a.work)
    report['release']='releases/'+batch+'.json';save(a.out/'BUILD.json',report)
if __name__=='__main__':dispatch(build)
