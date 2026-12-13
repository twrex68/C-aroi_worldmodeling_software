"""Independent fine-pixel centreline traversal of the published arrays for the five plates."""
import argparse
import json
import math
import os
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from numba import njit
from world_model.lp_fjord_atlas import read_array,tile_arrays
from world_model.lp_fjord_terrain import BLOCK,GROUP
from world_model.lp_production_store import publish
from world_model.safe_io import file_identity,load_json
from build import get_inputs,region_name

@njit(cache=True)
def visit(by,bx,ids,seg_start,slot,vertices,stage,role,owners,metric,mismatch):
    """Walk every wet reach at <=25 projected metres, including both endpoints, into native output cells."""
    for idx in ids:
        row=seg_start[idx];i=slot[idx]
        a=vertices[row];b=vertices[row+1]
        dy=b[0]-a[0];dx=b[1]-a[1]
        n=max(1,math.ceil(math.hypot(dy,dx)*2))
        for j in range(n+1):
            t=j/n
            if a[3]+t*(b[3]-a[3])>=stage[i]:continue
            y=int(math.floor(a[0]+t*dy))-by*BLOCK
            x=int(math.floor(a[1]+t*dx))-bx*BLOCK
            if 0<=y<BLOCK and 0<=x<BLOCK:
                c=role[y,x];metric[i,c]+=1
                if c==1 and abs(stage[owners[y,x]]-stage[i])>1.e-5:mismatch[i]+=1

