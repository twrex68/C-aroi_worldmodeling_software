"""Independent readback for the saved 50 m canyon checkpoint. Never imports terrain producers."""
import argparse,hashlib,json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'canyon_references'))
from measure import reach_metrics
def read(path):return json.loads(Path(path).read_bytes())
def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def route(receiver,start,outlet):
    p=[];seen=set();n=int(start)
    while 0<=n<receiver.size and n not in seen:
        p.append(n);seen.add(n)
        if outlet.flat[n] or receiver[n]==n:break
        n=int(receiver[n])
    return np.asarray(p,dtype=int)
def inspect(path,heads,corridor):
    run=path.parent;seq=read(run/'STEPS.json'); sha=digest(path)
    with np.load(path,allow_pickle=False) as f,np.load(run/'SURFACES.npz',allow_pickle=False) as out:
        z=f['bedrock_m']+f['cover_m'];fixed=f['fixed'];ports=f['outlets'];stage=f['water_stage_m'];rec=f['hydraulic_receiver'].ravel()
        meta=json.loads(str(f['metadata'])); restart=json.loads(str(f['benchmark_checkpoint']))
        last=seq[-1]['checkpoint'];shape=z.shape
        checks=dict(finite=bool(np.isfinite(z).all()),spacing=meta['spacing_m']==50,checkpoint_bytes=sha==last['identity']['sha256'],
                    checkpoint_count=restart['completed_updates']==len(seq) and [s['update'] for s in seq]==list(range(1,len(seq)+1)),
                    checkpoint_age=restart['model_time_years']==meta['time_years']==seq[-1]['time_years'],
                    rng_state=bool(restart.get('wall_rng_state',{}).get('state')),
                    saved_readback=all(s['checkpoint']['physical_and_rng_readback_exact'] is True for s in seq),
                    exported_surface=np.array_equal(out['candidate'],z[64:-64,64:-64]),
                    fixed_vector=np.array_equal(z[fixed],f['fixed_surface_m']))
        flat=np.fmax(z,stage).ravel()
        trunk=[];lines=[]
        def points(nodes):
            y,x=np.unravel_index(nodes,shape);return np.column_stack((x-64,shape[0]-65-y))
        for h,(x,y) in enumerate([(32900,18100),(32900,23700)]):
            start=(y+3200)//50*shape[1]+(x+3200)//50;p=route(rec,start,ports)
            checks[f'principal_{h+1}']=bool(ports.flat[p[-1]] and p[-1]%shape[1]==0 and np.all(np.diff(flat[p])<=1e-8))
            trunk.extend(p);lines.append((str(h),'principal',points(p)))
        trunks=set(trunk);records=[]
        for n in heads:
            pathnodes=route(rec,n,ports);hits=pathnodes[corridor.ravel()[pathnodes]]
            records.append(dict(head=int(n),first_corridor=int(hits[0]) if hits.size else None,terminal=int(pathnodes[-1]),links=len(pathnodes)-1))
            join=next((k for k,v in enumerate(pathnodes) if v in trunks),None)
            if join:lines.append((str(n),None,points(pathnodes[:join+1])))
        core=np.s_[64:-64,64:-64]
        rz=z[core][::-1];metrics=reach_metrics(rz,np.isfinite(stage[core][::-1]),np.zeros(rz.shape,bool),lines,['principal'])
        measures={}
        for k,stat in metrics.get('principal',{}).get('summary',{}).items():
            measures[k+'.n']=stat['n']
            for q,v in zip(['p10','p50','p90'],stat['p10_p50_p90']):measures[k+'.'+q]=v
        return dict(sha=sha,z=z,fixed=fixed,ports=ports,stage=stage,age=meta['time_years'],checks=checks,heads=records,measures=measures)
def compare(parent,candidate,controls,junction):
    with np.load(junction,allow_pickle=False) as j:cor=j['corridor']
    a,b=[inspect(p,controls['heads'],cor) for p in [parent,candidate]]
    fixed=a['fixed'];ix=np.asarray(controls['fixed_stage_flat'],int)
    checks={**b['checks'],'parent_readback':all(a['checks'].values()),'age_matched':a['age']==b['age'],
            'fixed_mask':np.array_equal(fixed,b['fixed']),'outlet_mask':np.array_equal(a['ports'],b['ports']),
            'fixed_heights':np.array_equal(a['z'][fixed],b['z'][fixed]),
            'prescribed_stages':np.array_equal(a['stage'].ravel()[ix],b['stage'].ravel()[ix],equal_nan=True)}
    # The registered canyon bench is the continuous gentle span on this 50 m transect.
    rule=controls.get('protected_checks',{}).get('inherited_bench',{})
    if rule.get('measure')=='longest_gentle_m':
        for surface in (a,b):
            profile=surface['z'][515:561,384]
            if len(profile)!=46:raise ValueError('Registered canyon bench transect is unavailable.')
            longest=run=0
            for rise in np.diff(profile):
                run=run+50 if abs(rise)<=10 else 0
                longest=max(longest,run)
            surface['measures']['longest_gentle_m']=longest
    delta=b['z']-a['z'];lost=[new['head'] for old,new in zip(a['heads'],b['heads']) if old['first_corridor'] is not None and new['first_corridor'] is None]
    return dict(surface_sha256=b['sha'],parent_sha256=a['sha'],passed=all(checks.values()),checks=checks,changed_cells=int(np.count_nonzero(delta)),max_abs_delta_m=float(abs(delta).max()),lost_heads=lost,heads=b['heads'],parent_heads=a['heads'],measures={'parent':a['measures'],'candidate':b['measures']})
def protection_failures(report,controls):
    misses=[];m=report['measures']
    for key,rule in controls['protected_checks'].items():
        if rule['kind']=='head_retention':ok=not report['lost_heads']
        elif rule['kind']=='minimum':
            k=rule['measure'];ok=k in m['candidate'] and m['candidate'][k]>=rule['value']
        else:ok=False
        if not ok:misses.append(key)
    return misses

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['parent','surface','controls','junction','claims','out']:p.add_argument('--'+n,required=True,type=Path)
    a=p.parse_args();controls=read(a.controls);claims=read(a.claims)
    report=compare(a.parent,a.surface,controls,a.junction)
    misses=[];m=report['measures']
    for item in claims['expect_measured']:
        k=item['measure'];tol=controls['tolerances'].get(k)
        if tol is None or tol<0 or any(k not in m[t] or not abs(m[t][k]-item[t])<=tol for t in ('parent','candidate')):misses.append(k)
    # Numerical protection rules are fixed by the review input, never invented from the builder's text.
    misses.extend(protection_failures(report,controls))
    if not controls['protected_checks'] or not all(k in claims for k in ('changed','expect_visible','protected_kept','not_claimed')):misses.append('missing protection checks or claim fields')
    report.update(candidate=claims['candidate'],claims_sha256=digest(a.claims),claims_supported=not misses,
                  protected_checks=controls['protected_checks'],controls_sha256=digest(a.controls),unsupported=misses,summary=f"{report['changed_cells']} cells changed; largest difference {report['max_abs_delta_m']:.2f} m.\nFixed checks: {report['passed']}.\nLost heads: {report['lost_heads']}; unsupported: {misses}.",tokens=0)
    a.out.write_text(json.dumps(report,indent=2,allow_nan=False))
if __name__=='__main__':main()

