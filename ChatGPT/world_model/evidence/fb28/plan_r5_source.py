"""Trace the original LP red/orange ink independently and locate attached sea-fjord junctions."""
import argparse
from collections import Counter,defaultdict
import json
import math
import mmap
import os
from pathlib import Path
import re
import traceback

import numpy as np
from PIL import Image
from scipy import ndimage
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

BASE='Review/overlays and ai output'
ARCH='v3_new_world/modeling/intermediates/archive_s12_20260925/session_ce718594_20261004_06/builder_RET'
CONTROL_SHA='6bcdb052972b936a12403a0f3b3a2dacb491945c5eab5b37a11b45eba255794c'
WHOLE=[0,0,7572,8192]

def records(path):
    with path.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as doc:
        first=doc.find(b'"features": [')
        end_array=doc.find(b'\n ]',first)
        assert first>=0 and end_array>first
        for m in re.compile(rb'(?m)^  \{\r?\n   "id": "').finditer(doc,first,end_array):
            end=doc.find(b'\n  }',m.start())+4
            if end<=m.start():raise ValueError('Could not read complete feature')
            yield json.loads(doc[m.start():end])

def pixel_masks(pristine,marked,nb,up):
    with Image.open(pristine) as original,Image.open(marked) as painted:
        assert original.size==painted.size
        box=(170,480,170+nb['w']*up,480+nb['h']*up)
        before=np.asarray(original.convert('RGB').crop(box))
        after=np.asarray(painted.convert('RGB').crop(box))
    changed=np.any(before!=after,axis=2)
    # Match the red/orange extraction thresholds on changed pixels, directly on RGB.
    pos=np.where(changed);rgb=after[pos].astype(float)/255
    high=rgb.max(axis=1);low=rgb.min(axis=1);span=high-low
    sat=np.divide(span,high,out=np.zeros_like(span),where=high>0)
    # Both allowed hue ranges have red as the maximum RGB component.
    gc=(high-rgb[:,1])/np.where(span==0,1,span)
    bc=(high-rgb[:,2])/np.where(span==0,1,span)
    val=(((bc-gc)/6.)%1.)*360.
    rr=(rgb[:,0]==high)&(sat>=.30)
    red=np.zeros(changed.shape,bool);orange=red.copy()
    red[pos]=rr&((val>=340)|(val<=8))
    orange[pos]=rr&(val>8)&(val<=44)
    return red,orange

def closest(q,p):
    a=p[:-1];d=np.diff(p,axis=0);ds=np.linalg.norm(d,axis=1)
    s=np.clip(((q-a)*d).sum(1)/np.maximum(ds*ds,1e-20),0,1)
    err=np.linalg.norm(a+d*s[:,None]-q,axis=1);i=int(np.argmin(err))
    return float(err[i]),float((np.cumsum(np.r_[0.,ds])[i]+s[i]*ds[i])/ds.sum())

def classify(f):
    text=f['provenance']
    match=re.search(r'(red|orange) component (\d+)',text)
    plate=re.search(r'plate (LP-F\d+)',text)
    if not (match and plate): raise ValueError(text)
    colour,num=match.groups()
    origin='main' if ('own branch' not in text and 'own sub-branch' not in text) else 'side'
    return plate.group(1),colour,int(num),origin