def main(work,out):
    store,policy,seg,water,p,ident,key=get_inputs()
    meter=np.zeros((len(seg.stage),7),np.int64);different=np.zeros(len(seg.stage),np.int64)
    owns=np.zeros(len(seg.stage),np.int64);offers=owns.copy()
    counts=np.zeros(7,np.int64);area=np.zeros(7);plate=np.zeros(6,np.int64)
    regions=seg.regions();receipts={};differences={};empty=np.zeros((BLOCK,BLOCK),np.uint8)
    blank=np.full((BLOCK,BLOCK),-1,np.int32)
    for region in regions:
        name=region_name(*region);rel=f'releases/fjord-atlas-{key}-{name}.json'
        record=load_json(store/rel);receipts[name]=file_identity(store/rel)
        row=record['summary'];f=row['tile'];assert file_identity(store/f)==record['files'][f]
        with ZipFile(store/f) as z:
            blocks={tuple(x) for x in read_array(z,'blocks')}
            ids=read_array(z,'stage_slots');assert np.array_equal(read_array(z,'stage_m'),seg.stage[ids])
            byregion=np.zeros(7,np.int64)
            for iy in range(GROUP):
                for ix in range(GROUP):
                    by=region[0]*GROUP+iy;bx=region[1]*GROUP+ix
                    if (iy,ix) in blocks:
                        role,bed,owner=tile_arrays(z,iy,ix);wet=role==1
                        assert np.all(np.isfinite(bed[wet])&(bed[wet]<seg.stage[owner[wet]])) and np.all(np.isnan(bed[~wet]))
                        byregion+=np.bincount(role[role>0],minlength=7)
                    else:role,owner=empty,blank
                    visit(by,bx,seg.members(by,bx),seg.start,seg.owner,seg.vertices,seg.stage,role,owner,meter,different)
            np.testing.assert_array_equal(byregion,row['role_counts']);counts+=byregion
            np.testing.assert_array_equal(byregion,read_array(z,'role_counts'))
            area+=read_array(z,'role_area_km2');plate+=read_array(z,'plate_counts')
            owns[ids]+=read_array(z,'physical_counts');offers[read_array(z,'offered_slots')]+=read_array(z,'offered_counts')
            pairs=read_array(z,'conflicting_pairs');observed=read_array(z,'pair_cells')
            for val,num in zip(pairs,observed):
                a,b=divmod(int(val),len(owns));kind=tuple(sorted((int(p['order'][a]),int(p['order'][b]))))
                differences[str(kind)]=differences.get(str(kind),0)+int(num)
    if int(owns.sum())!=counts[1] or int(plate.sum())!=counts[1]:raise ValueError('Mosaic counts disagree')
    out.mkdir(exist_ok=True,parents=True);work.mkdir(exist_ok=True,parents=True)
    path=work/'fine-route-coverage.npz';np.savez_compressed(path,centerline_samples_by_role=meter,other_stage_centerlines=different,feature_physical_cells=owns,feature_offered_cells=offers)
    class_counts=meter.sum(axis=0)
    q=dict(atlas=key,regions=len(regions),receipt_set=receipts,profile=ident,role_counts=counts.tolist(),role_areas_km2=area.tolist(),physical_cells_by_winning_plate=plate[1:].tolist(),centreline_observations=class_counts.tolist(),
           independently_owned_feature_slots=int((owns>0).sum()),slots_touching_wet_swath=int((offers>0).sum()),slots_with_physical_centerline_samples=int((meter[:,1]>0).sum()),slots_with_any_midline_gaps=int((meter[:,0]>0).sum()),slots_with_mixed_level=int((different>0).sum()),centerline_observations_at_different_stage=int(different.sum()),stage_conflict_pixels_by_order=differences,eligible_profile_slots=int((p['status']==0).sum()),held_profile_slots=int((p['status']!=0).sum()))
    dest=f'drainage/fjords/s13/atlas-{key}/centreline-readback.npz'
    q['coverage_table']=dest
    q['separately_dispatched_family']='LP_trunk_795 and its own dependants, at the revised LP-F4 western bank.'
    old=load_json(store/'releases/northern-lp-authored-fjord-junctions-001.json')['summary']['spatial_units']
    with np.load(store/'drainage/fjords/s13/carve-profiles-v1.npz') as z:
        ids=z['feature_id'];offset=z['feature_offsets']
    historical=[]
    for tile in old:
        sign=tile['signed']
        row=dict(plate=tile['plate'],trunk=sign['trunk'],branch=sign['branch'],
                 previous_mouth_m=sign['mouth_floor_m'],previous_junction_m=sign['junction_floor_m'])
        for name,keyname in [('trunk','mouth'),('branch','junction')]:
            slot=np.flatnonzero(ids==sign[name]).item();v=seg.vertices[offset[slot]]
            gy,gx=np.floor(v[:2]).astype(int);by,bx=gy//BLOCK,gx//BLOCK
            region=(by//GROUP,bx//GROUP);rn=region_name(*region)
            rec=load_json(store/f'releases/fjord-atlas-{key}-{rn}.json')['summary']
            with ZipFile(store/rec['tile']) as arc:
                if (by%GROUP,bx%GROUP) in set(map(tuple,read_array(arc,'blocks'))):
                    roles,z,owner=tile_arrays(arc,by%GROUP,bx%GROUP)
                    role=int(roles[gy%BLOCK,gx%BLOCK]);physical=float(z[gy%BLOCK,gx%BLOCK]) if role==1 else None
                else:role,physical=0,None
            row[keyname]=dict(design_bed_m=float(v[3]),actual_nearest_bed_m=physical,role=role)
        assert row['junction']['design_bed_m']>row['mouth']['design_bed_m']
        historical.append(row)
    q['replacement_junction_readback']=historical
    doc=work/'atlas.json'
    from world_model.lp_fjord_terrain import CRS
    from world_model.lp_fjord_atlas import ROLES
    from screen import HERE,MODEL
    q['recipe_files']={str(f.relative_to(MODEL).as_posix()):file_identity(f) for f in (MODEL/'lp_fjord_terrain.py',MODEL/'lp_fjord_atlas.py',HERE/'build.py',Path(__file__))}
    q['physical_partition']=load_json(MODEL/'obligations/records/out/LEDGER.json')['inputs']['partition']
    q['separate_hydraulic_coverage']=load_json(HERE.parent/'fc29/overlap_r1/out/CHECK.json')
    from river_contacts import inspect
    q['authored_mega_rivers']=inspect(store,key,seg,water,MODEL)
    q.update(crs=CRS,pitch_projected_m=50,block_samples=512,blocks_per_region_axis=8,
             profile_file='drainage/fjords/s13/carve-profiles-v1.npz',terrain_prefix=f'terrain/fjords/s13/atlas-{key}/',role_codes=ROLES,
             coordinate_rule='Sample (row,col) centre = (50*(col+0.5), -50*(row+0.5)) in the given tangent Lambert conformal conic projection. Tile row and column indices are signed. All regions share one lattice.',
             array_format='Each region is a ZIP of NumPy arrays. blocks gives local (row,column) pairs. Each numbered subdirectory holds role[512,512], float32 bed_m and int32 feature. bed_m and feature follow role==1 in row-major order. Water surface in metres is stage_m at the matching entry in stage_slots. Every active sample has both elevations. Outside, zero means no branch overlay. ROLES 2 and 3 defer to the separate signed products; other positive roles record unresolved contacts.',
             older_junctions='Supersedes the four isolated fjord-junction physical bed files from northern-lp-authored-fjord-junctions-001. Their inland grade ran in the wrong direction. R13 mouth, shelf, lake and fairway products remain authoritative on their footprints.')
    doc.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
    arc=f'restart/fjords/s13/atlas-{key}.json'
    rec=publish(store,f'fjord-fine-atlas-{key}',{arc:(doc,file_identity(doc)),dest:(path,file_identity(path))},dict(atlas=arc,physical_samples=int(counts[1]),area_km2=area[1],registry_role='active five-plate fine fjord bed and surface mosaic'),policy,work)
    q.pop('receipt_set');q.update(index=arc,release=rec['manifest'])
    (out/'CHECK.json').write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args()
    try:
        main(a.work,a.out)
    except Exception:
        import traceback
        a.out.mkdir(exist_ok=True,parents=True)
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
