"""Fit the approved regional walls around existing dry valley floors and geographical false positives."""
import os
import sys
import time
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fa33'))
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from scipy import ndimage as nd
from build import SIZE,HALO,PITCH,NO,STORE,MASTER,HERE,POLICY,APPROVED,previous,tile,write
from fine import FineGeography,constrain
from faces import fit_faces,DIRECTIONS
from regional import completed
from regional_support import shelf
from sites import save,dispatch,signed_profiles,verify_production_inputs
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.lp_production_store import publish
LOCAL=Path(__file__).resolve().parent

class ExactGeography(FineGeography):
    """Outside the precise protected axes, a coarse overlapping bounding box carries zero physical width."""
    shoreline=None
    def surface(self,x,y):
        sea,upland,reserved,district,native_sea=super().surface(x,y)
        if self.shoreline:
            from chart import inverse
            from rasterio.transform import from_origin
            af=from_origin(x[0,0]-25.,y[0,0]+25.,50.,50.)
            cover,marine,weight=self.shoreline.classify(af,sea.shape)
            full=np.where(cover,marine,native_sea)
            distance=50.*(nd.distance_transform_edt(full)-nd.distance_transform_edt(~full))
            sea=np.where(cover,(1.-weight)*sea+weight*distance,sea)
            # The audit identified zero freshwater and cargo cells across these four halos.
            la,lo=inverse(-y/50.,x/50.);iy=np.rint((la-self.origin[0])/self.step[0]).astype(int);ix=np.rint((lo-self.origin[1])/self.step[1]).astype(int)
            fresh=(self.lake[iy,ix]>0)|np.isin(self.cls[iy,ix],[2,3])|np.isin(iy*8192+ix,self.cargo)
            reserved=np.where(cover,fresh,reserved);native_sea=full
        return sea,upland,reserved,district,native_sea
    def controls(self,x,y):
        paths,features,_=super().controls(x,y)
        return paths,features,False

def dry_margin(data,source,approved,land,district):
    bed,stage=source
    dry=(bed!=NO)&(stage==NO);wet=stage!=NO
    dist,nearest=nd.distance_transform_edt(~dry,return_indices=True)
    raw_distance=50.*dist
    signed=raw_distance-50.*nd.distance_transform_edt(dry)
    # Ice rounds headwall corners progressively upslope. Smooth the field on three
    # physical scales while keeping its first sample against every measured sidewall.
    blend=np.clip((raw_distance-45.)/950.,0.,1.);blend=blend*blend*(3.-2.*blend)
    d=np.maximum(0.,(1.-blend)*raw_distance+blend*(.60*nd.gaussian_filter(signed,7.)+.40*nd.gaussian_filter(signed,17.)))
    n=bed[tuple(nearest)]
    # Continue the measured margin with multiscale weighted averaging. Taking a single
    # nearest elevation upslope would extend each of the uneven rim cells into a radial streak.
    rim=dry&~nd.binary_erosion(dry)
    floor=nd.gaussian_filter(n,32.)
    for scale in (25.,10.,4.,1.5):
        den=nd.gaussian_filter(rim.astype(float),scale)
        num=nd.gaussian_filter(np.where(rim,bed,0.),scale)
        share=(1.-np.exp(-np.minimum(den,1.)*scale*7.))*np.exp(-.5*(d/(scale*85.))**2)
        floor=(1-share)*floor+share*num/np.maximum(den,1.e-12)
    # Continue the measured rock edge on the first cell and gradually recover the full exposed wall.
    # The local unmodified relief controls bedrock resistance at the slope scale.
    natural=np.where(data[0]!=NO,data[0],floor+0.42*d)
    relief=(nd.gaussian_filter(natural,9.)-floor)/np.maximum(260.,d)
    resistance=.44+.26*np.tanh((relief-.44)/.30)
    rise=.12*d+(.14+.46*resistance)*d*(-np.expm1(-d/380.))
    target=floor+rise
    q=np.clip((d-125.)/3200.,0.,1.)
    h=q*q*(3.-2.*q)
    wet_dist=nd.distance_transform_edt(~wet)*50. if wet.any() else np.full(d.shape,1e7)
    # On unoccupied native land the lower wall and the approach to a nearby signed wet inlet
    # meet at the drainage divide. Explicit paired-bed samples always retain their stage.
    reach=land&district&~dry&~wet&(d<3325.)&(d<wet_dist*.78)&(approved[0]==NO)
    response=np.maximum(.01,(1-h)*target+h*natural)
    data[0,reach]=response[reach].astype('float32');data[1,reach]=NO
    rim=nd.maximum_filter(np.where(dry,bed,-np.inf),size=3)
    first_ring=(~dry)&(~wet)&np.isfinite(rim)&land&district&(approved[0]==NO)
    # Every original floor/bank retains its old downstream receiver. Newly introduced
    # rock cannot furnish a steeper competing edge beside a retained dry sample.
    data[0,first_ring]=np.maximum(data[0,first_ring],rim[first_ring]+.005)
    data[1,first_ring]=NO;reach|=first_ring
    data[:,dry]=source[:,dry]
    # Hold old inlet and its near-floor bed as the lower-boundary receiver of the dry wall.
    protected_wet=wet&(d<=900.)&(approved[0]==NO)
    data[:,protected_wet]=source[:,protected_wet]
    return dry,protected_wet,reach