def write(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',WHOLE,root=root)
    art=root/BASE/'S13_fjord_marking'
    registry={r['id']:r for r in load_json(art/'REGISTRY.json')}
    control=root/BASE/'S13_compositions/control_LPF-b1_full.json'
    checked_sha(control,CONTROL_SHA)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    tf=NativeTransform.from_json(root/TRANSFORM)
    byplate=defaultdict(Counter);stats=Counter();trunks={};branches=[]
    for f in records(control):
        tier=f['tier'];stats[tier]+=1
        if tier!='authored_stroke':continue
        plate,col,num,origin=classify(f)
        byplate[plate][col+'_'+origin]+=1
        f['source_ink']=[plate,col,num,origin]
        if f['order']=='trunk':trunks[f['id']]=f
        elif col=='orange' and origin=='main':branches.append(f)
    assert len(trunks)==1239 and sum(stats.values())==118580
    choices=defaultdict(list)
    for f in branches:
        parent=trunks.get(f.get('joins'))
        if not parent:continue
        pb=parent['r136_2c'];fb=f['r136_2c']
        if pb.get('receiving_level_m')!=0 or not (1.2<=pb['mouth_width_km']<=8):continue
        if not (1.4<=fb['junction_arc_km']<=22. and fb['total_length_km']>=5.):continue
        if parent['source_ink'][0]!=f['source_ink'][0]:continue
        p=np.asarray([[v['y'],v['x']] for v in parent['centreline_native']])
        b=np.asarray([[v['y'],v['x']] for v in f['centreline_native']])
        err,frac=closest(b[-1],p)
        difference=abs(pb['mouth_abs_elevation_m']-frac*pb['total_length_km']*pb['backgrade_rate_m_per_km']-fb['mouth_abs_elevation_m'])
        if difference>.35 or err>1.:continue
        length_extent=np.linalg.norm(b[0]-b[-1])
        if length_extent<2:continue
        choices[f['source_ink'][0]].append((err+difference+.1*abs(fb['junction_arc_km']-4.),f['id'],parent,f))
    plates={};selected=[]
    for i in range(1,6):
        plate=f'LP-F{i}';entry=registry[plate]
        up=entry['upsample'];nb=entry['native_bbox']
        pristine=art/entry['file'];marked=art/(pristine.stem+' marked.png')
        checked_sha(pristine,entry['sha256'])
        red,orange=pixel_masks(pristine,marked,nb,up)
        ref=root/ARCH/'extractions'/f'{plate}_extracted.json'
        ext=load_json(ref,max_bytes=90*1024**2)
        rmask,omask=red.sum(),orange.sum()
        assert rmask==ext['red']['n_drawn_px'] and omask==ext['orange']['n_drawn_px'],(plate,rmask,omask,ext['red']['n_drawn_px'],ext['orange']['n_drawn_px'])
        district=dict(pristine=file_identity(pristine),marked=file_identity(marked),extraction=file_identity(ref),
                      raw_ink_pixels=dict(red=int(rmask),orange=int(omask)),extracted_components={k:ext[k]['n_components'] for k in ('red','orange')},
                      authored_controls=dict(byplate[plate]),eligible_junctions=len(choices[plate]))
        plates[plate]=district
        if not choices[plate]:continue
        hits=0
        for _,_,parent,branch in sorted(choices[plate],key=lambda v:(v[0],v[1])):
            sources=[]
            for feat,mask in [(parent,red),(branch,orange)]:
                label,col,idx,_=feat['source_ink']
                comp=next(r for r in ext[col]['components'] if r['component_id']==idx)
                original=np.array(comp['main_poly_panel'])
                xy=np.rint(original).astype(int)
                direct=mask[xy[:,0],xy[:,1]]
                # Thinning and 2/3-pixel closing may put a centre immediately adjacent to real ink.
                hit=np.zeros(len(xy),dtype=bool)
                for dy in range(-2,3):
                    for dx in range(-2,3):
                        yy=np.clip(xy[:,0]+dy,0,mask.shape[0]-1);xx=np.clip(xy[:,1]+dx,0,mask.shape[1]-1)
                        hit|=mask[yy,xx]
                sources.append(dict(id=feat['id'],colour=col,component_id=idx,panel_points=len(xy),
                                    raw_ink_hits=int(direct.sum()),within_two_pixels=int(hit.sum()),native_poly=comp['main_poly_native']))
            if any(s['raw_ink_hits']<1 or s['within_two_pixels']<.85*s['panel_points'] for s in sources):continue
            selected.append(dict(plate=plate,trunk=parent,branch=branch,original_sources=sources))
            hits+=1
            if hits==4:break
    census=dict(schema='lp-primary-ink-audit-v1',staged_sha256=CONTROL_SHA,tier_counts=dict(stats),per_plate=plates,
                source_art_registry=file_identity(art/'REGISTRY.json'),artist_role='red main fjords, orange branch corridors; red and orange component side paths were also extracted',
                staged_geometry='smoothed and resampled with deterministic bends, shoreline snaps and branch attachment; generated tiers do not acquire authored provenance',
                selected=[dict(plate=r['plate'],trunk=r['trunk']['id'],branch=r['branch']['id']) for r in selected])
    out.mkdir(parents=True,exist_ok=True)
    (out/'SOURCE.json').write_text(json.dumps(census,indent=2)+'\n',encoding='utf8')
    (out/'JUNCTIONS.json').write_text(json.dumps(selected,indent=2,allow_nan=False)+'\n',encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:write(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
