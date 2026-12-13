"""Recover the authored yellow river strokes and their topology in drawing coordinates."""
import argparse
from collections import Counter, deque
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

from c1_fjord_regions_v5 import _v5_zhang_suen
import numpy as np
from PIL import Image
from scipy import ndimage
from world_model.obligations import declared


SOURCE = 'ChatGPT/world_model/obligations/records/lp_mega_rivers_20261127/author_map.png'
SIGNATURE = 'c8924255a18c2c273e13df8bc7f133f5388fa323c885dde90ce93060de135450'
FULL = np.ones((3,3),bool)


def yellow(rgb):
    r,g,b = np.moveaxis(rgb.astype(np.int16),2,0)
    # The strong yellow overprint has more red than the green base and a
    # large red/blue separation. Include its antialias fringe only when joined
    # to strong ink. The blue sea, neutral relief glyphs and frame are excluded.
    core = (r>=165) & (g>=176) & (r-b>=64) & (g-b>=70) & (r-g>=-38)
    weak = (r>=127) & (g>=158) & (r-b>=46) & (g-b>=60) & (r-g>=-51)
    labels, _ = ndimage.label(weak,FULL)
    present = np.unique(labels[core])
    return core, np.isin(labels,present[present>0])


def ink_rows(local, sy, sx):
    rows = []
    for y,row in enumerate(local):
        limits = np.flatnonzero(np.diff(np.r_[False,row,False])) + sx.start
        rows.append([y+sy.start,*map(int,limits)])
    return rows


def neighbours(cells, pixel):
    y,x = pixel
    for dy,dx in [(-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)]:
        other = (y+dy,x+dx)
        if other in cells and not (dy and dx and ((y+dy,x) in cells or (y,x+dx) in cells)):
            yield other


def subpath(neighbors, cluster, start, end):
    if start == end:
        return [start]
    queue = deque([start])
    prev = {start: None}
    while queue:
        p = queue.popleft()
        for q in neighbors[p]:
            if q in cluster and q not in prev:
                prev[q] = p
                if q == end:
                    path = [q]
                    while path[-1] != start:
                        path.append(prev[path[-1]])
                    return path[::-1]
                queue.append(q)
    raise ValueError('Disconnected junction cluster')


def audit_base(args):
    """Compare the only material unseeded colour patch with the original northern map."""
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    folder = Path(__file__).resolve().parent
    registration = json.loads((folder/'register_r1/out/REGISTRATION.json').read_bytes())
    assert registration['source_sha256']==SIGNATURE
    assert registration['held_out_regions']['northern coasts and fjords']['p95_screen_px']<1
    source = args.root/SOURCE
    assert sha256(source.read_bytes()).hexdigest()==SIGNATURE
    with Image.open(source) as im:
        rgb = np.asarray(im.convert('RGB'))
    base_file = data/registration['reference']
    assert sha256(base_file.read_bytes()).hexdigest()==registration['reference_sha256']
    raw = rgb[24:48,663:678].astype('int16')
    r,g,b = np.moveaxis(raw,2,0)
    weak = (r>=115)&(g>=154)&(r-b>=40)&(g-b>=51)&(r-g>=-56)
    y,x = np.nonzero(weak)
    y += 24
    x += 663
    (sx,_,tx),(_,sy,ty) = registration['screenshot_center_to_native_center_xy']
    xx,yy = x*sx+tx,y*sy+ty
    pad = 20
    x0,y0 = int(xx.min())-pad,int(yy.min())-pad
    x1,y1 = int(xx.max())+pad+1,int(yy.max())+pad+1
    with Image.open(base_file) as base:
        crop = np.asarray(base.crop((x0,y0,x1,y1)).convert('RGB'),dtype=np.int16)
    target = rgb[y,x].astype(np.int16)
    best = np.full(len(y),1000)
    # The entire test stays within one source pixel about its fitted native position.
    for dy in np.arange(-12,13):
        for dx in np.arange(-12,13):
            if np.hypot(dx/sx,dy/sy)>1:
                continue
            samples = crop[np.rint(yy-y0).astype(int)+dy,np.rint(xx-x0).astype(int)+dx]
            best = np.minimum(best,np.abs(samples-target).max(axis=1))
    rgb_count = Counter(map(tuple,target.tolist()))
    # A pre-existing island tint should have the same colour on the unmarked drawing.
    result = dict(source_sha256=SIGNATURE,reference_sha256=registration['reference_sha256'],
                  native_xy_from_northern_fit=registration['screenshot_center_to_native_center_xy'],
                  crop_xyxy=[663,24,678,48],candidate_pixels=len(y),candidate_x_min_max=[int(x.min()),int(x.max())],
                  candidate_y_min_max=[int(y.min()),int(y.max())],candidate_peak_red=int(target[:,0].max()),
                  most_frequent_candidate_colours=[[list(rgb),n] for rgb,n in rgb_count.most_common(6)],
                  nearest_reference_colour_per_channel_error_p50_p95_max=np.percentile(best,[50,95,100]).tolist(),
                  reference_matches_within_3_channel_levels=int((best<=3).sum()),
                  reference_matches_within_10_channel_levels=int((best<=10).sum()),
                  interpretation='The local northern registration is independently validated. Every colour comparison searches at most one source-pixel radius on the unmarked drawing.')
    trace = json.loads((folder/'trace_r3/out/TRACE.json').read_bytes())
    mark = next(c for c in trace['components'] if c['id']=='ink-22')
    xy = [(x,row[0]) for row in mark['ink_rows_y_xstart_xstop'] for a,b in zip(row[1::2],row[2::2]) for x in range(a,b)]
    red,green,blue = np.moveaxis(rgb.astype(np.int16),2,0)
    bodies,_ = ndimage.label((blue-green>22)&(green-red>26)&(blue>145))
    touched = {}
    for x,y in xy:
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                body = int(bodies[y+dy,x+dx])
                if body:
                    touched.setdefault(body,[]).append((np.hypot(dx,dy),[x,y],[x+dx,y+dy]))
    result['small_mark_contacts'] = [dict(blue_component=k,distance_px=float(best[0]),mark_xy=best[1],
                                         water_xy=best[2]) for k,adjacent in sorted(touched.items()) if (best:=min(adjacent))]
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'INK_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


