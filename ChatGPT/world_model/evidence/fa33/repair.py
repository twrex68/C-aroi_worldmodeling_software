"""Restore inherited ground outside D-110 and rebuild newly bound ground on the same 50 m lattice."""
import os
import time
import tempfile
from pathlib import Path
import numpy as np
import rasterio
from build import (APPROVED,HERE,MASTER,NATIVE,NO,POLICY,SIZE,STORE,dispatch,file_identity,load_json,
    previous,save,signed_profiles,tile,write)
from fine import FineGeography,constrain,DIGEST
from faces import DIRECTIONS,towards_face,fit_faces
from regional_support import shelf
from regional import completed
from batches import save_group
from world_model.obligations import declared

def run(a):
    start=time.monotonic()
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    reg=declared.record()['registry_sha256'];active,_,_=completed(reg)
    geo=FineGeography(root,signed_profiles());pending={k for k,r in active.items() if r.get('d110_reviewed')!=DIGEST}
    source_count=len(pending)
    records=[];files={};proof=[];ref=Path(load_json(APPROVED)['terrain'])
    with tempfile.TemporaryDirectory(dir=a.work) as temp,rasterio.open(STORE/MASTER) as ds,rasterio.open(ref) as approved:
        local=Path(temp)
        while pending:
            # Repair the actual donor before reapplying its retained collar.
            eligible=[]
            for rc in sorted(pending):
                old=active[rc]
                sides=set(old.get('seam_controls',{}))|({'west'} if old.get('west') else set())
                donors={(rc[0]+dr,rc[1]+dc) for side,dr,dc in DIRECTIONS if side in sides}
                if not donors&pending:eligible.append((rc,sides,donors))
            if not eligible:raise ValueError('Cyclic older face dependencies')
            rc,sides,donors=eligible[0];old=active[rc];pending.remove(rc)
            with rasterio.open(STORE/old['terrain']) as t:
                data=t.read();aff=t.transform
            area=data.shape[1:];land,district=geo.d110.window(aff,area)
            baseline=previous(ds,aff,area);reference=previous(approved,aff,area)
            if old['version']>=4:
                s=shelf(STORE,aff,area,ds.crs);has=s[0]!=NO;baseline[:,has]=s[:,has]
            with np.load(STORE/old['ownership']) as z:masks={k:z[k] for k in z.files}
            prev=data.copy();outside=land&~district
            missing=land&district&(data[0]==NO)
            if missing.any():
                output,reason=tile(geo,ds,approved,rc,regional=old['version']>=4)
                if output is None:raise ValueError((rc,reason))
                candidate=output[0];data[:,missing]=candidate[:,missing]
            metrics={k:v for k,v in old.items() if k not in ('release','terrain','identity','ownership','west','seam_controls',
                'version_join','prior_same_window','source_operator_hashes','_pending_source')}
            constrain(data,baseline,reference,outside,metrics,masks)
            if sides:
                # Retain the measured source continuation wherever both the donor and its adjoining
                # collar did not change. Regenerate from the donor context on changed ground.
                for side,dy,dx in DIRECTIONS:
                    if side not in sides:continue
                    who=active[(rc[0]+dy,rc[1]+dx)]
                    target=towards_face(data,side)
                    with rasterio.open(who.get('_pending_source',STORE/who['terrain'])) as neighbor:
                        endpoint=towards_face(neighbor.read(),side)[:,:,-1]
                    historical='neighbour_'+side
                    saved=masks.get(historical,masks.get('west_last'))
                    before=towards_face(prev,side)[:,:,:32]
                    face_changed=not (np.array_equal(endpoint,saved) and np.array_equal(target[:,:,:32],before))
                    if face_changed:
                        from faces import old_continuation
                        from join import reconcile
                        continuation,reason=old_continuation(geo,ds,approved,who,side)
                        if continuation is None:raise ValueError((rc,side,reason))
                        ghost,edge=continuation
                        lock=towards_face(masks['fixed']|masks['drawn_pins']|(reference[0]!=NO)|outside,side)
                        observation=reconcile(ghost,target,lock)
                        masks['neighbour_'+side]=edge;masks['face_'+side]=ghost[:,:,:8];masks['face_fixed_'+side]=lock[:,:8]
                    else:
                        observation=old.get('seam_controls',{}).get(side,{})
                        if not observation:observation={k:old[k] for k in ('comparable_ghost_cells','exact_source_columns','ghost_overlap_m')}
                        if historical not in masks:
                            masks['neighbour_'+side]=saved;masks['face_'+side]=masks['west_ghost']
                            masks['face_fixed_'+side]=towards_face(masks['fixed']|masks['drawn_pins']|(reference[0]!=NO)|outside,side)[:,:8]
                    metrics.setdefault('seam_controls',{})[side]=dict(**{k:v for k,v in observation.items() if k!='neighbour'},neighbour=who['terrain'])
                for k in ('west_ghost','west_last'):masks.pop(k,None)
                constrain(data,baseline,reference,outside,metrics,masks)
            metrics['previous_generation']=old['version']
            metrics['d110_missing_prior']=int(missing.sum())
            metrics['d110_missing_after']=int((land&district&(data[0]==NO)).sum())
            metrics['d110_handoff_cells']=int((outside & (baseline[0]==NO)&(reference[0]==NO)).sum())
            metrics['prior_same_window']=old['terrain']
            token=f'p{old["plate"]}-r{rc[0]}-c{rc[1]}-d110'
            work=local/str(len(records));work.mkdir()
            tif=work/'terrain.tif';write(tif,data,ds.crs,aff)
            ident=file_identity(tif);prefix='fjords/v5/'+token+'-'+ident['sha256'][:10]
            terrain='terrain/'+prefix+'/terrain.tif';mask='restart/'+prefix+'/owned.npz'
            packed=work/'owned.npz';np.savez_compressed(packed,**masks)
            metrics.update(terrain=terrain,ownership=mask,identity=ident,
                fine_producer={n:file_identity(HERE/n) for n in ('fine.py','build.py','repair.py')})
            doc=work/'restart.json';save(doc,metrics)
            files.update({terrain:(tif,ident),mask:(packed,file_identity(packed)),'restart/'+prefix+'/restart.json':(doc,file_identity(doc))})
            records.append(metrics);active[rc]=dict(**metrics,_pending_source=tif)
            proof.append(dict(tile=rc,missing_prior=int(missing.sum()),missing_after=metrics['d110_missing_after'],
                changed=int((prev[0]!=data[0]).sum()),handoff=metrics['d110_handoff_cells']))
            if time.monotonic()-start>350:break
        entries=save_group(STORE,local,files,records,reg,load_json(POLICY))
    save(a.out/'BUILT.json',dict(status='PASS',registry=reg,products=entries,deferred=[],eligible=source_count,
        remaining=len(pending),geographic_evidence=proof,seconds=time.monotonic()-start))
if __name__=='__main__':
    dispatch(run)
