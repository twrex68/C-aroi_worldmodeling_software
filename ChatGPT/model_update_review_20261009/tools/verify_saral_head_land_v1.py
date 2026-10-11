"""Independently check locality and shoreline limits of both head-land options."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_bank_join_candidate_v2 as candidate
import saral_branch_banks_v1 as branch
import saral_wet_network_v2 as network
import saral_confluence_reader_v2 as confluence
import saral_width_revision_reader_v1 as mr
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_head_land_verify_v1.json'

def worker(report):
    p=load_json(PROFILE);r=p['control'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];c=load_json(ROOT/r['path']);inp=c['upstream_inputs'];r=c['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:arrays={k:f[k] for k in f.files}
    main=mr.SaralWidthRevision(ROOT/inp['main']['path']);net=network.SaralWetNetwork(main,ROOT/inp['tributaries']['path']);k=net.ids.index(c['parameters']['branch']);old=net.models[k].data
    prior=load_json(ROOT/c['inputs']['study']['path']);par=prior['parameters']
    with np.load(ROOT/inp['regional_support']['path'],allow_pickle=False) as f:coarse=f['coarse_plain_datum_m'];origin=f['native_origin_yx']
    step=load_json(ROOT/inp['scaffold']['path'])['parameters']['coarse_step_native_cells'];checks={};rows=[]
    for tag in ['gentle','wide']:
        prefix=tag+'_override_';over={key[len(prefix):]:val for key,val in arrays.items() if key.startswith(prefix)};model=candidate.SaralBankJoinCandidate(net,coarse,origin,step,par,{net.ids[k]:over});b=model.models[k];after=old['chainage_km']>=8
        checks[tag+'_all_wet_and_course_controls_unchanged']=all(np.array_equal(b.data[key],old[key]) for key in ['native_yx','chainage_km','water_m','bed_m','depth_m','width_km'])
        checks[tag+'_all_other_branches_unchanged']=all(all(np.array_equal(v,net.models[j].data[key]) for key,v in m.data.items()) for j,m in enumerate(model.models) if j not in [0,k])
        checks[tag+'_after_8km_bank_controls_exact']=all(np.array_equal(v[after],old[key][after]) if key in old else np.all(v[after]==1) for key,v in over.items())
        checks[tag+'_terrace_stays_4m']=b.terrace_height==4
        checks[tag+'_rims_above_terrace']=all(np.all(b.data[side+'_rim_above_water_m']>=6) for side in ['left','right'])
        ids=np.flatnonzero(old['chainage_km']<=8);errors=[];valid_count=0
        for sign in [-1,1]:
            for eps in [1e-6,1e-5]:
                pts=b.offset_points(ids,sign*(old['width_km'][ids]/2+eps));z=model.sample_xyz(pts);raw=b.sample_xyz(pts);use=~z['wet']&np.isfinite(raw['minimum_land_m']);errors.extend(abs(z['land_m'][use]-raw['minimum_land_m'][use]).tolist());valid_count+=int(use.sum())
        error=max(errors,default=float('inf'));checks[tag+'_dry_shore_limit_below_1mm']=error<.001 and valid_count>0;rows.append(dict(id=tag,shore_probe_count=valid_count,maximum_shore_limit_error_m=error))
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,check_count=len(checks),options=rows,scope='Independent saved override locality and continuous dry-shore tests. Does not validate a hydraulic divide, whole terrain or approval.'))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [candidate,branch,network,confluence,mr,banks,original,inv]]))
