"""Re-carve only region archives containing confirmed duplicate or reattached wet fjord profiles."""
from collections import Counter
import traceback
from zipfile import ZipFile
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_fjord_terrain import carve_window,inverse
from world_model.lp_production_store import publish
from common import *
from profiles import authority,ID as PROFILE_RELEASE,DEST as PROFILE

def corrected(p,pack,tf):
    add=pack['feature_index'];omit=pack['omit_slots'];off=p['feature_offsets'];sizes=np.diff(off).copy()
    sizes[add]=np.diff(pack['feature_offsets'])
    new_off=np.r_[0,np.cumsum(sizes)].astype(off.dtype)
    owner=np.repeat(np.arange(len(off)-1),np.diff(off));old_all=np.arange(off[-1])
    unchanged=~np.isin(owner,add)
    origins=old_all[unchanged];dest=origins-off[owner[unchanged]]+new_off[owner[unchanged]]
    new={k:v.copy() for k,v in p.items() if k not in ('feature_offsets','floor_m','width_m','native_yx')}
    new['feature_offsets']=new_off
    for k in ('floor_m','width_m','native_yx'):
        orig=p[k];v=np.empty((int(new_off[-1]),*orig.shape[1:]),dtype=orig.dtype)
        v[dest]=orig[origins]
        for j,slot in enumerate(add):
            v[new_off[slot]:new_off[slot+1]]=pack[k][pack['feature_offsets'][j]:pack['feature_offsets'][j+1]]
        new[k]=v
    for k in ('parent_index','root_index','stage_m','plate','order'):new[k][add]=pack[k]
    new['status'][omit]=8
    assert np.all(new['root_index'][add]==5218)
    active=new['status']==0
    assert not np.isin(new['parent_index'][active],omit).any()
    return new,Segments(new,tf)
def mask_in_scope(seg,slots,y,x):
    ids=seg.members(y,x);ids=ids[np.isin(seg.owner[ids],slots)]
    if not len(ids):return np.zeros((BLOCK,BLOCK),bool)
    _,win,_,_,_=carve_window(y*BLOCK,x*BLOCK,BLOCK,ids,seg.start,seg.owner,seg.first,seg.parent,seg.vertices,seg.stage)
    return win>=0
def actual(meta):
    return dict(role_counts=meta['role_counts'],role_area_km2=meta['role_area_km2'],plate_counts=meta['plate_samples'])
def compute_diff(old,new,oldseg,newseg,changed,ry,rx,hydro):
    count=Counter();max_abs=0.;first={};protected=0
    with ZipFile(old) as oldz,ZipFile(new) as newz:
        left={tuple(map(int,v)) for v in read_array(oldz,'blocks')};right={tuple(map(int,v)) for v in read_array(newz,'blocks')}
        for y in range(GROUP):
            for x in range(GROUP):
                o,oz,ow=arrays(oldz,(y,x),left);n,nz,nw=arrays(newz,(y,x),right)
                owet=o==1;nwet=n==1;same=owet&nwet
                stage_diff=same&(oldseg.stage[np.maximum(0,ow)]!=newseg.stage[np.maximum(0,nw)])
                bed_diff=same&(oz!=nz)
                if bed_diff.any():max_abs=max(max_abs,float(np.max(np.abs(oz[bed_diff]-nz[bed_diff]))))
                owner_diff=same&(ow!=nw)
                gains=nwet&~owet;losses=owet&~nwet;role_diff=o!=n
                any_change=role_diff|bed_diff|owner_diff|stage_diff
                if not any_change.any():continue
                by,bx=ry*GROUP+y,rx*GROUP+x
                support=mask_in_scope(oldseg,changed,by,bx)|mask_in_scope(newseg,changed,by,bx)
                if np.any(any_change&~support):raise ValueError('Unrelated pixel changed')
                disallowed=np.isin(o,[2,3])&nwet|np.isin(n,[2,3])&owet
                assert not disallowed.any()
                yy,xx=np.where(any_change);la,lo=inverse(yy+by*BLOCK+.5,xx+bx*BLOCK+.5)
                ny=(la-hydro.y0)/hydro.dy;nx=(lo-hydro.x0)/hydro.dx
                d121=(ny>=333)&(ny<=375)&(nx>=6326)&(nx<=6351);assert not d121.any()
                for key,hit in [('any_changed',any_change),('role_changed',role_diff),('added_wet',gains),('removed_wet',losses),
                    ('retained_bed_changed',bed_diff),('retained_stage_changed',stage_diff),('retained_owner_changed',owner_diff),
                    ('attribution_only',owner_diff&~bed_diff&~stage_diff),('protected_offer_only',role_diff&~nwet&~owet)]:
                    count[key]+=int(hit.sum())
                    if hit.any() and key not in first:
                        v,w=np.argwhere(hit)[0];first[key]=[int(by*BLOCK+v),int(bx*BLOCK+w)]
    for name in ('any_changed','role_changed','added_wet','removed_wet','retained_bed_changed','retained_stage_changed','retained_owner_changed','attribution_only','protected_offer_only'):count.setdefault(name,0)
    return dict(**count,maximum_abs_retained_bed_change_m=max_abs,witness_global_rc=first,off_scope_pixel_changes=0,protected_active_role_conflicts=0,changed_at_795=0)
