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
    def controls(self,x,y):
        paths,features,_=super().controls(x,y)
        return paths,features,False

def dry_margin(data,source,approved,land,district):
    bed,stage=source
    dry=(bed!=NO)&(stage==NO);wet=stage!=NO
    dist,nearest=nd.distance_transform_edt(~dry,return_indices=True)
    d=50.*dist
    n=bed[tuple(nearest)]
    floor=np.where(d<120,nd.gaussian_filter(n,1.),nd.gaussian_filter(n,3.))
    # Continue the measured rock edge on the first cell and gradually recover the full exposed wall.
    # The local unmodified relief controls bedrock resistance at the slope scale.
    natural=np.where(data[0]!=NO,data[0],floor+0.42*d)
    resistance=np.clip((nd.gaussian_filter(natural,9.)-floor)/np.maximum(260.,d),.18,.75)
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
    if not old_dry.any():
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
    dry,held,changed=dry_margin(raw,base,accepted,land,district)
    owned=accepted[0]!=NO;raw[:,owned]=accepted[:,owned]
    masks={k:v[core].copy() for k,v in ownership.items()}
    masks['ordinary_released'][held[core]]=False
    masks['new_coastal_face'][dry[core]|held[core]]=False
    data=raw[:,core[0],core[1]].copy()
    metrics.update(retained_shelf_display_cells=int(on_shelf[core].sum()),fixed_drawn_stations=int(masks['drawn_pins'].sum()),
        exact_approved=int(owned[core].sum()),local_bay_water=None,new_water_deferred_for_shelf_join=None)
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
        controls=site['native_halo_core'];other=[e for e in site['exact_axes'] if not e['tail']]
        if any(v[0] for v in controls.values()) or other:
            parked.append(dict(tile=site['tile'],reason='Exact revised opening or canonical-receiver overlap'));continue
        accepted.append(site)
    accepted.sort(key=lambda v:(not any(e['tail'] for e in v['exact_axes']),v['dry_halo']!=0,-v['dry_core'],v['tile']))
    geo=ExactGeography(root,signed_profiles());ref=Path(load_json(APPROVED)['terrain']);policy=load_json(POLICY)
    records=[];held=[];existing={};files={}
    for receipt in sorted(LOCAL.glob('join_r*/out/BUILT.json')):
        for rec in load_json(receipt)['products']:existing[tuple(rec['tile'])]=rec
    for verified in (LOCAL.glob('verify_r*/out/MIXED.json')):
        for rec in load_json(verified).get('held',[]):existing.pop(tuple(rec['tile']),None)
    with tempfile.TemporaryDirectory(dir=a.work) as scratch,rasterio.open(STORE/MASTER) as ds,rasterio.open(ref) as source:
        loc=Path(scratch)
        for site in accepted:
            rc=tuple(site['tile'])
            if rc in before or rc in existing:continue
            neighbours={(rc[0]+dy,rc[1]+dx) for _,dy,dx in DIRECTIONS}
            if neighbours & (set(existing)|{tuple(r['tile']) for r in records}):
                held.append(dict(tile=rc,reason='Requires a specific mixed neighbour continuation'));continue
            out,why=candidate(ds,source,geo,site)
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
            record=dict(**bykey[rc],**metrics,terrain=name,identity=ident,ownership=mask,approved=file_identity(ref),registry=reg,
                source_plan=plan['source'],prior_same_window=None,stage_m=0.,pitch_m=50.,context_m=8000.,
                original_dry_cells=int(((baseline[0]!=NO)&(baseline[1]==NO)).sum()),dry_valley_795=any(e['tail'] for e in site['exact_axes']),
                specialist_wall_cells=int(masks.get('special_wall',np.zeros(1,bool)).sum()),bounds=[aff.c,aff.f-16000.,aff.c+16000.,aff.f],
                specialist_source=file_identity(LOCAL/'join.py'),d110_source=file_identity(HERE/'fine.py'))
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