def component_graph(points, cid):
    cells = set(map(tuple,points.tolist()))
    graph = {p:sorted(neighbours(cells,p)) for p in cells}
    # Merge adjacent high-degree pixels belonging to a single pen junction.
    groups = [{p} for p,v in graph.items() if len(v)<2]
    forks = {p for p,v in graph.items() if len(v)>2}
    while forks:
        start = min(forks)
        forks.remove(start)
        group, stack = {start}, [start]
        while stack:
            adjoining = set(graph[stack.pop()]) & forks
            stack.extend(adjoining)
            forks.difference_update(adjoining)
            group.update(adjoining)
        groups.append(group)
    if not groups:
        groups = [{min(cells)}]
    groups.sort(key=min)
    representatives = []
    members = {}
    for i, group in enumerate(groups):
        centre = np.mean(list(group),axis=0)
        representatives.append(min(group,key=lambda p:(np.sum((centre-p)**2),p)))
        members.update({p:i for p in group})
    touched = set()
    edges = []
    degrees = Counter()
    def link(a,b):
        return tuple(sorted((a,b)))
    for i,group in enumerate(groups):
        for a in sorted(group):
            for b in graph[a]:
                if b in group or link(a,b) in touched:
                    continue
                path = subpath(graph,group,representatives[i],a) + [b]
                touched.add(link(a,b))
                p,q = a,b
                while q not in members:
                    qnext, = [v for v in graph[q] if v != p]
                    touched.add(link(q,qnext))
                    path.append(qnext)
                    p,q = q,qnext
                j = members[q]
                path.extend(subpath(graph,groups[j],q,representatives[j])[1:])
                degrees.update([i,j])
                edges.append(dict(id=f'{cid}-e{len(edges)+1:02d}',component_id=cid,
                                  from_node=f'{cid}-n{i+1:02d}',to_node=f'{cid}-n{j+1:02d}',
                                  xy=[[x,y] for y,x in path]))
    assert all(link(p,q) in touched or (p in members and members[p]==members.get(q))
               for p,adj in graph.items() for q in adj)
    nodes = [dict(id=f'{cid}-n{i+1:02d}',component_id=cid,xy=[x,y],degree=degrees[i],
                  kind={0:'isolated',1:'endpoint',2:'cycle_anchor'}.get(degrees[i],'junction'))
             for i,(y,x) in enumerate(representatives)]
    return nodes,edges


