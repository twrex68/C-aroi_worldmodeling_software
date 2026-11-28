"""Restore the signed shallow head; fit the glacial-valley apron to its measured margin."""
import hashlib
import tempfile
from fjord_site import *
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from build import HALO,tile
from fine import constrain
from faces import fit_faces


def smoothstep(x):
    v=np.clip(x,0.,1.)
    return v*v*(3.-2.*v)


def inlet(d,base,ref,land,detail,m,rec,profile,tf,aff):
    """Restore the measured head between the last full marine section and its signed zero crossing."""
    wet=d[1]==0.
    old_wet=base[1]==0.
    r,c,z,s=station_cells(rec['parent'],profile,tf,aff,maximum_level=0.)
    old=old_wet[r,c]
    missing=old&(z<-1.)&~nd.maximum_filter(wet,3)[r,c]
    if not missing.any():
        # Independent predecessor survey located the historical defect at this measured point.
        missing=old&(s==285025.)
        if not missing.any():raise ValueError('Signed head profile did not reproduce')
    # The last 0.8 km of fully visible inlet provides the seaward blending length.
    start=s[missing].min()-800.
    reach=old&(s>=start)
    axes=np.zeros_like(wet);axes[r[reach],c[reach]]=True
    distance=nd.distance_transform_edt(~axes)*50.
    # The signed parent bed tends to exactly zero at the head. Its measured
    # planform defines the permissible inundation and sets both shoulders.
    marine=old_wet&(base[0]<0)
    fixed=m['fixed']|m['drawn_pins']|(ref[0]!=NO)|(land&~detail)
    margin=50.*nd.distance_transform_edt(marine)
    # Keep the existing full-wet approach and nearby side branches. Spread the
    # correction using the measured half-width around each station, capped by
    # its distance back to the original shore where the prior bed is subtidal.
    radius=np.zeros(wet.shape)
    radius[r[reach],c[reach]]=np.clip(margin[r[reach],c[reach]],70.,300.)
    closest=nd.distance_transform_edt(~axes,return_distances=False,return_indices=True)
    width=nd.gaussian_filter(radius[tuple(closest)],2.)
    marine_core=marine&(distance<=width)
    core=marine_core&~fixed
    # Extend the local height correction continuously into the enclosing slope.
    # Elevations in the medial zone recover the actual signed bathymetry.
    prior_edge=nearest_field(base[0],marine_core)
    distcore=50.*nd.distance_transform_edt(~marine_core)
    terrain=d[0].copy()
    valid=(terrain!=NO)&~fixed&~((base[0]!=NO)&~old_wet)
    # Preserve short-wavelength rock texture in the lowering envelope.
    surface=nearest_field(terrain,terrain!=NO)
    rocky=surface-nd.gaussian_filter(surface,3.)
    cap=prior_edge+.105*distcore+.00018*distcore**2+rocky*smoothstep(distcore/320.)*.35
    proposed=np.minimum(terrain,cap)
    altered=valid&(distcore<1100)&(core|(~wet&(distcore>0.)))
    d[0,altered]=np.maximum(.01,proposed[altered])
    d[:,core]=base[:,core]
    d[1,altered&~core]=NO
    return dict(signed_head_start_m=float(start),signed_subtidal_end_m=float(s[reach].max()),
                prior_wet_section_samples=int(reach.sum()),wet_core=int(core.sum()),dry_shoulder=int((altered&~core).sum()),
                previously_dry_now_wet=int((core&~wet).sum()))


def nearest_field(field,valid):
    where=nd.distance_transform_edt(~valid,return_distances=False,return_indices=True)
    return field[tuple(where)].astype('float64')


