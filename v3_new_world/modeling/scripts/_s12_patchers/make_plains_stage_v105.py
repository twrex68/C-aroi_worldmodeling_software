"""Extend F104's existing branch compositor with whole-tributary substitution.
REUSE CHECK: F43 compose_earth_branch_units, source-gradient field preparation,
F70 whole-context ownership and S27 source inventories. Same producer/fit line;
default path unchanged. No erosion, warp, amplitude gain or competing generator.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];text=(p/'l3_plains_stage_v104.py').read_text(encoding='utf-8')
start=text.index('def compose_earth_branch_units(');end=text.index('\ndef prepare_earth_target_neighbourhoods(',start);part=text[start:end]
def ch(a,b):
 global part
 assert part.count(a)==1,(a,part.count(a));part=part.replace(a,b)
ch('junction_metric="point_stencil"):', 'junction_metric="point_stencil", branch_replacement=False, context_collar_cells=48):')
ch("    if junction_metric not in", """    if type(branch_replacement) is not bool or type(context_collar_cells) is not int or context_collar_cells<1:raise ValueError('Branch replacement/context contract')
    if branch_replacement and any('eligible' not in b or 'routing_height_m' not in b for b in banks):raise ValueError('Replacement requires explicit source eligibility and routing-only geometry')
    # ALL subclasses retain 6-12 fine GIS/image references and before/after
    # morphology/no-copy proofs. Replacing a complete source tributary changes
    # composition, never authored target features or preserved pilot heights.
    if junction_metric not in""")
ch("    rng=SS.rng(SEED,'earth-branch-composition',feature_key);order=rng.permutation(len(banks))", """    rng=SS.rng(SEED,'earth-branch-composition',feature_key);order=rng.permutation(len(banks))
    if branch_replacement:order=sorted(range(len(banks)),key=lambda i:(-max(f['area_km2'] for f in banks[i]['features']),i))""")
ch("    for bi in order:", "    replacement_history=[]\n    for bi in order:")
ch("        ranked=sorted(bank['features']", """        parent_cache=None;occupied_origin=None;occupied_grid=None
        if branch_replacement and units:
            occupied_points=np.array(list(occupied),dtype=int);occupied_origin=occupied_points.min(axis=0);occupied_shape=occupied_points.max(axis=0)-occupied_origin+1
            if int(np.prod(occupied_shape))>64_000_000:raise ValueError('Branch layout exceeds approved frame capacity')
            occupied_grid=np.zeros(tuple(occupied_shape),bool);local=occupied_points-occupied_origin;occupied_grid[local[:,0],local[:,1]]=True
        ranked=sorted(bank['features']""")
ch("                candidates=[];parents=[]", """                if branch_replacement:
                    low=all_points.min(axis=0)-context_collar_cells;high=all_points.max(axis=0)+context_collar_cells+1
                    if np.any(low<0) or np.any(high>np.array(z.shape)) or not bank['eligible'][low[0]:high[0],low[1]:high[1]].all():break
                candidates=[];parents=[]""")
ch("                    for src,q in zip(source,known['coordinates_yx']):", """                    if branch_replacement:
                        # Reuse the largest-two-arm confluence criterion, with
                        # explicit removal of one COMPLETE upstream arm. Raw
                        # GIS heights stay intact; routing heights order nodes.
                        active=set(map(int,source));mass={i:1 for i in active};arms={i:[] for i in active}
                        heights=pbank['routing_height_m'].ravel()
                        for src in sorted(active,key=lambda i:(-heights[i],i)):
                            dest=int(pr[src])
                            if dest in active:mass[dest]+=mass[src];arms[dest].append(src)
                        junctions_ranked=[i for i in active if len(arms[i])>=2]
                        if not junctions_ranked:continue
                        anchor=max(junctions_ranked,key=lambda i:(sorted((mass[a] for a in arms[i]),reverse=True)[1],-i))
                        where={int(i):q for i,q in zip(source,known['coordinates_yx'])};pw=pbank['height_m'].shape[1]
                        for arm in sorted(arms[anchor],key=lambda i:(-mass[i],i)):
                            removed=set();stack=[arm]
                            while stack:
                                node=stack.pop();removed.add(node);ny,nx=divmod(node,pw)
                                for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
                                    cy,cx=ny+dy,nx+dx
                                    if 0<=cy<pbank['height_m'].shape[0] and 0<=cx<pw:
                                        child=cy*pw+cx
                                        if child in active and int(pr[child])==node:stack.append(child)
                            removed_coords={tuple(where[i]) for i in removed}
                            if any(tuple(j['receiver']) in removed_coords for j in junctions):continue
                            parent=dict(unit);parent.update(attachment_yx_global=where[anchor].tolist(),attachment_source_index=int(anchor),attachment_height_m=float(pbank['height_m'].ravel()[anchor]+unit['datum_shift_m']),replacement_source_indices=sorted(removed),replacement_coordinates=removed_coords)
                            parents.append(parent)
                        continue
                    for src,q in zip(source,known['coordinates_yx']):""")
ch("                for unit,known in zip(units,unit_nodes):", "                for unit,known in ([] if branch_replacement and parent_cache is not None else zip(units,unit_nodes)):")
ch("                if not units:parents=[None]", """                if branch_replacement:
                    if parent_cache is None:
                        for parent in parents:
                            remaining=occupied_grid.copy();coords=np.array(list(parent['replacement_coordinates']),int)-occupied_origin;remaining[coords[:,0],coords[:,1]]=False;parent['remaining_occupied_mask']=remaining
                        parent_cache=parents
                    else:parents=parent_cache
                if not units:parents=[None]""")
ch("                        if any(tuple(q) in occupied for q in moved):rejected+=1;continue", """                        removable=parent.get('replacement_coordinates',set()) if parent is not None else set()
                        if branch_replacement and parent is not None:
                            local=moved-occupied_origin;inside=np.all(local>=0,axis=1)&np.all(local<np.array(occupied_grid.shape),axis=1);loc=local[inside]
                            conflict=parent['remaining_occupied_mask'][loc[:,0],loc[:,1]].any()
                        else:conflict=any(tuple(q) in occupied for q in moved)
                        if conflict:rejected+=1;continue""")
ch("                                    for delta in ((-1,0),(0,-1),(0,1),(1,0)):","""                                    if removable:
                                        keep=np.array([tuple(q) not in removable for q in pq]);pq=pq[keep];psi=psi[keep];py,px=np.divmod(psi,pz.shape[1])
                                    for delta in ((-1,0),(0,-1),(0,1),(1,0)):""")
ch("candidates.append((cost,quarter,-1 if parent is None else parent['unit_id'],rotation,shift,moved,offset,target,-1 if parent is None else parent['attachment_source_index']))", "candidates.append((cost,quarter,-1 if parent is None else parent['unit_id'],rotation,shift,moved,offset,target,-1 if parent is None else parent['attachment_source_index'],parent))")
ch("cost,quarter,parent_id,rotation,shift,moved,offset,target,parent_source_index=chosen;uid=len(units)+1", """cost,quarter,parent_id,rotation,shift,moved,offset,target,parent_source_index,parent=chosen;uid=len(units)+1
        if branch_replacement and parent is not None:
            removed=parent['replacement_source_indices'];removed_coords=parent['replacement_coordinates'];known=unit_nodes[parent_id-1]
            keep=~np.isin(known['source_indices'],removed);known['source_indices']=known['source_indices'][keep];known['coordinates_yx']=known['coordinates_yx'][keep]
            for q in removed_coords:del occupied[q]
            replacement_history.append(dict(parent_unit=parent_id,new_unit=uid,receiving_source_index=parent_source_index,removed_source_indices=removed,removed_cells=len(removed)))""")
ch("    return dict(coordinates_yx=points", """    extra=dict(branch_replacement_history=replacement_history,source_units_are_recomposed=True,context_collar_cells=context_collar_cells) if branch_replacement else {}
    return dict(coordinates_yx=points""")
ch("status='CONNECTED_BRANCH_SEED_NOT_TERRAIN_ADMISSION',units=units", "status='CONNECTED_BRANCH_SEED_NOT_TERRAIN_ADMISSION',**extra,units=units")
text=text[:start]+part+text[end:]
start=text.index('def prepare_earth_branch_field(');end=text.index('\n@_earth_njit',start);part=text[start:end]
ch('def prepare_earth_branch_field(banks, graph, composition):','def prepare_earth_branch_field(banks, graph, composition, *, context_collar_cells=None):')
ch("    units=composition['units'];points=np.asarray(graph['coordinates_yx']);corners=[]", """    units=composition['units'];points=np.asarray(graph['coordinates_yx']);corners=[];bounds={}
    if context_collar_cells is not None and (type(context_collar_cells) is not int or context_collar_cells<1):raise ValueError('Source context collar')""")
ch("        c=np.array([[1,1],[1,w-2],[h-2,w-2],[h-2,1]])@np.asarray(unit['rotation']).T+unit['shift_yx'];corners.extend(c)","""        a,b,c,d=0,h,0,w
        if context_collar_cells is not None:
            coords=points[np.asarray(graph['unit_ids'])==unit['unit_id']];source=(coords-np.asarray(unit['shift_yx']))@np.asarray(unit['rotation']);low=source.min(axis=0)-context_collar_cells;high=source.max(axis=0)+context_collar_cells+1;a,c=map(int,low);b,d=map(int,high)
            if min(a,c)<0 or b>h or d>w or not banks[unit['bank_index']]['eligible'][a:b,c:d].all():raise ValueError('Incomplete approved whole-landform context')
        bounds[unit['unit_id']]=(a,b,c,d)
        corner=np.array([[a+1,c+1],[a+1,d-2],[b-2,d-2],[b-2,c+1]])@np.asarray(unit['rotation']).T+unit['shift_yx'];corners.extend(corner)""")
ch("        support=(sy>=1)&(sx>=1)&(sy<z.shape[0]-1)&(sx<z.shape[1]-1)","        a,b,c,d=bounds[uid];support=(sy>=a+1)&(sx>=c+1)&(sy<b-1)&(sx<d-1)")
ch('    yy,xx=np.indices(shape);target=',"    if context_collar_cells is not None and int(np.prod(shape))>64_000_000:raise ValueError('Branch context frame exceeds approved capacity')\n    yy,xx=np.indices(shape);target=")
text=text[:start]+part+text[end:]
ast.parse(text);target=p/'l3_plains_stage_v105.py';assert not target.exists();target.write_text(text,encoding='utf-8');print(target)
