"""Enumerate the D01/D15 contact and trace native C2 outflow from both sides."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import numpy as np
from cearoi_metric_v1 import gc_km
from cearoi_s12_sheet_geom_v3 import sheet_geom
from source_map import D, ROOT, read, save, output, tiles


def run(out):
    bound = read(D.parent/'mj21/bind_r1/out/BINDING.json')['sources']
    def path(key):
        row=bound[key]
        p=ROOT/row['path']
        assert tiles.sha256(p)==row['sha256']
        return p
    contact=next(c for c in read(path('boundaries'))['contracts'] if c['contract_id']=='324a05fb1644')
    info={r['district_instance_id']:r for r in read(path('districts'))['instances']}
    assert [info[contact[k]]['class_id'] for k in ('a','b')]==['D01','D15']
    block=info[contact['a']]['geometry']['block_px']
    with np.load(path('blocks')) as z:
        owners=z['instance']
    with np.load(path('partition')) as z:
        cls,lake=z['cls'],z['lake_id']
    c2=np.load(path('parent'),mmap_mode='r')
    height,width=c2.shape
    geo=sheet_geom('lp',height,width)
    def owner(yx):
        return int(owners[yx[0]//block,yx[1]//block])
    offsets=np.array([(dy,dx) for dy in (-1,0,1) for dx in (-1,0,1) if dy or dx])
    @lru_cache(maxsize=12000)
    def successor(yx):
        y,x=yx
        if cls[yx]<=2 or lake[yx]>0:
            return
        yy,xx=(offsets+[y,x]).T
        valid=(yy>=0)&(xx>=0)&(yy<height)&(xx<width)
        yy,xx=yy[valid],xx[valid]
        grade=(float(c2[yx])-c2[yy,xx].astype(float))/gc_km(*geo.latlon(y,x),*geo.latlon(yy,xx))
        i=int(np.argmax(grade))
        if grade[i]>0:
            return int(yy[i]),int(xx[i])
    face=[]
    for by,bx in zip(*np.where(owners==1)):
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            ny,nx=by+dy,bx+dx
            if not (0<=ny<owners.shape[0] and 0<=nx<owners.shape[1] and owners[ny,nx]==41):
                continue
            for k in range(block):
                y=int(by*block+(k if dx else block-1 if dy>0 else 0))
                x=int(bx*block+(k if dy else block-1 if dx>0 else 0))
                face.append(((y,x),(y+dy,x+dx)))
    assert len(face)==block==96
    classes,ends={},{}
    witnesses=[]
    for side,district in [(0,1),(1,41)]:
        counts,terms=Counter(),Counter()
        for pair in face:
            start=pair[side]
            counts[str(int(cls[start]))]+=1
            dest=successor(start)
            if dest is None or owner(dest)!=owner(pair[1-side]):
                continue
            track=[start,dest]
            while (nxt:=successor(track[-1])) is not None:
                track.append(nxt)
            p=track[-1]
            kind='lake' if lake[p]>0 or cls[p]==2 else {0:'ocean',1:'fjord'}.get(int(cls[p]),'land sink')
            terms[kind]+=1
            witnesses.append(dict(from_district=district,start_yx=start,terminal_yx=p,terminal_kind=kind,
                terminal_district=owner(p),terminal_m=float(c2[p]),steps=len(track)-1,path_yx=track))
        classes[str(district)]=dict(counts)
        ends[str(district)]=dict(terms)
    fjord_cells=0
    for by,bx in zip(*np.where(owners==41)):
        fjord_cells+=int((cls[by*block:(by+1)*block,bx*block:(bx+1)*block]==1).sum())
    save(out/'CONTACT.json',dict(contract=contact['contract_id'],shared_faces=contact['shared_crossings'],
         face_samples=len(face),face_ends_yx=[face[0],face[-1]],face_classes=classes,
         d15_fjord_cells=fjord_cells,terminal_counts_by_origin=ends, paths=witnesses,
         landward_band_km=contact['metric_width_km']['effective'],
         sources={k:bound[k] for k in ('districts','boundaries','blocks','partition','parent')}))


if __name__=='__main__':
    run(output())
