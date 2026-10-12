"""Actual C29 regional targets and overlap blend for complete eligible cells."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import ast
import io
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_fjord_sparse_v1 as noise
import carrand_regional_sparse_v1 as geometry


def equations(path):
    tree=ast.parse(path.read_text(encoding='utf-8'));branch=next(n for n in ast.walk(tree) if isinstance(n,ast.If) and any(isinstance(c,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='RC16' for t in c.targets) for c in n.body))
    def assigned(n,name):return isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)
    first=next(i for i,n in enumerate(branch.body) if assigned(n,'rel16'));last=next(i for i,n in enumerate(branch.body) if assigned(n,'lones16'));nodes=[]
    for n in branch.body[first:last]:
        if isinstance(n,ast.Delete) or (isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Tuple)):continue
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and ast.unparse(n.targets[0].value)=='family':continue
        nodes.append(n)
    names={'REGION_LOBE_AMP','REGION_K_SECTOR','REGION_GROUP0','LC_ACC'};c={}
    decl=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for target in n.targets for t in ast.walk(target))];exec(compile(ast.Module(decl,[]),str(path)+'[constants]','exec'),c)
    return compile(ast.Module(nodes,[]),str(path)+'[regional-fields]','exec'),{k:c[k] for k in names}


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);a=arrays(support['payloads']['membership']);lo,hi=cfg['slice'];idx=a['native_index'][lo:hi].copy();rid=a['region_id'][lo:hi].copy();del a
    h,w=support['native_shape'];yy,xx=np.divmod(idx,w);g=read(cfg['inputs']['provinces']);px=(g['dy_km']+g['dx_km'])/2;args=read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args'];assert float(args[args.index('--region-env-sigma-km')+1])==60.
    params=geometry.parameters(support,idx);assert np.array_equal(params['id'],rid) and (params['m']>.01).all()
    ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False);raw=read(cfg['inputs']['raw_stamps']);env,envproof=geometry.envelope(support,idx,raw,ref,px)
    donor,family,donorproof=geometry.nearest_lone(support,idx,raw,read(cfg['inputs']['raw_families']));del raw
    seed=noise.noise_points([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],'value');stats={r['name']:r for r in read(cfg['inputs']['regional_noise'])['fields']};ns={key:noise.noise_points([h,w],idx,stats[key],'unit') for key in ('region_lobes','region_k','region_sector')}
    mapping={'u':'u_shape','k':'k_mult','acc':'acc_crit_km2','dm':'d_mult','zs':'z_start','ceiling':'ceiling','upl_type':'upl_type','upl_group':'upl_group','upl_mean':'upl_mean','upl_peak':'upl_peak'}
    fields={k:np.zeros(len(idx),np.int32 if k=='upl_group' else np.float32) for k in mapping};overlap=np.zeros(len(idx),bool)
    for key in cfg['lone_parts']:
        old=arrays(read(cfg['inputs'][key])['payload']);pos=np.searchsorted(idx,old['native_index']);inside=pos<len(idx);found=np.flatnonzero(inside);found=found[idx[pos[found]]==old['native_index'][found]];take=pos[found]
        assert not overlap[take].any();overlap[take]=True;fields['upl_type'][take]=2
        for k in ('u','k','upl_mean','upl_peak','upl_group'):fields[k][take]=old[mapping[k]][found]
        del old
    code,constants=equations(paths['source']);base=ref[yy,xx];scope=dict(np=np,env16=env,z_rec=base,region_m=params['m'],region_id=params['id'],fm16=params['fm'],fp16=params['fp'],tf16=params['tf'],noise5=5.*seed,
        supp16=np.ones(len(idx),bool),free_=np.ones(len(idx),bool),protect=np.zeros(len(idx),bool),canyon_trunk=np.zeros(len(idx),bool),cls=np.full(len(idx),12,np.uint8),
        a=SimpleNamespace(lc_k=float(args[args.index('--lc-k')+1])),unit_noise=lambda km,key:ns[key],**constants,**fields)
    exec(code,scope)
    output=dict(native_index=idx,region_id=rid,region_m=params['m'],regional_summit_envelope_m=env,nearest_lone_native_index=donor,family=family,prior_lone_upland=overlap)
    output.update({mapping[k]:v for k,v in fields.items()})
    checks=dict(all_source_eligible=bool(scope['RC16'].all()),original_overlap_exact=np.array_equal(scope['ov16'],overlap),all_source_groups_exact=np.array_equal(fields['upl_group'],40000+rid.astype(np.int32)),all_finite=all(np.isfinite(v).all() for v in output.values()),source_peak_headroom=bool((fields['upl_peak']>=base+5.*seed+1.).all()),peak_above_mean=bool((fields['upl_peak']>=fields['upl_mean']+1.).all()))
    witnesses=[]
    for win in read(cfg['inputs']['previous_fields'])['windows']:
        b=win['bbox'];sel=(yy>=b[0])&(yy<b[1])&(xx>=b[2])&(xx<b[3]);old=arrays(win['payload']);errors={}
        for k in ('u','k','acc','dm','zs','ceiling','upl_type','upl_group','upl_mean','upl_peak'):
            oldkey={'u':'u','k':'k'}.get(k,mapping[k])+'_before_final_blend'
            if sel.any():errors[mapping[k]]=float(np.max(np.abs(fields[k][sel]-old[oldkey][yy[sel]-b[0],xx[sel]-b[2]])))
        checks[win['id']+'_prior_source_exact']=all(v==0 for v in errors.values());witnesses.append(dict(id=win['id'],cells=int(sel.sum()),errors=errors))
    assert all(checks.values()),dict(checks=checks,witnesses=witnesses)
    redundant={k:output.pop(k) for k in ('acc_crit_km2','d_mult','upl_type','ceiling')};assert (redundant['acc_crit_km2']==12).all() and (redundant['d_mult']==1).all() and (redundant['upl_type']==2).all() and np.array_equal(redundant['ceiling'],output['upl_peak'])
    buf=io.BytesIO();np.savez_compressed(buf,**output);assert buf.tell()<7*1024*1024,'Split source batch'
    dest=report.parent/'CARRAND_REGIONAL_NUMERIC_v1.npz';dest.write_bytes(buf.getvalue());out=report.parent/'CARRAND_REGIONAL_NUMERIC_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,slice=[lo,hi],cells=len(idx),overlapping_lone_upland_cells=int(overlap.sum()),envelope_context=envproof,nearest_lone_context=donorproof,
        constants=dict(acc_crit_km2=12.,d_mult=1.,upl_type=2,source_protect=False),aliases=dict(ceiling='upl_peak'),source_constants=constants,prior_witnesses=witnesses,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),whole_lone_prominence_applied=False,source_complete=False,driver_ready=False,
        scope='Actual regional target and original convex overlap-blend equations over every declared eligible point. Full regional smoothing support, whole lone/hill reference peaks, exact nearest-lone families and global noise retained. Original island precedence is already proven by complete ownership; actual island numerical fields and whole-lone prominence remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args();stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');cfg=load_json(profile);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    extra.append(Path(geometry.__file__))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(extra)))
