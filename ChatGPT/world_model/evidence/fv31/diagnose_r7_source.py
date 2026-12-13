"""Read the previous comparison on its true grid, including its omitted marine and dry areas."""
import argparse,json,os
from pathlib import Path
import numpy as np
import rasterio
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
EV=HERE.parent
STORE=Path('F:/LP-terrain')
REGION='v3_new_world/modeling/intermediates/rf1/fjord_regions_20260926_v2_lp/lp_fjord_regions.npz'
PREV=EV/'fv30/build_r3/out/BUILD.json'
CHECK=EV/'fv30/check_r4/out/CHECK.json'
def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    b=load_json(PREV)
    with np.load(STORE/b['paths'][2]) as z,rasterio.open(STORE/b['paths'][1]) as ds:
        old=ds.read();typed=old[0]!=ds.nodata;w=old[1]!=ds.nodata
        coastal=z['native_marine'];hard=z['protected']&typed&(~z['collar']|coastal|z['fresh']|z['foreign_wins'])
        measures=dict(shape=list(w.shape),wet=int(w.sum()),known_dry=int((typed&~w).sum()),
            area_km2=w.size*.0025,open_marine_without_bed=int((coastal&~typed).sum()),
            inland_without_elevation=int((~coastal&~typed).sum()),protected_finite=int(hard.sum()),
            fixed_wet=int((hard&w).sum()),fixed_dry=int((hard&~w).sum()),bounds=list(ds.bounds),
            independent_control=load_json(CHECK)['source_fork_xy'])
    with np.load(root/REGION) as f:measures['regional_fields']=f.files
    builds=sorted(HERE.glob('build_r*/out/BUILD.json'),key=lambda q:int(q.parents[1].name.split('_r')[1]))
    if builds:
        from scipy import ndimage as nd
        trial=load_json(builds[-1])
        with np.load(STORE/b['paths'][2]) as prev,np.load(trial['restart']) as local:
            details=[]
            for rec in b['features']:
                if rec['role']>4:continue
                key=str(rec['i']);o=prev[key];n=local[key]
                expected=np.column_stack([np.interp(n[:,0],o[:,0],o[:,j]) for j in (1,2)])
                shift=np.linalg.norm(n[:,1:3]-expected,axis=1)
                dif=np.linalg.norm(np.diff(o[:,1:3],axis=0),axis=1)
                difn=np.linalg.norm(np.diff(n[:,1:3],axis=0),axis=1)
                details.append(dict(id=rec['id'],max_displacement_m=float(shift.max()),start=o[:2].tolist(),end=o[-2:].tolist(),
                    where_max=float(n[np.argmax(shift),0]),max_step_m=[float(dif.max()),float(difn.max())]))
            g=local['glacial_margin_metres'];fix=local['protected']
            d=nd.distance_transform_edt(g<=0)*50.
            measures.update(axes=details,wet_anchors_on_unfitted_land=int(np.sum(fix&(g<=0))),
                unfitted_bank_distance_at_anchors_p50_p95_max_m=np.percentile(d[fix],[50,95,100]).tolist())
            reader=load_json(CHECK)
            with rasterio.open(trial['candidate']) as tst:
                surface=tst.read(1);cut=reader['selected_section']
                q=np.array(cut['xy'])+np.arange(-4150.,-3599.,50.)[:,None]*np.array(cut['cross_axis'])
                ry,rx=rasterio.transform.rowcol(tst.transform,q[:,0],q[:,1])
                measures['reef_section']=[dict(offset=int(k),fixed=bool(fix[yr,xr]),old=float(old[0,yr,xr]),
                    new=float(surface[yr,xr]),xy=z.tolist(),native=bool(prev['native_marine'][yr,xr]),
                    foreign=bool(prev['foreign_wins'][yr,xr])) for k,yr,xr,z in zip(range(-4150,-3599,50),ry,rx,q)]
                pairs=[]
                for dy,dx in [(1,0),(0,1)]:
                    sl1=np.s_[0:fix.shape[0]-dy,0:fix.shape[1]-dx];sl2=np.s_[dy:,dx:]
                    valid=fix[sl1]&fix[sl2]
                    pair=abs(old[0][sl1]-old[0][sl2])[valid]
                    pairs.extend(pair.tolist())
                measures['fixed_adjacent_step_p50_p95_p99_max_m']=np.percentile(pairs,[50,95,99,100]).tolist()
                from ownership import source_cells
                kind,owner,src,tags=source_cells(STORE,tst.transform,fix.shape)
                own=np.isin(owner,[r['i'] for r in b['features']])
                verified=(kind==1)&own&(src==old[0])&~prev['native_marine']&~prev['fresh']&(prev['foreign_bed_m']==-9999)
                local_atlas=fix&(kind==1)&own&(src==old[0])&~prev['fresh']&~prev['foreign_wins']&(prev['foreign_bed_m']==-9999)
                measures.update(verified_local_constructor_at_pins=int(np.sum(fix&verified)),
                    local_atlas_inside_native_sea=int(np.sum(local_atlas&prev['native_marine'])),
                    local_atlas_independent_of_sea=int(np.sum(local_atlas)),source_tiles=tags)
                measures['diagonal']=[]
                for yr,xr in [(283,415),(295,421),(311,425),(329,430),(350,437),(364,439)]:
                    mask=fix[yr-7:yr+8,xr-7:xr+8]
                    v=local_atlas[yr-7:yr+8,xr-7:xr+8]
                    ownlist=slotlist=owner[yr-7:yr+8,xr-7:xr+8][mask]
                    measures['diagonal'].append(dict(pixel=[yr,xr],still_fixed=int(mask.sum()),local_atlas=int(v.sum()),
                        source_owners=np.unique(ownlist).tolist()))
                for item,yr,xr in zip(measures['reef_section'],ry,rx):
                    item.update(role=int(kind[yr,xr]),owner=int(owner[yr,xr]),same_family_verified=bool(verified[yr,xr]))
    (out/'BASELINE.json').write_text(json.dumps(measures,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:run(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