def candidate(ds,reference,geo,site):
    rc=site['tile'];y,x=rc;size=SIZE+2*HALO;core=np.s_[HALO:HALO+SIZE,HALO:HALO+SIZE]
    aff=from_origin((x*SIZE-HALO)*50.,-(y*SIZE-HALO)*50.,50.,50.)
    base=previous(ds,aff,(size,size));s=shelf(STORE,aff,(size,size),ds.crs)
    on_shelf=s[0]!=NO;base[:,on_shelf]=s[:,on_shelf]
    old_dry=(base[0]!=NO)&(base[1]==NO)
    if np.any((base[1]!=NO)&(base[1]!=0)):return None,'Signed inland water surface'
    if not old_dry.any() and not geo.shoreline:
        return tile(geo,ds,reference,rc,regional=True)
    use=base.copy();use[:,old_dry]=NO
    with MemoryFile() as mem:
        with mem.open(driver='GTiff',count=2,width=size,height=size,dtype='float32',crs=ds.crs,transform=aff,nodata=NO) as control:
            control.write(use)
        with mem.open() as control:
            generated,why=tile(geo,control,reference,rc,regional=True,captures=(HALO,HALO,HALO,HALO))
    if not generated:return None,why
    raw,_,metrics,ownership=generated;accepted=previous(reference,aff,(size,size))
    land,district=geo.d110.window(aff,(size,size))
    cover=np.zeros(land.shape,bool);water=cover.copy();exact=cover.copy()
    if geo.shoreline:
        from shoreform import revise
        cover,water,exact=revise(raw,base,accepted,geo,aff,geo.shoreline)
    if old_dry.any():dry,held,changed=dry_margin(raw,base,accepted,land&~(cover&water),district)
    else:dry=old_dry;held=dry.copy();changed=dry.copy()
    held|=cover&(base[1]!=NO)
    raw[:,cover&(base[0]!=NO)]=base[:,cover&(base[0]!=NO)]
    owned=accepted[0]!=NO;raw[:,owned]=accepted[:,owned]
    masks={k:v[core].copy() for k,v in ownership.items()}
    masks['ordinary_released'][held[core]]=False
    masks['new_coastal_face'][dry[core]|held[core]]=False
    data=raw[:,core[0],core[1]].copy()
    metrics.update(retained_shelf_display_cells=int(on_shelf[core].sum()),fixed_drawn_stations=int(masks['drawn_pins'].sum()),
        exact_approved=int(owned[core].sum()),local_bay_water=None,new_water_deferred_for_shelf_join=None)
    if geo.shoreline:
        masks['registered_shore']=cover[core];masks['registered_wet']=water[core]&cover[core];masks['registered_exact']=exact[core]
    masks['special_old_dry']=dry[core];masks['special_lower_wet']=held[core];masks['special_wall']=changed[core]
    constrain(data,base[:,core[0],core[1]],accepted[:,core[0],core[1]],(land&~district)[core],metrics,masks)
    return (data,from_origin(x*SIZE*50.,-y*SIZE*50.,50.,50.),metrics,masks),'ok'

