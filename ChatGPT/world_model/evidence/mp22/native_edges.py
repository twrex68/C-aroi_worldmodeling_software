"""Trace the saved map edges through affine native pixel footprints.

Enumerate every half-integer grid crossing. Between successive events each
sheet's containing cell is constant. Changing sheets requires an overlapping
wet interval. Coordinates on native boundaries use the half-open pixel rule.
"""
import numpy as np
from scipy import ndimage
from pathlib import Path
from base_screen import SLUGS, geom, planet, ROOT, D, read, save, output, tiles
from crossings import interfaces
from world_model.marine_connectivity import ordered_water_path


def spans(yx, delta, shape):
    events = []
    for origin,step,limit in zip(yx,delta,shape):
        if abs(step)<1e-12:
            continue
        lo,hi = sorted((origin,origin+step))
        first = max(-1,int(np.floor(lo-.5))+1)
        last = min(limit-1,int(np.ceil(hi-.5))-1)
        for k in range(first,last+1):
            f = (k+.5-origin)/step
            if 0<f<1:
                events.append(f)
    return events


def run(out):
    records=read(D/'map_r4/out/BASE.json')
    manifest=read(ROOT/'v3_new_world/modeling/intermediates/rf1/world_master_20261001_b1_v1/stitch_input_manifest.json')
    sheets=[]
    for slug in SLUGS:
        entry=next(e for e in manifest['sources'] if e['slug']==slug)
        for key in ('transform','partition'):
            assert tiles.sha256(Path(entry[key]['path']))==entry[key]['sha256']
        g=geom.sheet_geom(slug)
        assert g.kind=='affine'
        with np.load(entry['partition']['path']) as pack:
            sheets.append((g,pack['cls']))
    results={}
    for sea,roles,start,anchor,(ox,oy),cut,approach in interfaces():
        world=np.array(records['results'][sea]['base_screened_path_world_xy'])
        x0,y0=world.min(axis=0)-5
        x1,y1=world.max(axis=0)+6
        local=roles[y0-oy:y1-oy,x0-ox:x1-ox]
        h,w=local.shape
        yy,xx=np.indices(local.shape)
        lat=planet.WORLD_LAT_MAX-(yy+y0+.5)*2*planet.WORLD_LAT_MAX/3848
        lon=(xx+x0+.5)*360/8192
        # The fixed five-pixel search envelope contains all initially witnessed nodes.
        seeds=np.zeros_like(local,bool)
        seeds[world[:,1]-y0,world[:,0]-x0]=True
        band=ndimage.binary_dilation(seeds,iterations=4)&(local>0)
        frames=[]
        for g,cls in sheets:
            cy,cx=g.inverse(lat,lon)
            frames.append((cy,cx,cls))
        cache={}
        def edge(left,right):
            key=tuple(sorted((left,right)))
            if key in cache:
                return cache[key]
            a,b=key
            data=[]
            events=[0.,1.]
            for cy,cx,cls in frames:
                y,x=cy[a],cx[a]
                dy,dx=cy[b]-y,cx[b]-x
                # An affine world wrap is outside this registered window.
                assert abs(dy)<16 and abs(dx)<16
                events.extend(spans((y,x),(dy,dx),cls.shape))
                data.append((y,x,dy,dx,cls))
            events=sorted(set(events))
            bits=[]
            for f in [0.,*((a+b)/2 for a,b in zip(events,events[1:])),1.]:
                wet=0
                for i,(y,x,dy,dx,cls) in enumerate(data):
                    r,c=int(np.floor(y+f*dy+.5)),int(np.floor(x+f*dx+.5))
                    if 0<=r<cls.shape[0] and 0<=c<cls.shape[1]:
                        if cls[r,c]!=0:
                            wet=0
                            break
                        wet |= 1<<i
                bits.append(wet)
            ok=all(bits) and all(a&b for a,b in zip(bits,bits[1:]))
            cache[key]=(bool(ok),bits)
            return cache[key]
        oldpath=[(int(y-y0),int(x-x0)) for x,y in world]
        blocked=sum(not edge(a,b)[0] for a,b in zip(oldpath,oldpath[1:]))
        if blocked:
            # Nodes and faces are distinct. A rejected edge cannot be jumped diagonally.
            mesh=np.zeros((2*h-1,2*w-1),np.uint8)
            mesh[::2,::2]=np.where(band,local,0)
            for y,x in zip(*np.where(band)):
                a=(y,x)
                for dy,dx in [(1,0),(0,1)]:
                    b=(y+dy,x+dx)
                    if b[0]>=h or b[1]>=w or not band[b] or abs(int(local[a])-int(local[b]))>1:
                        continue
                    if edge(a,b)[0]:
                        mesh[2*y+dy,2*x+dx]=min(local[a],local[b])
            path=ordered_water_path(mesh,tuple(2*v for v in oldpath[0]),tuple(2*v for v in oldpath[-1]))
            chosen=[(y//2,x//2) for y,x in path[::2]] if path else []
        else:
            chosen=oldpath
        assert all(edge(a,b)[0] for a,b in zip(chosen,chosen[1:]))
        counts={}
        for a,b in zip(chosen,chosen[1:]):
            for bit in set(edge(a,b)[1]):
                counts[str(bit)]=counts.get(str(bit),0)+1
        result=dict(previous_path_edges=len(oldpath)-1,previous_edges_blocked=blocked,
            edge_verified=bool(chosen),verified_steps=len(chosen)-1 if chosen else None,
            route_world_xy=[[int(x+x0),int(y+y0)] for y,x in chosen],
            edges_touching_each_coverage_bitset=counts,assessed_edges=len(cache))
        if chosen:
            z=np.array(chosen)
            q=local[tuple(z.T)]
            assert q[0]==1 and q[-1]==3 and set(np.diff(q).tolist())=={0,1}
        results[sea]=result
    save(out/'NATIVE_EDGES.json',dict(results=results,sheets=SLUGS,native_class_required=0,
         source_search_radius_pixels=4,final_shoreline=False,bed_tested=False))

if __name__=='__main__':
    run(output())
