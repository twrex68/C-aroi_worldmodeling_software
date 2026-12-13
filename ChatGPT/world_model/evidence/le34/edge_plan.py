"""Read the physical overlaps and bind each eastern continuation to the previously installed inland edge."""
import argparse, os, traceback
from collections import defaultdict
from pathlib import Path
import numpy as np
import rasterio
from world_model.evidence.cj30.reconcile import bounds,PREC
from world_model.evidence.la33.location import WHOLE,POLICY,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
HERE=Path(__file__).resolve().parent

def catalog(store):
    old={};east={}
    for mf in sorted((store/'releases').glob('*.json')):
        ours=mf.name.startswith('plain-interior-east-') and mf.stem[-3:].isdigit()
        if not ours and not mf.name.startswith(('plain-interior-v2-la33-','plain-interior-v2-ln33-','coastal-plain-','coastal-catchments-','inland-plain-42-19-')):continue
        m=load_json(mf);cat=m['summary'].get('catalog')
        if not cat:continue
        assert file_identity(store/cat)==m['files'][cat]
        for r in load_json(store/cat):(east if ours else old)[r['tile']]=r
    return old,east

def gather(store):
    old,east=catalog(store)
    bds={k:bounds(r['frame']) for k,r in old.items()};plans={}
    for key,r in east.items():
        f=r['frame'];a=bounds(f);contacts=[]
        for n,b in bds.items():
            west=max(a['W'],b['W']);eastlon=min(a['E'],b['E']);south=max(a['S'],b['S']);north=min(a['N'],b['N'])
            if eastlon-west<=PREC or north-south<=PREC:continue
            assert abs(west-a['W'])<=PREC and 0.<(eastlon-west)/f['dlon_deg']<.5
            contacts.append(dict(neighbour=n,source=old[n]['terrain'],intersection=[west,south,eastlon,north]))
        if contacts:
            plans[key]=dict(source=r,contacts=contacts)
    return old,east,plans

def main(out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',WHOLE,root=root);store=Path(load_json(POLICY)['destination'])
    old,east,plans=gather(store);summary={}
    for n,p in plans.items():
        r=p['source'];f=r['frame'];declared.require_inside('lp',r['native_bbox'],root=root)
        y=f['lat_n']-(np.arange(f['H'])+.5)*f['dlat_deg'];active=np.zeros(f['H'],bool);stats=[]
        with rasterio.open(store/r['terrain']) as ds:z=ds.read(1)[:,0]
        for c in p['contacts']:
            g=old[c['neighbour']]['frame'];q=-g['lat_n']+(np.arange(g['H'])+.5)*g['dlat_deg'];w,s,e,north=c['intersection']
            with rasterio.open(store/c['source']) as ds:oz=ds.read(1)[:,-1]
            ii=np.flatnonzero((y<north+PREC)&(y>s-PREC));active[ii]=True
            expected=np.interp(-y[ii],q,oz)
            stats.append(dict(contact=c['neighbour'],rows=len(ii),step=float(np.nanmax(abs(z[ii]-expected))),width_fraction=(e-w)/f['dlon_deg']))
        summary[n]=dict(max_step_m=max(t['step'] for t in stats),covered_rows=int(active.sum()),rows=f['H'],sides=stats)
    write(out/'PLAN.json',dict(total=len(east),corrections=len(plans),sites=summary))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