def minimum_new_neighbor(source,frozen):
    """Lower bound implied by every original steepest descent to an original neighbour."""
    size=source.shape;pad=np.pad(source,1,constant_values=NO);best=np.zeros(size)
    for dy,dx in [(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]:
        n=pad[1+dy:1+dy+size[0],1+dx:1+dx+size[1]]
        best=np.maximum(best,np.where(n!=NO,(source-n)/(50*np.hypot(dy,dx)),0.))
    lower=np.full(size,-np.inf)
    for dy,dx in [(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]:
        floor=np.where(frozen,source-best*(50*np.hypot(dy,dx))+.025,-np.inf)
        shifted=np.pad(floor,1,constant_values=-np.inf)
        lower=np.maximum(lower,shifted[1-dy:1-dy+size[0],1-dx:1-dx+size[1]])
    return lower


def regional_raw(geo,ds,approved,rec):
    row,col=rec['tile'];n=SIZE+2*HALO
    aff=from_origin((col*SIZE-HALO)*50.,-(row*SIZE-HALO)*50.,50.,50.)
    old=previous(ds,aff,(n,n));sea=shelf(STORE,aff,(n,n),ds.crs)
    on=sea[0]!=NO;old[:,on]=sea[:,on]
    measured=old.copy();dry=(old[0]!=NO)&(old[1]==NO);measured[:,dry]=NO
    with MemoryFile() as mem:
        with mem.open(driver='GTiff',count=2,width=n,height=n,dtype='float32',crs=ds.crs,transform=aff,nodata=NO) as temp:temp.write(measured)
        with mem.open() as src:
            result,why=tile(geo,src,approved,(row,col),captures=(HALO,HALO,HALO,HALO),regional=True)
    if result is None:raise ValueError(why)
    return result[0],old,aff


def estuary(d,base,ref,land,detail,m,rec,geo,ds,approved,tf,canon,aff):
    source,old,large_aff=regional_raw(geo,ds,approved,rec)
    held=(old[0]!=NO)&(old[1]==NO);natural=nearest_field(source[0],source[0]!=NO)
    shore=(source[1]==0.)
    core=np.s_[HALO:HALO+SIZE,HALO:HALO+SIZE]
    rr=slice(HALO,HALO+SIZE);cc=slice(HALO,HALO+SIZE)
    d[:]=source[:,rr,cc]
    # The old headwater paths are one cell wide. Broaden a dry channel around their
    # positive grade and merge it continuously with both the estuary and regional relief.
    hdist=50.*nd.distance_transform_edt(~held)
    hmean=nd.gaussian_filter(nearest_field(old[0],held),10.)
    smooth=nd.gaussian_filter(hdist,5.)-90.
    hshape=np.maximum(0.,.26*hdist+.74*smooth)
    # Respect submerged regional depth. Where an original dry trace is superposed
    # on shallow water it lifts only a low, interpolated bank above that water.
    positive=hmean+.14*hshape+.000055*hshape*hshape
    coast=50.*(nd.distance_transform_edt(~shore)-nd.distance_transform_edt(shore))
    coast=np.maximum(0.,.35*coast+.65*nd.gaussian_filter(coast,6.))
    coastal=1.1+.23*coast+.00011*coast*coast
    resistance=(natural-nd.gaussian_filter(natural,5.))
    # Independent constraints meet with a smooth minimum, preserving relief on exposed rock.
    def smooth_min(first,second,k):
        return np.minimum(first,second)-k*np.log1p(np.exp(-abs(first-second)/k))
    roof=smooth_min(positive,coastal,8.)
    shaped=smooth_min(natural,roof,18.)+.45*resistance*smoothstep(np.minimum(hshape,coast)/500.)
    shaped=np.where(shore,natural,np.maximum(.03,shaped))
    # Fit and taper the physically measured dry elevation near its bank. Positive
    # exposed axes run continuously down to their signed marine terminals.
    near=np.exp(-.5*(hdist/135.)**2)
    shaped=(1-near)*shaped+near*hmean
    limits=minimum_new_neighbor(np.where(old[1]!=NO,old[1],old[0]),held)
    ring=np.isfinite(limits)&~held
    shaped=np.where(ring,np.maximum(shaped,limits),shaped)
    valid=(d[0]!=NO)&(ref[0]==NO)&~m['fixed']&~m['drawn_pins']&~(land&~detail)
    physical=shaped[core]
    d[0,valid]=physical[valid];d[1,valid]=np.where(physical[valid]<=0.,0.,NO)
    d[:,m['fixed']]=base[:,m['fixed']];d[:,m['drawn_pins']]=base[:,m['drawn_pins']]
    d[:,ref[0]!=NO]=ref[:,ref[0]!=NO]
    old_dry=(base[0]!=NO)&(base[1]==NO);d[:,old_dry]=base[:,old_dry]
    fit=inlet(d,base,ref,land,detail,m,rec,canon,tf,aff)
    # Enter/leave the original dry pathways through their signed terminal contacts.
    # Preserve their measured marine targets and all intervening sea-level water.
    heads=check.signed_valley('lp-fjord-exposed-thalwegs-v3','exposed-thalwegs-50m-v3.npz')
    termini=heads['terminal_water_grid_rc']-np.array(rec['tile'])*SIZE
    inside=(termini>=0).all(1)&(termini<SIZE).all(1);y,x=termini[inside].T
    wet_terminal=np.zeros_like(valid);wet_terminal[y,x]=True
    restore=wet_terminal&(base[1]==0.)&~m['fixed']&(ref[0]==NO)
    d[:,restore]=base[:,restore]
    lower=limits[core]
    near_dry=(base[0]==NO)&valid&np.isfinite(lower)&(d[0]<lower)
    d[0,near_dry]=np.maximum(.01,lower[near_dry]);d[1,near_dry]=NO
    # Round the ordinary shoreline around the retained shallow marine controls.
    # Use area and scale in physical metres; include the four-connected route and
    # every signed dry-valley terminal in the immutable marine interior.
    wet=d[1]==0.;required=(m['fixed']&wet)|restore
    for nm in (rec['parent'],rec['branch']):
        sy,sx,sz,_=station_cells(nm,canon,tf,aff,maximum_level=0.)
        at=base[1,sy,sx]==0.;required[sy[at],sx[at]]=True
    signed=50.*(nd.distance_transform_edt(wet)-nd.distance_transform_edt(~wet))
    signed_required=50.*(nd.distance_transform_edt(required)-nd.distance_transform_edt(~required))
    # The original wet atlas stops at geometric chart edges. Continue the
    # shallow water beyond that support instead of exposing its straight edges
    # as the coast. Near actual headwater-grade controls the 50 m tie owns the bank.
    fixed_shape=500.+nd.gaussian_filter(signed_required,8.)
    dry_distance=50.*nd.distance_transform_edt(~old_dry)
    fixed_shape=np.minimum(fixed_shape,.65*dry_distance-65.)
    nearest=nd.distance_transform_edt(~wet,return_distances=False,return_indices=True)
    # Lateral scouring softens the outer corners of measured tidal shelves.
    shore=.35*nd.gaussian_filter(signed,4.)+.65*nd.gaussian_filter(signed,10.)
    shore=np.maximum(shore+52.,fixed_shape)
    flexible=valid&~old_dry&~required&(ref[0]==NO)&(abs(signed)<900.)
    inundate=flexible&(shore>0)&~wet
    former=nearest_field(d[0],wet)
    d[0,inundate]=np.minimum(-.012,np.maximum(former[inundate],-.045*shore[inundate]))
    d[1,inundate]=0.
    emerge=flexible&(shore<=0)&wet
    d[0,emerge]=np.maximum(.01,-.08*shore[emerge]);d[1,emerge]=NO
    # Carry both banks of the signed dry headwaters down to tidewater. A preserved
    # axis alone would appear like an artificial narrow causeway across a shallow bay.
    if old_dry.any():
        valleygrade=nearest_field(base[0],old_dry)
        initial_radius=165.+570.*np.tanh(np.maximum(0.,valleygrade)/3.5)
        q=nd.gaussian_filter(initial_radius-dry_distance,4.)
        wet_dist=50.*nd.distance_transform_edt(~required)
        taper=smoothstep(wet_dist/270.)
        score=q-115.+100.*taper
        fingers=valid&~old_dry&~required&(d[1]==0.)&(score>0)&(wet_dist>50.)
        headrock=valleygrade+.065*dry_distance+.00014*dry_distance**2
        cap2=np.maximum(.015,np.minimum(headrock,.065*score)*taper)
        d[0,fingers]=cap2[fingers];d[1,fingers]=NO
    newshore=d[1]==0.;dist=50.*nd.distance_transform_edt(~newshore)
    height=d[0].copy();elev=nearest_field(height,height!=NO)
    residual=elev-nd.gaussian_filter(elev,5.)
    dry_rock=valid&~newshore&~old_dry&(dist<1100.)
    cap=.05+.22*dist+.00023*dist*dist+.26*residual*smoothstep(dist/480.)
    d[0,dry_rock]=np.maximum(.015,np.minimum(height,cap))[dry_rock]
    # An original grade may only gain a new neighbour if that neighbour leaves
    # its original drainage choice available even on a no-corner adjacency test.
    boundary=np.isfinite(lower)&valid&(base[0]==NO)
    old_rim=nd.maximum_filter(np.where(old_dry,base[0],-np.inf),3)
    near_bank=boundary&np.isfinite(old_rim)&(d[0]<old_rim+.025)
    d[0,near_bank]=old_rim[near_bank]+.025;d[1,near_bank]=NO
    wet=d[1]==0.;groups,_=nd.label(wet)
    outlets=np.unique(np.r_[groups[0],groups[-1],groups[:,0],groups[:,-1],groups[(base[1]==0.)|(ref[0]!=NO)]])
    puddles=wet&~np.isin(groups,outlets[outlets!=0])&(base[0]==NO)&valid
    if puddles.any():
        dry=(d[0]!=NO)&~wet
        filled=nearest_field(d[0],dry)
        d[0,puddles]=np.maximum(.05,filled[puddles]);d[1,puddles]=NO
    fit.update(dry_floor_protected=int(old_dry.sum()),actual_terminal_water_targets=int(restore.sum()),unconnected_smoothed_pockets_filled=int(puddles.sum()))
    return fit


def valley(d,base,ref,land,detail,m,rec,geo,ds,approved):
    """Use halo bedrock texture and a broad trough axis to build talus and lower valley walls."""
    row,col=rec['tile'];n=SIZE+2*HALO
    aff=from_origin((col*SIZE-HALO)*50.,-(row*SIZE-HALO)*50.,50.,50.)
    old=previous(ds,aff,(n,n));override=shelf(STORE,aff,(n,n),ds.crs)
    on=override[0]!=NO;old[:,on]=override[:,on]
    held=(old[0]!=NO)&(old[1]==NO)
    measured=old.copy();measured[:,held]=NO
    with MemoryFile() as mem:
        with mem.open(driver='GTiff',count=2,width=n,height=n,dtype='float32',crs=ds.crs,transform=aff,nodata=NO) as temp:temp.write(measured)
        with mem.open() as src:
            proc,why=tile(geo,src,approved,(row,col),captures=(HALO,HALO,HALO,HALO),regional=True)
    if proc is None:raise ValueError(why)
    natural=nearest_field(proc[0][0],proc[0][0]!=NO)
    signed=50.*(nd.distance_transform_edt(~held)-nd.distance_transform_edt(held))
    # A glacier's toe and the bedrock buttresses in the surrounding valley
    # are longer than individual 50 m floor polygons. Carry geologic curvature at
    # 0.65 and 1.4 km, recovering depressions and spurs from exposed regional rock.
    toe=.55*nd.gaussian_filter(signed,13.)+.45*nd.gaussian_filter(signed,28.)
    distance=50.*nd.distance_transform_edt(~held)
    rim=held&~nd.binary_erosion(held);rim_field=nearest_field(old[0],rim)
    floor=nd.gaussian_filter(rim_field,24.)
    rough=natural-nd.gaussian_filter(natural,8.)
    rock=nd.gaussian_filter(natural,7.)-nd.gaussian_filter(natural,26.)
    up=100.*np.logaddexp(0.,(toe-190.)/100.)
    # Weak shoulders collect talus, while the upper hills retain relief from the regional solver.
    relief=up*(.17+.15*(-np.expm1(-up/625.)))
    talus=floor+relief+(0.24*rock+.55*rough)*smoothstep(up/565.)
    share=smoothstep((toe-250.)/3050.)
    shaped=talus*(1.-share)+natural*share
    limits=minimum_new_neighbor(old[0],held)
    # Diffuse the few measured rock buttress minima into the talus on physical
    # length scales before imposing the exact D8 inequalities on the first ring.
    correction=np.maximum(0.,limits-shaped);ring=np.isfinite(limits)&~held
    extra=np.zeros_like(shaped)
    for rad in (13.,5.,2.):
        weight=nd.gaussian_filter(ring.astype(float),rad)
        adj=nd.gaussian_filter(np.where(ring,correction,0.),rad)
        extra=np.maximum(extra,adj/np.maximum(weight,1e-9)*np.exp(-.5*(distance/(70.*rad))**2))
    shaped=np.maximum(limits,shaped+extra)
    core=np.s_[HALO:HALO+SIZE,HALO:HALO+SIZE]
    active=(land&detail)&(base[0]==NO)&(ref[0]==NO)&(d[1]==NO)&~m['drawn_pins']
    area=active&(toe[core]<3300.)
    d[0,area]=np.maximum(.01,shaped[core][area]);m['special_wall']=area
    return dict(wall=int(area.sum()),retained_dry=int(held[core].sum()),finite_d8_lower_bounds=int((ring[core]&area).sum()))


def main(a):
    recs,raw,canon,cid,tf,region,current=sources()
    root=Path(os.environ['CEAROI_ROOT']);_,omit,_=canonical_profiles();geo=mixed.ExactGeography(root,canon);geo.denied=omit
    reg=declared.record()['registry_sha256'];products=[];files={}
    with tempfile.TemporaryDirectory(dir=a.work) as folder,rasterio.open(STORE/MASTER) as src,rasterio.open(load_json(APPROVED)['terrain']) as approved:
        work=Path(folder)
        for tag,old in recs.items():
            if tag=='795' and (HERE/'carve_r1/out/BUILT.json').exists():
                earlier=load_json(HERE/'carve_r1/out/BUILT.json')['products']
                products.append(next(r for r in earlier if r['parent']=='LP_trunk_795'))
                continue
            d,aff,crs,base,ref,land,detail,m=slice_chart(old,region)
            before=d.copy();rec=old.copy()
            fit=estuary(d,base,ref,land,detail,m,rec,geo,src,approved,tf,canon,aff) if tag=='763' else valley(d,base,ref,land,detail,m,rec,geo,src,approved)
            if any((rec['tile'][0]+dy,rec['tile'][1]+dx) in current for _,dy,dx in DIRECTIONS):
                tied,why=fit_faces(geo,src,approved,tuple(rec['tile']),current,d,aff,rec,m)
                if tied is None:raise ValueError(why)
            constrain(d,base,ref,land&~detail,rec,m)
            np.testing.assert_array_equal(d[:,(base[0]!=NO)&(base[1]==NO)],base[:,(base[0]!=NO)&(base[1]==NO)])
            rec.update(specialist_build=fit,prior_same_window=current.get(tuple(rec['tile']),{}).get('terrain') or old.get('prior_same_window'),wall_refinement=3,
                       specialist_wall_cells=int(m['special_wall'].sum()),specialist_source=file_identity(HERE/'carve_site.py'),specialist_context=file_identity(HERE/'fjord_site.py'),
                       previous_mixed_candidate=old['terrain'])
            rec.pop('staged_release',None);rec.pop('candidate_restart',None)
            sub=work/tag;sub.mkdir();t=sub/'t.tif';write(t,d,crs,aff)
            ident=file_identity(t);key='fjords/v5/specialist-'+tag+'-'+ident['sha256'][:12]+'-'+rec['specialist_source']['sha256'][:8]
            rec.update(terrain='terrain/'+key+'/terrain.tif',identity=ident,ownership='restart/'+key+'/owned.npz')
            masks=sub/'o.npz';np.savez_compressed(masks,**m);restart=sub/'r.json';save(restart,rec)
            rec['candidate_restart']='restart/'+key+'/restart.json'
            for k,p in [('terrain',t),('ownership',masks),('candidate_restart',restart)]:files[rec[k]]=(p,file_identity(p))
            products.append(rec)
        fingerprint=hashlib.sha256(''.join(r['identity']['sha256'] for r in products).encode()).hexdigest()[:15]
        manifest=publish(STORE,'specialist-reach-candidates-'+fingerprint,files,dict(registry=reg,scope='Local numerical candidates for independent relief and drainage review'),load_json(POLICY),work)
        for rec in products:
            if 'staged_release' not in rec:rec['staged_release']=manifest['manifest']
    save(a.out/'BUILT.json',dict(products=products,registry=reg))
if __name__=='__main__':dispatch(main)
