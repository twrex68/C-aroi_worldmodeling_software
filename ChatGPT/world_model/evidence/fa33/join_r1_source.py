"""Extend each independently built bank east on the source grid using an overlapping physical collar."""
import os
import tempfile
from pathlib import Path
import numpy as np
import rasterio
from rasterio.transform import from_origin
from scipy import ndimage as nd

from build import (APPROVED, HERE, MASTER, POLICY, SIZE, STORE, Geography, NO,
                   dispatch,file_identity,load_json,previous,publish,
                   save,signed_profiles,tile,write)
from world_model.obligations import declared

def reconcile(ghost,neighbor,fixed):
    """Tie the first 400 m exactly to the west chart; fade the signed height over the next 1.2 km."""
    width=ghost.shape[-1]
    original=neighbor[:,:,:width].copy()
    valid=(ghost[0]!=NO)&(original[0]!=NO)
    arc=np.clip((np.arange(width)-7)/(width-8),0,1)
    t=(arc*arc*(3.-2.*arc))[None,:]
    movable=valid & ~fixed[:,:width]
    bed=((1.-t)*ghost[0]+t*original[0]).astype('float32')
    neighbor[0,:,:width][movable]=bed[movable]
    neighbor[1,:,:width][movable]=np.where(bed[movable]<0.,0.,NO)
    # Remember missing support as missing. Never manufacture elevations across a gap.
    keep=(~valid)&(~fixed[:,:width])
    keep[:,8:]=False
    neighbor[:,:,:width][:,keep]=ghost[:,keep]
    early=~fixed[:,:8]
    np.testing.assert_array_equal(neighbor[:,:,:8][:,early],ghost[:,:,:8][:,early])
    diff=np.abs(original[0]-ghost[0])[valid]
    return dict(ghost_overlap_m=50*width,exact_source_columns=8,comparable_ghost_cells=int(valid.sum()),
        ghost_disagreement_land_water=int(np.sum(valid&((original[1]!=NO)!=(ghost[1]!=NO)))),
        ghost_height_difference_p50_p95_max_m=np.percentile(diff,[50,95,100]).tolist() if len(diff) else [])

def run(a):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    current=load_json(HERE/'build_r5/out/BUILT.json')['products']
    plan=load_json(HERE/'sites_r2/out/SITES.json')
    known={tuple(site['tile']):site for site in plan['queue']}
    geo=Geography(root,signed_profiles());reg=declared.record()['registry_sha256']
    approved_path=load_json(APPROVED)['terrain'];policy=load_json(POLICY)
    joined=[];defers=[]
    width=32
    with rasterio.open(STORE/MASTER) as ds,rasterio.open(approved_path) as approved:
        for west in current:
            by,bx=west['tile'];key=(by,bx+1)
            if any(v['tile']==list(key) for v in current):continue
            candidate,reason=tile(geo,ds,approved,key)
            if not candidate:
                defers.append(dict(tile=list(key),plate=west['plate'],reason=reason));continue
            donor,reason=tile(geo,ds,approved,(by,bx),capture_east=width)
            if not donor:raise ValueError(('Missing source at known published bank',reason))
            data,aff,metrics,masks=candidate
            proof=donor[0];ghost=proof[:,:,SIZE:]
            with rasterio.open(STORE/west['terrain']) as t:
                np.testing.assert_array_equal(proof[:,:,:SIZE],t.read())
            seam=reconcile(ghost,data,masks['fixed']|masks['drawn_pins'])
            if seam['comparable_ghost_cells']<width*8:
                defers.append(dict(tile=list(key),plate=west['plate'],reason='No substantive occupied common collar'));continue
            base=previous(ds,aff,(SIZE,SIZE))
            prior=previous(approved,aff,(SIZE,SIZE))
            ref=prior[0]!=NO
            np.testing.assert_array_equal(data[:,ref],prior[:,ref])
            released=masks['ordinary_released'];original=base[0]!=NO
            np.testing.assert_array_equal(data[:,masks['fixed']],base[:,masks['fixed']])
            wet=data[1]!=NO;dry=(data[0]!=NO)&~wet;new=~original&~ref
            lab,_=nd.label(wet);exits=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1],lab[(base[1]!=NO)|ref]])
            unsupported=wet&~np.isin(lab,exits[exits>0])
            if unsupported.any():
                defers.append(dict(tile=list(key),plate=west['plate'],reason='Cross-face candidate leaves an unjoined wet component'));continue
            metrics.update(dry_added=int((new&dry).sum()),wet_added=int((new&wet).sum()),
                regraded_bed=int(np.sum(released&wet&(data[0]!=base[0]))),former_wet_now_dry=int((released&dry).sum()),
                active_cells=int((data[0]!=NO).sum()),remaining_unbuilt=int((data[0]==NO).sum()))
            site=known.get(key,dict(plate=west['plate'],parent=west['parent'],branch=west['branch'],
                tile=list(key),source_pair_checked=False,adjoining_source=west['tile']))
            token=f"p{site['plate']}-r{by}-c{bx+1}-joined"
            with tempfile.TemporaryDirectory(dir=a.work) as tmp:
                local=Path(tmp);tif=local/'terrain.tif';write(tif,data,ds.crs,aff)
                with rasterio.open(tif) as t:np.testing.assert_array_equal(t.read(),data)
                keyhash=file_identity(tif)['sha256'][:10]
                prefix='terrain/fjords/v5/'+token+'-'+keyhash
                proof_file=local/'collar.npz';np.savez_compressed(proof_file,west_last=proof[:,:,SIZE-1],
                    west_ghost=ghost[:,:,:8],**masks)
                terrain=prefix+'/terrain.tif';mask='restart/'+prefix[8:]+'/owned.npz'
                rec=dict(**site,**metrics,**seam,source_plan=plan['source'],terrain=terrain,identity=file_identity(tif),
                    ownership=mask,approved=file_identity(Path(approved_path)),registry=reg,version_join=1,
                    west=west['terrain'],queue_member=(key in known),stage_m=0.,pitch_m=50.,context_m=8000.,
                    source_operator_hashes={f.name:file_identity(f) for f in [HERE/'build.py',HERE/'banks.py',HERE/'bay.py',HERE/'join.py']})
                doc=local/'restart.json';save(doc,rec)
                files={terrain:(tif,file_identity(tif)),mask:(proof_file,file_identity(proof_file)),
                    'restart/'+prefix[8:]+'/restart.json':(doc,file_identity(doc))}
                pub=publish(STORE,'fjord-v5-'+token+'-'+keyhash,files,dict(scope='Shared 50 m bank face',registry=reg),policy,local)
                joined.append(dict(**rec,release=pub['manifest']))
    save(a.out/'BUILT.json',dict(status='PASS',products=joined,deferred=defers,registry=reg))
    if not joined:raise ValueError('No adjoining east tile could be fused to a physical bank')

if __name__=='__main__':
    dispatch(run)
