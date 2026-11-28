"""Regrade the exact shared GIS faces of held parcels and reopen their whole downstream terrain."""
import argparse,hashlib,os,subprocess,tempfile,time,traceback
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d,grey_erosion
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from world_model.evidence.la33.location import EV,POLICY,WHOLE,write
from world_model.evidence.la33.alluvium import cut_connected,west,meridional,measures
from world_model.evidence.la33.relief import ShapeLimit
from world_model.evidence.la33.carve import carve_task
from world_model.evidence.ln33.carve import build_one

HERE=Path(__file__).resolve().parent

def adjust(dry,frame,coast,records,controls,approach_cells=3.2):
    z=dry.copy();h,w=z.shape
    if coast in 'WE':
        cross=(np.arange(w) if coast=='W' else np.arange(w)[::-1])[None,:]
    else:
        cross=(np.arange(h) if coast=='N' else np.arange(h)[::-1])[:,None]
    locked=np.broadcast_to(cross==0,z.shape).copy()
    sides=np.zeros_like(locked);applied=[]
    combined=np.zeros_like(z);votes=np.zeros_like(z);strength=np.zeros_like(z)
    hard_sum=np.zeros_like(z);hard_count=np.zeros_like(z)
    for face in ('N','S','W','E'):
        take=[(n,f) for n,f in enumerate(records) if f['face']==face]
        if not take:continue
        along=face in 'NS';n=w if along else h
        outer={'N':np.s_[0,:],'S':np.s_[-1,:],'W':np.s_[:,0],'E':np.s_[:,-1]}[face]
        desired=np.full(n,np.nan);edge=dry[outer]
        for i,_ in take:desired[controls['index'+str(i)]]=controls['target'+str(i)]
        valid=np.isfinite(desired);delta=np.where(valid,desired-edge,0.)
        if not valid.any():continue
        sides[outer]|=valid
        hard_sum[outer][valid]+=desired[valid];hard_count[outer][valid]+=1.
        spread=gaussian_filter1d(delta,4.)
        delta[~valid]=spread[~valid]
        reach=min(45,(h if along else w)//2)
        for i in range(reach):
            sl={'N':np.s_[i,:],'S':np.s_[-1-i,:],'W':np.s_[:,i],'E':np.s_[:,-1-i]}[face]
            t=i/reach
            smooth=1.-t*t*(3.-2.*t)
            vote=1./(1.+i)**2
            applicable=np.abs(delta)>1.e-12
            combined[sl]+=vote*delta
            votes[sl]+=vote*applicable
            strength[sl]=np.maximum(strength[sl],smooth*applicable)
        applied.append(dict(face=face,contacts=len(take),max_adjustment_m=float(np.max(np.abs(delta)))))
    assert applied
    # The earlier shore receiver and its minimum fall stay unchanged. The terrain
    # immediately inland grades into the matched lateral margins over several cells.
    shoulder=-np.expm1(-(cross/approach_cells)**2)
    z=dry+shoulder*strength*np.divide(combined,votes,out=np.zeros_like(z),where=votes>0)
    # Where two sides meet, each pixel represents one height. Fix the actual
    # boundary once and blend its two smooth interior adjustments without doubling.
    z[sides]=hard_sum[sides]/hard_count[sides];z[locked]=dry[locked]
    sides[locked]=False
    candidate=cut_connected(z,locked,sides)
    deep=np.where(z-candidate>.035,candidate,1.e6)
    a,b=np.mgrid[-6:7,-6:7]
    banks=grey_erosion(deep,structure=-(.095*np.hypot(a,b)+.017*(a*a+b*b)),mode='nearest')
    fitted=np.minimum(z,banks);fitted[sides|locked]=z[sides|locked]
    final=cut_connected(fitted,locked,sides)
    windows,bad=measures(final,frame,1 if coast in 'WE' else 0)
    if bad:raise ShapeLimit(str(dict(reason='post-join class measures',failed=bad,windows=windows)))
    assert np.array_equal(final[locked],dry[locked])
    return final,windows,[dict(**v,contact_fit=applied) for v in windows]

def pending(store):
    held={};repaired=set();tries={}
    for m in sorted((store/'releases').glob('plain-interior-v2-*.json')):
        packet=load_json(m);summary=packet['summary']
        for r in summary.get('outcomes',[]):
            if '-zrepair-' in m.name:
                tries[r['id']]=tries.get(r['id'],0)+1
                if r['status']=='VERIFIED':repaired.add(r['id'])
            elif r['status'] in ('SIDE_JOIN_HELD','MORPHOLOGY_HELD'):held[r['id']]=(m.name,r)
    return {k:(*v,tries.get(k,0)) for k,v in held.items() if k not in repaired and
            tries.get(k,0)<(3 if v[1]['status']=='SIDE_JOIN_HELD' else 2)}

def main(work,out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=data)
    store=Path(load_json(POLICY)['destination']);gis=data/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
    counts=[];start=time.monotonic()
    registry={}
    for round_name in ['la33','ln33']:
        for s in load_json(EV/round_name/'survey_r1/out/CONTACTS.json')['contacts']:
            registry[s['id']]=(round_name,s)
    work.mkdir(parents=True,exist_ok=True)
    for name,(parent,outcome,prior_fits) in pending(store).items():
        rnd,s=registry[name];coast=s.get('shore','W');key=f'plain-interior-v2-{rnd}-zrepair-{name}'
        if prior_fits:key+='-v'+str(prior_fits+1)
        declared.require_inside('lp',s['owner'],root=data)
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            tmp=Path(tmp);write(tmp/'site.json',s)
            subprocess.run([str(gis),'-B',str(HERE/'contacts.py'),str(tmp)],check=True)
            records=load_json(tmp/'faces.json')
            with np.load(tmp/'controls.npz') as controls:
                def construct(*args):
                    if coast=='W':
                        if outcome['status']=='MORPHOLOGY_HELD':
                            from world_model.evidence.lc34.relief_fit import graduated
                            site,edge,lat,source=args
                            z,f,forms,metrics,dy,dx=graduated(site,edge,source,lat)
                        else:z,f,forms,metrics,dy,dx=west(*args)
                        if records:z,metrics,forms=adjust(z,f,coast,records,controls,.55 if prior_fits else 3.2)
                        return z,f,forms,metrics,dy,dx
                    if outcome['status']=='MORPHOLOGY_HELD':
                        from world_model.evidence.lc34.relief_fit import graduated
                        z,f,lat,forms,metrics,dy,dx=graduated(*args)
                    else:z,f,lat,forms,metrics,dy,dx=meridional(*args)
                    if records:z,metrics,forms=adjust(z,f,coast,records,controls,.55 if prior_fits else 3.2)
                    return z,f,lat,forms,metrics,dy,dx
                if coast=='W':result=carve_task((s,tmp,store),construct)
                else:
                    scratch=tmp/name;scratch.mkdir();result=build_one(s,scratch,store,construct)
            write(tmp/'work.json',dict(key=key,planned=[name],outcomes=[result],requalified_from=parent))
            cmd=[str(gis),'-B',str(EV/rnd/'install.py'),str(tmp)]
            install=subprocess.run(cmd,capture_output=True)
            if install.returncode:
                (out/'GIS_ERROR.txt').write_bytes(install.stdout+install.stderr);raise RuntimeError('GIS readback failed')
            r=load_json(store/'releases'/(key+'.json'))['summary']
            counts.append(dict(site=name,key=key,original=outcome['reason'],result=r['outcomes'][0],contacts=len(records),area_km2=r['dry_area_km2']))
            write(out/'CORRECTED.json',dict(sites=counts))
        if time.monotonic()-start>235:break
    write(out/'CORRECTED.json',dict(sites=counts,remaining_recorded=len(pending(store))))

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for k in ['work','out']:a.add_argument('--'+k,type=Path,required=True)
    o,_=a.parse_known_args();o.out.mkdir(exist_ok=True,parents=True)
    try:main(o.work,o.out)
    except Exception:
        (o.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