def main(a):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    store,policy,seg,water,p,identity,key=atlas.get_inputs();assert key==KEY
    ctrl=authority(store);prof=load_json(store/'releases'/(PROFILE_RELEASE+'.json'));assert file_identity(store/PROFILE)==prof['files'][PROFILE]
    with np.load(store/PROFILE) as z:pack={k:z[k] for k in z.files}
    tf=NativeTransform.from_json(data/atlas.FRAME)
    corrected_p,fresh=corrected(p,pack,tf)
    changed=np.r_[pack['omit_slots'],pack['feature_index']]
    regions=sorted(set(regions_for(seg,changed))|set(regions_for(fresh,pack['feature_index'])))
    rows=[]
    for region in regions:
        tag=atlas.region_name(*region);rel=CLEAN+'/'+tag+'.npz';rid='fjord-canonical-f4-f5-v1-'+tag
        manifest=store/'releases'/(rid+'.json')
        receipt,old_rel=old_receipt(store,region)
        assert file_identity(store/old_rel)==receipt['files'][old_rel]
        if manifest.exists():
            rec=load_json(manifest);assert file_identity(store/rel)==rec['files'][rel];rows.append(rec['summary']);continue
        tile=a.work/(tag+'.npz')
        current=atlas.tile_region(tile,region,corrected_p,fresh,water)
        diff=compute_diff(store/old_rel,tile,seg,fresh,changed,*region,water)
        before,after=actual(receipt['summary']),actual(current)
        assert after['role_counts'][1]-before['role_counts'][1]==diff['added_wet']-diff['removed_wet']
        row=dict(region=list(region),tag=tag,previous_tile=old_rel,replacement_tile=rel,
            previous_geotiff=(PREFIX+'/geotiff/'+tag+'.tif') if before['role_counts'][1] else None,
            replacement_geotiff=CLEAN+'/'+tag+'.tif',old=before,new=after,difference=diff,
            previous_identity=receipt['files'][old_rel],replacement_identity=file_identity(tile),authority=AUTH,
            packed_profiles=PROFILE,packed_profiles_identity=prof['files'][PROFILE])
        rec=publish(store,rid,{rel:(tile,row['replacement_identity'])},row,policy,a.work)
        tile.unlink();rows.append(row)
        save(a.out/'PROGRESS.json',dict(needed=len(regions),completed=len(rows),last=tag))
    result=dict(status='PASS',authority=AUTH,source=SOURCE,packed_profiles=PROFILE,affected_slots=changed.tolist(),regions=rows)
    save(a.out/'REGIONS.json',result)
if __name__=='__main__':
    a=parse()
    try:main(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
