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

def adjust(dry,frame,coast,records,controls):
    z=dry.copy();h,w=z.shape
    if coast in 'WE':
        cross=(np.arange(w) if coast=='W' else np.arange(w)[::-1])[None,:]
    else:
        cross=(np.arange(h) if coast=='N' else np.arange(h)[::-1])[:,None]
    locked=np.broadcast_to(cross==0,z.shape).copy()
    sides=np.zeros_like(locked);applied=[]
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
        spread=gaussian_filter1d(delta,4.)
        delta[~valid]=spread[~valid]
        reach=min(45,(h if along else w)//2)
        for i in range(reach):
            sl={'N':np.s_[i,:],'S':np.s_[-1-i,:],'W':np.s_[:,i],'E':np.s_[:,-1-i]}[face]
            t=i/reach
            z[sl]+=delta*(1.-t*t*(3.-2.*t))
        applied.append(dict(face=face,contacts=len(take),max_adjustment_m=float(np.max(np.abs(delta)))))
    assert applied
    # The earlier shore receiver and its minimum fall stay unchanged. The terrain
    # immediately inland grades into the matched lateral margins over several cells.
    shoulder=-np.expm1(-(cross/3.2)**2)
    z=dry+shoulder*(z-dry);z[locked]=dry[locked]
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
    held={}; repaired=set()
    for m in sorted((store/'releases').glob('plain-interior-v2-*.json')):
        packet=load_json(m);summary=packet['summary']
        for r in summary.get('outcomes',[]):
            if '-zrepair-' in m.name:repaired.add(r['id'])
            elif r['status']=='SIDE_JOIN_HELD':held[r['id']]=(m.name,r)
    return {k:v for k,v in held.items() if k not in repaired}

def main(work,out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=data)
    store=Path(load_json(POLICY)['destination']);gis=data/'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
    counts=[];start=time.monotonic()
    registry={}
    for round_name in ['la33','ln33']:
        for s in load_json(EV/round_name/'survey_r1/out/CONTACTS.json')['contacts']:
            registry[s['id']]=(round_name,s)
    work.mkdir(parents=True,exist_ok=True)
    for name,(parent,outcome) in pending(store).items():
        rnd,s=registry[name];coast=s.get('shore','W');key=f'plain-interior-v2-{rnd}-zrepair-{name}'
        declared.require_inside('lp',s['owner'],root=data)
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            tmp=Path(tmp);write(tmp/'site.json',s)
            subprocess.run([str(gis),'-B',str(HERE/'contacts.py'),str(tmp)],check=True)
            records=load_json(tmp/'faces.json')
            with np.load(tmp/'controls.npz') as controls:
                def construct(*args):
                    if coast=='W':
                        z,f,_,_,dy,dx=west(*args)
                        z,metrics,forms=adjust(z,f,coast,records,controls)
                        return z,f,forms,metrics,dy,dx
                    z,f,lat,_,_,dy,dx=meridional(*args)
                    z,metrics,forms=adjust(z,f,coast,records,controls)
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
