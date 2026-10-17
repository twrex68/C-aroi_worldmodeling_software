"""Find a real verified upland witness for the original active transient branch."""
import gc
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));proof=load_json(bound(cfg['inputs']['candidate_verified']));spatial=load_json(bound(cfg['inputs']['spatial']))
    assert candidate['passed'] and proof['passed'] and proof['inputs']['candidate']==cfg['inputs']['candidate']
    target=next(r for r in spatial['regions'] if r['initial_region']==110);d=load_json(bound(target['control']));b=d['native_bbox'];core=d['core_bbox']
    assert d['context_upland_cells']==0 and d['owned_upland_cells']==0 and d['needed_plateau_clock_cells']==0
    best=None;searched=[];old_area=(b[1]-b[0])*(b[3]-b[2]);pad=4
    for row in candidate['regions']:
        box=row['native_bbox']
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            dom=f['post_saddle_domain'];typ=f['upl_type'];um=dom&(typ>0)
            y,x=np.nonzero(um);y=y+box[0];x=x+box[2]
            assert not ((y>=b[0])&(y<b[1])&(x>=b[2])&(x<b[3])).any(),row['initial_region']
            if not len(y):searched.append(dict(initial_region=row['initial_region'],upland_cells=0));continue
            y0=np.minimum(b[0],np.maximum(0,y-pad));y1=np.maximum(b[1],np.minimum(7572,y+pad+1))
            x0=np.minimum(b[2],np.maximum(0,x-pad));x1=np.maximum(b[3],np.minimum(8192,x+pad+1));area=(y1-y0)*(x1-x0)-old_area
            i=int(np.argmin(area));key=(int(area[i]),int(y[i]*8192+x[i]))
            searched.append(dict(initial_region=row['initial_region'],upland_cells=len(y),minimum_added_cells=key[0]))
            if best is None or key<best[0]:
                ly,lx=int(y[i]-box[0]),int(x[i]-box[2]);assert not f['fixed'][ly,lx] and not f['driver_protect'][ly,lx]
                best=(key,dict(provider_region=row['initial_region'],provider=row['control'],provider_payload=row['payload'],native_yx=[int(y[i]),int(x[i])],upl_type=int(typ[ly,lx]),upl_group=int(f['upl_group'][ly,lx]),cls=int(f['cls'][ly,lx]),u_shape=float(f['u_shape'][ly,lx]),z_start=float(f['z_start'][ly,lx]),proposed_bbox=[int(y0[i]),int(y1[i]),int(x0[i]),int(x1[i])],added_cells=key[0]))
        del dom,typ,um,y,x,y0,y1,x0,x1,area;gc.collect()
    assert best is not None
    witness=best[1];c=witness['proposed_bbox'];held=load_json(bound(cfg['inputs']['held_passes']))
    contacts=[p['label'] for p in held['components'] if max(c[0],p['padded_bbox'][0])<min(c[1],p['padded_bbox'][1]) and max(c[2],p['padded_bbox'][2])<min(c[3],p['padded_bbox'][3])]
    dest=report.parent/'CARRAND_REGION110_UPLAND_CONTEXT_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],initial_region=110,current_bbox=b,core_bbox=core,witness=witness,search=searched,witness_padding_cells=pad,held_pass_contacts=contacts,smallest_added_rectangle_among_verified_candidates=True,global_nearest_upland_claim=False,source_extension_exported=False,branch_equivalence_proven=False,full_driver_prepared=False,new_erosion_admitted=False,scope='A real independently verified active upland cell can enter the context without altering the native tile or ownership. This only selects an actual source extension; complete source verification, spatial closure and original branch/fitting-state equivalence must follow.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
