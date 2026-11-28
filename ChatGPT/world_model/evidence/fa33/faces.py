"""Tie native adjacent charts to the actual continuation of their installed neighbour."""
import numpy as np
import rasterio
from scipy import ndimage as nd
from build import SIZE,STORE,NO,previous,tile
from join import reconcile

DIRECTIONS=(('west',0,-1),('east',0,1),('north',-1,0),('south',1,0))
HORIZON=32

def towards_face(a,side):
    if side=='west':return a
    if side=='east':return a[...,::-1]
    if side=='north':return np.swapaxes(a,-2,-1)
    return np.swapaxes(a,-2,-1)[...,::-1]

def old_continuation(geo,ds,reference,owner,side):
    # Request the neighbouring source's own 8 km context. Extending the output
    # readback into that context keeps the generated shoulder independent of the
    # width and contents of the incoming square.
    outside={'west':(0,0,0,HORIZON),'east':(0,0,HORIZON,0),
             'north':(0,HORIZON,0,0),'south':(HORIZON,0,0,0)}[side]
    result,why=tile(geo,ds,reference,owner['tile'],captures=outside,regional=owner['version']>=4)
    if not result:return None,why
    native=towards_face(result[0],side)
    core=native[:,:,:SIZE];ghost=native[:,:,SIZE:SIZE+HORIZON].copy()
    with rasterio.open(owner.get('_pending_source',STORE/owner['terrain'])) as original:
        stored=towards_face(original.read(),side)
    last,projected=stored[:,:,-1],core[:,:,-1]
    both=(last[0]!=NO)&(projected[0]!=NO)
    if np.any((last[0]!=NO) != (projected[0]!=NO)):
        return None,'Retained edge has a different known-data footprint from its source continuation'
    discrepancy=np.where(both,last[0]-projected[0],0.)
    if np.max(np.abs(discrepancy))>1e-4:
        if 'west' not in owner and not owner.get('seam_controls'):
            return None,'Retained source edge is irreproducible'
        # The preceding chart had itself inherited a join. Continue its measured
        # edge correction into the overlap and release it within the 1.6 km strip.
        q=np.clip(np.arange(HORIZON)/(HORIZON-1),0,1)
        correction=discrepancy[:,None]*(1-q*q*(3.-2.*q))[None,:]
        valid=ghost[0]!=NO
        ghost[0,valid]+=correction[valid].astype('float32')
        ghost[1,valid]=np.where(ghost[0,valid]<0,0.,NO)
    return (ghost,last),None

def fit_faces(geo,ds,reference,key,active,data,aff,metrics,masks):
    y,x=key;locked=masks['fixed']|masks['drawn_pins']
    prior=previous(reference,aff,(SIZE,SIZE));locked|=(prior[0]!=NO)
    fitted=locked.copy();evidence={}
    for side,dy,dx in DIRECTIONS:
        neighbour=active.get((y+dy,x+dx))
        if neighbour is None:continue
        samples,why=old_continuation(geo,ds,reference,neighbour,side)
        if samples is None:return None,why
        ghost,last=samples
        target=towards_face(data,side);hard=towards_face(fitted,side)
        shared=~hard[:,:8]
        if np.any((~shared)&(~towards_face(locked,side)[:,:8])&(ghost[0,:,:8]!=target[0,:,:8])):
            return None,'Shared corner needs a multiway rock and water fit'
        tie=reconcile(ghost,target,hard)
        if not tie['comparable_ghost_cells']:return None,'No shared numerical support on adjoining bank'
        masks['face_'+side]=ghost[:,:,:8]
        masks['face_fixed_'+side]=hard[:,:8].copy()
        masks['neighbour_'+side]=last
        evidence[side]=dict(neighbour=neighbour['terrain'],**tie)
        hard[:,:8]=True
    if not evidence:return {},None
    base=previous(ds,aff,(SIZE,SIZE))
    old=(base[0]!=NO)|masks['shelf'];ref=prior[0]!=NO
    wet=data[1]!=NO;dry=(data[0]!=NO)&~wet;released=masks['ordinary_released']
    lab,_=nd.label(wet)
    exits=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1],lab[(base[1]!=NO)|ref|masks['shelf']]])
    if np.any(wet&~np.isin(lab,exits[exits>0])):return None,'Unjoined wet pocket across fitted neighbouring banks'
    metrics.update(dry_added=int((dry&~old&~ref).sum()),wet_added=int((wet&~old&~ref).sum()),
        regraded_bed=int((released&wet&(data[0]!=base[0])).sum()),former_wet_now_dry=int((released&dry).sum()),
        active_cells=int((data[0]!=NO).sum()),remaining_unbuilt=int((data[0]==NO).sum()),
        seam_controls=evidence)
    return evidence,None
