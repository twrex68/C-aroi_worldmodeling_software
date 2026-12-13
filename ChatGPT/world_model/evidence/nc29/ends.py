"""Locate every subcell centreline observation without a wet atlas pixel and test its nearest wet centre."""
import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from world_model.lp_fjord_atlas import read_array
from world_model.lp_fjord_terrain import BLOCK,GROUP
from world_model.safe_io import load_json
from build import get_inputs,region_name

def main(out):
    store,policy,seg,water,p,ident,key=get_inputs();n=len(seg.stage)
    j=load_json(Path(__file__).parent/'check_r1/out/CHECK.json')
    with np.load(store/j['coverage_table']) as z:counts=z['centerline_samples_by_role'][:,0]
    with np.load(store/j['profile_file']) as z:
        chain=z['chainage_m'];wet=z['wet_length_m'];feature=z['feature_id']
    @lru_cache(maxsize=128)
    def roles(by,bx):
        ry,rx=by//GROUP,bx//GROUP;name=region_name(ry,rx)
        receipt=store/f'releases/fjord-atlas-{key}-{name}.json'
        if not receipt.exists():return np.zeros((BLOCK,BLOCK),np.uint8)
        tile=load_json(receipt)['summary']['tile']
        with ZipFile(store/tile) as z:
            k=f'{by%GROUP}_{bx%GROUP}/role'
            return read_array(z,k) if k+'.npy' in z.namelist() else np.zeros((BLOCK,BLOCK),np.uint8)
    sites=[];classes=Counter()
    for slot in np.flatnonzero(counts):
        for s in range(seg.offset[slot],seg.offset[slot+1]-1):
            a,b=seg.vertices[s:s+2];dy,dx=b[:2]-a[:2]
            steps=max(1,int(np.ceil(np.hypot(dy,dx)*2)))
            t=np.arange(steps+1)/steps;t=t[a[3]+t*(b[3]-a[3])<seg.stage[slot]]
            if not len(t):continue
            loc=a[:2]+t[:,None]*[dy,dx];cells=np.floor(loc).astype(int)
            for by,bx in np.unique(cells//BLOCK,axis=0):
                group=np.flatnonzero((cells[:,0]//BLOCK==by)&(cells[:,1]//BLOCK==bx))
                ry,rx=(cells[group]%BLOCK).T;missing=group[roles(int(by),int(bx))[ry,rx]==0]
                for k in missing:
                    gy,gx=cells[k];d=chain[s]+t[k]*(chain[s+1]-chain[s]);end=min(d,abs(wet[slot]-d));adjacent=[];contacts=set()
                    for yy in range(gy-1,gy+2):
                        for xx in range(gx-1,gx+2):
                            role=roles(yy//BLOCK,xx//BLOCK)[yy%BLOCK,xx%BLOCK]
                            if role:contacts.add(int(role))
                            if role==1:adjacent.append(float(50*np.hypot(yy+.5-loc[k,0],xx+.5-loc[k,1])))
                    kind=('receiving face' if d<=36 else 'emergence or head' if abs(wet[slot]-d)<=36 else 'interior')
                    classes[kind]+=1
                    sites.append(dict(feature=str(feature[slot]),slot=int(slot),location=kind,along_m=float(d),end_distance_m=float(end),nearest_active_centre_m=(min(adjacent) if adjacent else None),adjacent_surface_roles=sorted(contacts),grid_yx=[int(gy),int(gx)]))
    assert len(sites)==counts.sum()
    out.mkdir(exist_ok=True,parents=True)
    (out/'ENDS.json').write_text(json.dumps(dict(count=len(sites),classes=classes,without_active_neighbor=sum(r['nearest_active_centre_m'] is None for r in sites),max_neighbor_distance_m=max((r['nearest_active_centre_m'] or 0 for r in sites)),sites=sites),indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();main(a.out)
