"""Bounded read-only follow-up: native channel connectivity and same-generation provenance.
Writes a new evidence JSON only. No terrain modification or production execution.
"""
from pathlib import Path
import sys, json, hashlib, datetime
from collections import deque

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / 'ChatGPT/.python-packages'))
import numpy as np
from scipy import ndimage as ndi
RF = PROJECT / 'v3_new_world/modeling/intermediates/rf1'
OUT = PROJECT / 'ChatGPT/physical_model/outputs/s7_readiness_audit_20260920_01'
S8 = np.ones((3,3), bool)


def channel_components():
    with np.load(RF / 'partition_20260919_v2/lp_partition.npz') as p:
        cls, lids = p['cls'], p['lake_id']
    h = np.load(RF / 'heights_v12_20260919_v4/lp_elev_v12.npy', mmap_mode='r')
    ys,xs = np.nonzero(cls == 3)
    unseen = set(zip(ys.tolist(),xs.tolist()))
    rows=[]
    while unseen:
        seed=min(unseen); unseen.remove(seed); queue=deque([seed]); cells=[]
        lake_contacts={}; marine_contacts=[]
        while queue:
            y,x=queue.popleft(); cells.append((y,x))
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    if not (dy or dx): continue
                    yy,xx=y+dy,x+dx
                    if not (0<=yy<h.shape[0] and 0<=xx<h.shape[1]): continue
                    pt=(yy,xx)
                    if pt in unseen:
                        unseen.remove(pt); queue.append(pt)
                    k=int(lids[yy,xx])
                    if k:
                        lake_contacts.setdefault(k,[]).append(float(h[y,x]-h[yy,xx]))
                    elif cls[yy,xx] in (0,1):
                        marine_contacts.append(float(h[y,x]-h[yy,xx]))
        cy,cx=np.array(cells).T
        rows.append(dict(pixels=len(cells), min_m=float(h[cy,cx].min()),
            max_m=float(h[cy,cx].max()), lake_ids=sorted(lake_contacts),
            lake_contact_channel_minus_surface_m={k:[min(v),max(v)] for k,v in lake_contacts.items()},
            marine_contacts=len(marine_contacts)))
    return sorted(rows,key=lambda r:-r['pixels'])


def named_component(slug, component):
    with np.load(RF / f'ranges_20260918_v3/{slug}_ranges.npz') as z:
        raw=z['lone_mnt'] | z['amb_mnt']
    labels,_=ndi.label(raw,S8)
    objs=ndi.find_objects(labels)
    box=objs[component-1]
    sub=labels[box]==component
    with np.load(RF / f'partition_20260919_v2/{slug}_partition.npz') as p:
        cls=p['cls']
    h=np.load(RF / f'heights_v12_20260919_v4/{slug}_elev_v12.npy',mmap_mode='r')
    k,n=np.unique(cls[box][sub],return_counts=True)
    pad=100
    near=(slice(max(0,box[0].start-pad),min(cls.shape[0],box[0].stop+pad)),
          slice(max(0,box[1].start-pad),min(cls.shape[1],box[1].stop+pad)))
    nearby={str(code):int((cls[near]==code).sum()) for code in [2,3,7,9]}
    return dict(slug=slug, component=component, bbox_yxyx=[box[0].start,box[0].stop,box[1].start,box[1].stop],
                class_counts={str(int(i)):int(j) for i,j in zip(k,n)},
                actual_max_m=float(h[box][sub].max()), nearby_class_pixels=nearby)


def main():
    inventory=json.loads((OUT/'inventory.json').read_text(encoding='utf-8'))
    unchanged=[]
    for r in inventory['sources']:
        p=PROJECT/r['path']
        unchanged.append(dict(path=r['path'],unchanged=hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']))
    d=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
           producer=str(Path(__file__).relative_to(PROJECT)),
           script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           channel_components=channel_components(),
           et61=named_component('ela_tarem',61),
           source_stability=unchanged)
    with (OUT/'water_followup.json').open('x',encoding='utf-8') as f:
        json.dump(d,f,indent=2,ensure_ascii=False)
    print(json.dumps({k:v for k,v in d.items() if k!='source_stability'},indent=2))
    print('All inspected sources unchanged:',all(r['unchanged'] for r in unchanged))


if __name__=='__main__': main()