def run(a):
    started=time.monotonic();root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    reg=declared.record()['registry_sha256'];before,_,_=completed(reg)
    plan=load_json(HERE/'sites_r2/out/SITES.json');verify_production_inputs(plan)
    bykey={tuple(r['tile']):r for r in plan['queue']}
    lookup=load_json(LOCAL/'audit_r2/out/DOMAINS.json')['records']
    accepted,parked=[],[]
    for site in lookup:
        controls=site['native_halo_core'];other=[e for e in site['exact_axes'] if not (e['tail'] or e['canonical'])]
        if controls['fresh'][0] or controls['cargo'][0] or other:
            parked.append(dict(tile=site['tile'],reason='Exact revised opening or canonical-receiver overlap'));continue
        accepted.append(site)
    accepted.sort(key=lambda v:(not any(e['tail'] for e in v['exact_axes']),not bool(v['native_halo_core']['opening_1'][0] or v['native_halo_core']['opening_2'][0]),not any(e['canonical'] for e in v['exact_axes']),v['dry_halo']!=0,-v['dry_core'],v['tile']))
    if os.environ.get('CEAROI_MIXED_TARGET')=='registered-mouths':
        accepted=[v for v in accepted if v['native_halo_core']['opening_1'][0] or v['native_halo_core']['opening_2'][0]]
    from canonical import canonical_profiles
    physical,omitted,profile_identity=canonical_profiles()
    from shore import RevisedShore
    geo=ExactGeography(root,physical);geo.denied=omitted;shore=RevisedShore(geo)
    ref=Path(load_json(APPROVED)['terrain']);policy=load_json(POLICY)
    records=[];held=[];existing={};files={}
    for receipt in sorted(LOCAL.glob('join_r*/out/BUILT.json')):
        for rec in load_json(receipt)['products']:existing[tuple(rec['tile'])]=rec
    for verified in (LOCAL.glob('verify_r*/out/MIXED.json')):
        for rec in load_json(verified).get('held',[]):existing.pop(tuple(rec['tile']),None)
    with tempfile.TemporaryDirectory(dir=a.work) as scratch,rasterio.open(STORE/MASTER) as ds,rasterio.open(ref) as source:
        loc=Path(scratch)
        for site in accepted:
            rc=tuple(site['tile'])
            predecessor=before.get(rc) or existing.get(rc)
            renewing=bool(predecessor and predecessor.get('dry_valley_795') and int(predecessor.get('wall_refinement',1))<2)
            if predecessor and not renewing:continue
            if renewing and existing.get(rc,{}).get('wall_refinement',0)>=2:continue
            neighbours={(rc[0]+dy,rc[1]+dx) for _,dy,dx in DIRECTIONS}
            if neighbours & (set(existing)|{tuple(r['tile']) for r in records}):
                held.append(dict(tile=rc,reason='Requires a specific mixed neighbour continuation'));continue
            geo.shoreline=shore if site['native_halo_core']['opening_1'][0] or site['native_halo_core']['opening_2'][0] else None
            try:out,why=candidate(ds,source,geo,site)
            except ValueError as exc:
                held.append(dict(tile=rc,reason=str(exc)));continue
            if out is None:
                held.append(dict(tile=rc,reason=why));continue
            data,aff,metrics,masks=out
            result,why=fit_faces(geo,ds,source,rc,before,data,aff,metrics,masks)
            if result is None:
                held.append(dict(tile=rc,reason=why));continue
            baseline=previous(ds,aff,(SIZE,SIZE));sea=shelf(STORE,aff,(SIZE,SIZE),ds.crs)
            bas=sea[0]!=NO;baseline[:,bas]=sea[:,bas];approved=previous(source,aff,(SIZE,SIZE));land,detail=geo.d110.window(aff,(SIZE,SIZE))
            constrain(data,baseline,approved,land&~detail,metrics,masks)
            if np.any(land&detail&(data[0]==NO)):
                held.append(dict(tile=rc,reason='Incomplete locally owned fjord ground'));continue
            prefix=f'fjords/v5/mixed-p{site["plate"]}-r{rc[0]}-c{rc[1]}'
            td=loc/str(len(records));td.mkdir();tif=td/'t.tif';write(tif,data,ds.crs,aff)
            ident=file_identity(tif);pre=prefix+'-'+ident['sha256'][:10];name='terrain/'+pre+'/terrain.tif'
            mask='restart/'+pre+'/owned.npz';packed=td/'mask.npz';np.savez_compressed(packed,**masks)
            origin=bykey[rc].copy();slot=origin['slot']
            if slot in omitted:raise ValueError(('Duplicated nonphysical candidate',rc,slot))
            origin['parent']=str(physical['feature_id'][physical['parent_index'][slot]])
            record=dict(**origin,**metrics,terrain=name,identity=ident,ownership=mask,approved=file_identity(ref),registry=reg,
                source_plan=plan['source'],prior_same_window=predecessor['terrain'] if renewing else None,wall_refinement=2,stage_m=0.,pitch_m=50.,context_m=8000.,
                original_dry_cells=int(((baseline[0]!=NO)&(baseline[1]==NO)).sum()),dry_valley_795=any(e['tail'] for e in site['exact_axes']),
                specialist_wall_cells=int(masks.get('special_wall',np.zeros(1,bool)).sum()),bounds=[aff.c,aff.f-16000.,aff.c+16000.,aff.f],
                registered_shore=bool(geo.shoreline),canonical_profile_identity=profile_identity,
                specialist_source=file_identity(LOCAL/(a.out.parent.name+'_source.py')),d110_source=file_identity(HERE/'fine.py'))
            path='restart/'+pre+'/restart.json';doc=td/'r.json';save(doc,record)
            record['candidate_restart']=path
            files.update({name:(tif,ident),mask:(packed,file_identity(packed)),path:(doc,file_identity(doc))})
            records.append(record)
            if len(records)>=11 or time.monotonic()-started>325:break
        if records:
            import hashlib
            digest=hashlib.sha256(''.join(r['identity']['sha256'] for r in records).encode()).hexdigest()[:14]
            release=publish(STORE,'mixed-fjord-candidate-'+digest,files,dict(registry=reg,scope='Staged mixed valley joins pending independent review'),policy,loc)
            for rec in records:rec['staged_release']=release['manifest']
    save(a.out/'BUILT.json',dict(status='PASS',registry=reg,products=records,deferred=held,protected_footprints=parked,seconds=time.monotonic()-started))
if __name__=='__main__':
    dispatch(run)
