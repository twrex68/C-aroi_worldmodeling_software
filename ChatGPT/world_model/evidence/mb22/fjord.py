"""Find a native two-bank transect inside LP-E041 whose fjord reaches class-zero sea."""
from collections import deque
import numpy as np
from scipy import ndimage
from handoff import D,E,ROOT,geom,inventoried,metric,output,read,save,tiles


def run(out):
    contact=inventoried(E/'mp22','map_r6/out/CONTACT.json')
    def source(key):
        rec=contact['sources'][key]
        p=ROOT/rec['path']
        assert tiles.sha256(p)==rec['sha256']
        return p
    with np.load(source('blocks')) as f:
        blocks=f['instance']
    with np.load(source('partition')) as f:
        cls,lakes=f['cls'],f['lake_id']
    heights=np.load(source('parent'),mmap_mode='r')
    shape=cls.shape
    globe_cls,globe_lakes=cls,lakes
    all_fjord=(cls==1)&(lakes==0)
    all_sea=(cls==0)&(lakes==0)
    marine_fjord=all_fjord & ndimage.binary_dilation(all_sea)
    open_fjord=ndimage.binary_propagation(marine_fjord,mask=all_fjord)
    by,bx=np.nonzero(blocks==41)
    first=np.maximum(np.array([by.min(),bx.min()])*96-1,0)
    last=np.minimum((np.array([by.max(),bx.max()])+1)*96+1,shape)
    y0,x0=map(int,first)
    y1,x1=map(int,last)
    cls=cls[y0:y1,x0:x1]
    lakes=lakes[y0:y1,x0:x1]
    owned=blocks[np.arange(y0,y1)[:,None]//96,np.arange(x0,x1)//96]==41
    eligible=owned & (cls==1) & (lakes==0)
    sea=(cls==0)&(lakes==0)
    coast=eligible & ndimage.binary_dilation(sea)
    connected=open_fjord[y0:y1,x0:x1] & eligible
    banks=owned & (cls>2)&(cls!=3)&(lakes==0)
    frame=geom.sheet_geom('lp',*shape)
    exits=[p['terminal_yx'] for p in contact['paths'] if p['terminal_kind']=='ocean']
    assert len(exits)==2
    best=None
    for transpose in (False,True):
        water,land=(eligible.T,banks.T) if transpose else (eligible,banks)
        for i,row in enumerate(water):
            transitions=np.flatnonzero(np.diff(row.astype(np.int8),prepend=0,append=0))
            starts,stops=transitions[::2],transitions[1::2]
            ok=(stops-starts>=3)&(stops-starts<=16)&(starts>0)&(stops<row.size)
            starts,stops=starts[ok],stops[ok]
            ok=land[i,starts-1]&land[i,stops]
            for a,b in zip(starts[ok],stops[ok]):
                lo,hi,mid=(int(a-1),int(b),int((a+b-1)//2))
                p=(mid,i) if transpose else (i,mid)
                if coast[p]:
                    continue
                bank=[(lo,i),(hi,i)] if transpose else [(i,lo),(i,hi)]
                loc=np.array(p)+first
                if min(heights[tuple(np.array(q)+first)] for q in bank)<=0:
                    continue
                la,lon=frame.latlon(*loc)
                distance=min(float(metric.gc_km(la,lon,*frame.latlon(*q))) for q in exits)
                key=(not bool(connected[p]),distance,*p,transpose)
                if best is None or key<best[0]:
                    best=(key,p,bank)
    assert best is not None
    score,p,bank=best
    center=tuple(np.array(p)+first)
    queue=deque([center])
    prev={center:None}
    end=None
    while queue:
        y,x=queue.popleft()
        if all_sea[y,x]:
            end=(y,x)
            break
        for dy,dx in ((1,0),(0,1),(-1,0),(0,-1)):
            q=y+dy,x+dx
            if 0<=q[0]<shape[0] and 0<=q[1]<shape[1] and q not in prev and (all_fjord[q] or all_sea[q]):
                prev[q]=(y,x)
                queue.append(q)
    path=[]
    while end is not None:
        path.append(end)
        end=prev[end]
    path=np.array(path[::-1],dtype=int).reshape(-1,2)
    assert bool(len(path))==bool(connected[p])
    bank=np.array(bank)+first
    axis=np.sign(bank[1]-bank[0])
    section=bank[0]+np.arange(np.abs(bank[1]-bank[0]).sum()+1)[:,None]*axis
    kind=cls[tuple((section-first).T)]
    assert np.all(kind[1:-1]==1) and (kind[[0,-1]]>2).all()
    cy,cx=np.array(p)+first
    for n in (48,96):
        ys,xs=cy-n//2,cx-n//2
        sl=np.s_[ys-y0:ys-y0+n,xs-x0:xs-x0+n]
        np.savez_compressed(out/f'fjord_{n}.npz',origin_yx=[ys,xs],native_class=cls[sl],
            lake_id=lakes[sl],district_41=owned[sl],c2_height_m=heights[ys:ys+n,xs:xs+n])
    save(out/'FJORD.json',dict(center_yx=[int(cy),int(cx)],bank_yx=bank.tolist(),
        coarse_bank_center_span_km=float(metric.gc_km(*frame.latlon(*bank[0]),*frame.latlon(*bank[1]))),
        wet_cells=int(len(section)-2),bank_class=kind[[0,-1]].tolist(),bank_height_m=heights[tuple(bank.T)][[0,1]].tolist(),
        nearest_contact_exit_km=score[1],fjord_cells=int(eligible.sum()),connected_fjord_cells=int(connected.sum()),
        section_yx=section.tolist(),path_yx=path.tolist(),route_steps=len(path)-1 if len(path) else None,
        route_c2_height_range_m=[float(heights[tuple(path.T)].min()),float(heights[tuple(path.T)].max())] if len(path) else None,
        sea_terminal_yx=path[-1].tolist() if len(path) else None,
        visited_cells=len(prev),section_scope='Prefer a globally ocean-connected LP fjord. Measure the nearest tested axis-aligned span with 3 to 16 wet cells and positive land banks.'))


if __name__=='__main__':
    run(output())
