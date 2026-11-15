"""Separate required bounds from extra conservative boxes; bind local tests."""
import argparse,hashlib,json,subprocess,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import numpy as np
    from world_model import drainage_contracts as dc
    source=D.parent/'cg14/TEST_INPUTS.json';identity=read(source)
    current=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*identity['pathspecs']],cwd=a.root).decode('utf-8').strip('\0').split('\0')))
    assert current==[v['path'] for v in identity['files']]
    for row in identity['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    attpath=a.root/'ChatGPT/world_model/attestations/20261114_cg14_local.json';att=read(attpath)
    assert att['passed'] and att['tests_run']==443 and not att['skips'] and att['full_suite_rerun']
    for row in att['files']:assert sha(a.root/row['path'])==row['sha256'],row['path']
    v=read(D/'verify_r2/out/VERIFY.json');f=read(D/'verify_r1/out/VERIFY.json');assert v['passed'] and f['passed']
    path=D/'focused_r1/out/REFUSAL_INPUTS.npz';assert sha(path)==v['refusal_inputs_sha256']
    with np.load(path,allow_pickle=False) as data:z={k:data[k] for k in data.files}
    origin=z['origin'];ports=z['ports'];fixed=z['fixed'];h,w=shape=origin.shape
    g=tuple(np.asarray(z['geometry_'+k],float) for k in ('gyy','gxy','gyx','gxx'))
    def up(x):
        out=np.asarray(x,np.float32);return np.where(out.astype(float)<x,np.nextafter(out,np.float32(np.inf)),out)
    def down(x):
        out=np.asarray(x,np.float32);return np.where(out.astype(float)>x,np.nextafter(out,np.float32(-np.inf)),out)
    pl=up(origin.astype(float)-z['down_m']);ph=down(origin.astype(float)+z['up_m']);pl[fixed]=ph[fixed]=origin[fixed]
    historicalcap=v['frozen_final_error_cap_m'];currentcap=v['current_request_cap_m'];ref=z['reference'];wish=z['desired'].astype(np.float32).copy();wish[fixed]=origin[fixed]
    requiredlo=np.maximum(pl.astype(float),ref.astype(float)-historicalcap);requiredhi=np.minimum(ph.astype(float),ref.astype(float)+historicalcap)
    cases=[('required_physical_and_historical_error',requiredlo,requiredhi),
        ('required_plus_current_request_cap',np.maximum(requiredlo,wish.astype(float)-currentcap),np.minimum(requiredhi,wish.astype(float)+currentcap)),
        ('required_plus_previous_final_physical_box',np.maximum(requiredlo,z['immutable_final_lower']),np.minimum(requiredhi,z['immutable_final_upper']))]
    results={};payload={}
    for name,l,u in cases:
        lo,hi=up(l),down(u);bad=lo>hi
        row=dict(empty_intervals=int(bad.sum()),selected_terrain=False)
        if not bad.any():
            level,r,order,drop=dc._interval_flood(origin.ravel(),lo.ravel(),hi.ravel(),ports.ravel(),tuple(v.ravel() for v in g),h,w,.005)
            level=level.reshape(shape);finite=np.isfinite(level)
            # Exhaustive independent Bellman reconstruction, including unreachable cells.
            best=np.full(shape,np.inf);best[ports]=lo[ports]
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    if not(dy or dx):continue
                    s=(slice(max(0,-dy),min(h,h-dy)),slice(max(0,-dx),min(w,w-dx)))
                    t=(slice(max(0,dy),min(h,h+dy)),slice(max(0,dx),min(w,w+dx)))
                    length=np.hypot(dy*g[0][s]+dx*g[2][s],dy*g[1][s]+dx*g[3][s])*1000
                    fall=origin[s].astype(float)-origin[t];need=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
                    candidate=up(np.maximum(lo[s].astype(float),level[t].astype(float)+need))
                    delta=np.zeros(candidate.shape);np.subtract(candidate.astype(float),level[t],out=delta,where=finite[t])
                    insufficient=finite[t]&(delta<need)
                    while insufficient.any():
                        candidate[insufficient]=np.nextafter(candidate[insufficient],np.float32(np.inf))
                        np.subtract(candidate.astype(float),level[t],out=delta,where=finite[t]);insufficient=finite[t]&(delta<need)
                    candidate=np.where(finite[t]&(candidate<=hi[s])&~ports[s],candidate,np.inf)
                    best[s]=np.minimum(best[s],candidate)
            assert np.array_equal(level,best)
            assert int(finite.sum())==len(order) and np.all(level[finite]>=lo[finite]) and np.all(level[finite]<=hi[finite])
            flat=level.ravel();reached=ports.ravel().copy();ids=np.flatnonzero(r>=0)
            assert np.all(flat[ids].astype(float)-flat[r[ids]]>=drop[ids])
            for node in np.argsort(flat):
                if r[node]>=0:reached[node]=reached[r[node]]
            assert np.array_equal(reached,finite.ravel())
            row.update(reachable_cells=int(finite.sum()),unreachable_cells=int((~finite).sum()),feasible=bool(finite.all()),independent_bellman_all_neighbors_exact=True,all_reachable_cells_have_witness=True)
            payload.update({name+'_'+k:value for k,value in dict(floor=level,receiver=r.reshape(shape),drop=drop.reshape(shape),lower=lo,upper=hi).items()})
            if name=='required_plus_previous_final_physical_box':
                certificate=D/'verify_r2/out/SUBSET_CERTIFICATE.npz';assert sha(certificate)==v['subset_feasibility']['certificate_sha256']
                with np.load(certificate,allow_pickle=False) as cert:
                    assert np.array_equal(cert['floor'],level) and np.array_equal(cert['receiver'],r.reshape(shape))
        results[name]=row
    np.savez_compressed(a.out/'FEASIBILITY.npz',**payload)
    save(a.out/'IDENTITY.json',dict(passed=True,tests_passed=443,skips=0,full_suite_rerun=False,input_files=len(current),all_hashes_match=True,file_set_unchanged=True,
        source_identity=dict(path=source.relative_to(a.root).as_posix(),sha256=sha(source)),carried_attestation=dict(path=attpath.relative_to(a.root).as_posix(),sha256=sha(attpath)),
        fields_verification_sha256=sha(D/'verify_r1/out/VERIFY.json'),constraints_verification_sha256=sha(D/'verify_r2/out/VERIFY.json'),
        diagnostic_feasibility_cases=results,feasibility_sha256=sha(a.out/'FEASIBILITY.npz'),scientific_acceptance=False,production_adoption=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