def run(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    path = args.root / SOURCE
    assert sha256(path.read_bytes()).hexdigest()==SIGNATURE
    with Image.open(path) as im:
        rgb = np.asarray(im.convert('RGB'))
    strong,ink = yellow(rgb)
    labels, count = ndimage.label(ink,FULL)
    skeleton = _v5_zhang_suen(ink)
    r,g,b = np.moveaxis(rgb.astype(np.int16),2,0)
    water = (b-g>22) & (g-r>26) & (b>145)
    water_labels,_ = ndimage.label(water)
    water_sizes = np.bincount(water_labels.ravel())
    water_distance, water_nearest = ndimage.distance_transform_edt(~water,return_indices=True)
    relief_ink = (np.maximum.reduce([r,g,b])-np.minimum.reduce([r,g,b])<=34) & (g<157)
    relief_distance = ndimage.distance_transform_edt(~relief_ink)
    nodes,edges,components = [],[],[]
    used = np.zeros_like(ink)
    for index,box in enumerate(ndimage.find_objects(labels),1):
        local = labels[box]==index
        sy,sx = box
        off = np.array([sy.start,sx.start])
        points = np.argwhere(skeleton[box] & local)+off
        unresolved = len(points)<2
        if not len(points):
            # Preserve the entire original ink footprint below, even when the
            # mark is too small to support separate endpoints or a direction.
            points = np.argwhere(local)[:1]+off
        cid = f'ink-{index:02d}'
        ns,es = component_graph(points,cid)
        for node in ns:
            x,y = node['xy']
            ny,nx = water_nearest[:,y,x]
            wid = int(water_labels[ny,nx])
            node['context'] = dict(nearest_blue_xy=[int(nx),int(ny)],
                blue_distance_px=round(float(water_distance[y,x]),3),blue_component=wid,
                blue_component_pixels=int(water_sizes[wid]),relief_ink_distance_px=round(float(relief_distance[y,x]),3))
            # List every body actually visible near a tip, including both
            # shores when a mark is narrower than a single skeleton segment.
            y0,x0 = max(0,y-8),max(0,x-8)
            local_water = water_labels[y0:y+9,x0:x+9]
            nearby = []
            for body in np.unique(local_water[local_water>0]):
                yx = np.argwhere(local_water==body) + [y0,x0]
                distances = np.linalg.norm(yx-[y,x],axis=1)
                k = np.argmin(distances)
                if distances[k]<=8:
                    near_y,near_x = yx[k]
                    nearby.append(dict(blue_component=int(body),blue_component_pixels=int(water_sizes[body]),
                                nearest_xy=[int(near_x),int(near_y)],distance_px=round(float(distances[k]),3)))
            node['context']['blue_bodies_within_8px'] = sorted(nearby,key=lambda row:row['distance_px'])
            used[y,x] = True
        for edge in es:
            xy = np.asarray(edge['xy'])
            used[xy[:,1],xy[:,0]] = True
        nodes.extend(ns)
        edges.extend(es)
        components.append(dict(id=cid,bbox_xyxy=[sx.start,sy.start,sx.stop,sy.stop],ink_pixels=int(local.sum()),
                               ink_rows_y_xstart_xstop=ink_rows(local,sy,sx),unresolved_point_mark=unresolved,
                               strong_pixels=int(np.count_nonzero(strong[box]&local)),node_count=len(ns),edge_count=len(es)))
    assert (ink[used]).all() and len(components)==count
    distance = ndimage.distance_transform_edt(~used)[ink]
    levels = Counter(map(tuple,rgb[strong].tolist()))
    # Count independently at four colour thresholds. Each sensitivity mask carries
    # its neighbours only where its own strong ink is present. Unmatched clusters
    # remain visible in the evidence, including isolated weak marks.
    sensitivity = []
    for red,green,redblue,greenblue,redgreen in [(115,154,40,51,-56),(122,158,43,56,-54),
                                                  (132,161,49,63,-49),(140,164,52,65,-46)]:
        mask = (r>=red) & (g>=green) & (r-b>=redblue) & (g-b>=greenblue) & (r-g>=redgreen)
        alternatives,n = ndimage.label(mask,FULL)
        seed_ids = np.unique(alternatives[strong])
        no_seed = np.setdiff1d(np.arange(1,n+1),seed_ids)
        unseeded_sizes = np.bincount(alternatives.ravel(),minlength=n+1)[no_seed]
        unseeded = []
        for label_id in no_seed[unseeded_sizes>=3]:
            ys,xs = np.nonzero(alternatives==label_id)
            unseeded.append(dict(bbox_xyxy=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],
                                 pixels=len(ys),strongest_red=int(r[ys,xs].max())))
        alternatives = np.where(np.isin(alternatives,seed_ids[seed_ids>0]),alternatives,0)
        # Which original components remain connected by the alternative?
        mapping = {}
        for k in np.unique(alternatives[alternatives>0]):
            original = sorted(set(labels[alternatives==k].tolist())-{0})
            if original:
                mapping[int(k)] = original
        sensitivity.append(dict(thresholds=[red,green,redblue,greenblue,redgreen],
                nonempty_components=len(mapping),ink_pixels=int(np.count_nonzero(alternatives)),
                merged_ink_ids=[v for v in mapping.values() if len(v)>1],
                missing_ink_ids=sorted(set(range(1,count+1))-{v for values in mapping.values() for v in values}),
                disconnected_unseeded_components=int(len(no_seed)),
                disconnected_unseeded_pixels=int(unseeded_sizes.sum()),unseeded_3px_or_larger=unseeded))
    report = dict(schema='lp-authored-mega-river-screen-graph-v1',source_path=SOURCE,source_sha256=SIGNATURE,
                source_size_wh=[rgb.shape[1],rgb.shape[0]],coordinate_convention='Integer x,y source pixel centres; edges are undirected.',
                context='Blue connected components and nearby low-saturation relief ink are image evidence. Blue components are not named geographic receivers.',
                components=components,nodes=nodes,edges=edges,
                audit=dict(component_count=count,node_count=len(nodes),edge_count=len(edges),
                    ink_pixels=int(ink.sum()),strong_pixels=int(strong.sum()),traced_pixel_centres=int(used.sum()),
                    ink_to_graph_distance_p95_px=float(np.percentile(distance,95)),ink_to_graph_distance_max_px=float(distance.max()),
                    colour_threshold_sensitivity=sensitivity,
                    most_common_strong_rgb=[[list(c),n] for c,n in levels.most_common(6)]))
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'TRACE.json').write_bytes((json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args = parser.parse_args()
    try:
        if args.out.parent.name.startswith('tint_'):
            audit_base(args)
        else:
            run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
