"""Retain source receiving courses when direct complete-branch grafts overlap.
REUSE CHECK: F40 complete branch composer; source S19 raw receivers; same
sampling, graph witnesses and gradient objective. No invented joining channel.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v40.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='a730a558dd64db305ac69f1623a693de5c7b0547923967ebf5ab40a0f943546b'
body=raw.decode().replace('def compose_earth_branch_units(banks, feature_key, *, root_height_m=100.):','def compose_earth_branch_units(banks, feature_key, *, root_height_m=100., observer=None):')
start=body.index('        for feature in ranked:',body.index('def compose_earth_branch_units'))
end=body.index('        if chosen is None:',start)
body=body[:start]+r'''        for feature in ranked:
            yy,xx=np.nonzero(labels==feature['label']);branch_points=np.column_stack((yy,xx));outlet=np.asarray(feature['outlet_yx']);receiving=np.asarray(feature['receiver_yx'])
            rr=recv[yy,xx]
            if len(branch_points)!=feature['cells'] or np.any(rr<0) or labels[tuple(outlet)]!=feature['label']:
                raise ValueError('Source feature identity mismatch')
            outside=labels.ravel()[rr]!=feature['label']
            if outside.sum()!=1 or not np.array_equal(branch_points[outside][0],outlet):raise ValueError('Source feature has another cut')
            stem=[];seen=set()
            while True:
                points=np.vstack((branch_points,np.asarray(stem).reshape(-1,2))).astype(int)
                all_points=np.vstack((points,receiving))
                # The full branch and downstream source course retain four
                # source samples of context for derivative/held-frame support.
                if np.any(all_points<4) or np.any(all_points>=np.array(z.shape)-4):break
                candidates=[];parents=units if units else [None]
                for quarter,rotation in enumerate(rotations):
                    for parent in parents:
                        evaluated+=1
                        target=np.asarray(parent['outlet_yx_global']) if parent is not None else np.array([0,0])
                        shift=target-receiving@rotation.T;moved=points@rotation.T+shift
                        if any(tuple(q) in occupied for q in moved):rejected+=1;continue
                        offset=(parent['outlet_height_m'] if parent is not None else root_height_m)-float(z[tuple(receiving)])
                        if parent is None:cost=0.
                        else:
                            pbank=banks[parent['bank_index']];pz=pbank['height_m'];pr=np.asarray(parent['rotation']);ps=np.asarray(parent['shift_yx'])
                            target_stencil=target+stencil;pi=(target_stencil-ps)@pr;ci=(target_stencil-shift)@rotation
                            if np.any(pi<0) or np.any(pi>=np.array(pz.shape)) or np.any(ci<0) or np.any(ci>=np.array(z.shape)):continue
                            a=pz[pi[:,0],pi[:,1]]+parent['datum_shift_m'];b=z[ci[:,0],ci[:,1]]+offset
                            cost=float(np.mean((a-b)**2))
                        candidates.append((cost,quarter,-1 if parent is None else parent['unit_id'],rotation,shift,moved,offset,target))
                if candidates:
                    chosen=min(candidates,key=lambda c:c[:3]);break
                current=int(receiving[0]*z.shape[1]+receiving[1]);next_node=int(recv.ravel()[current])
                if current in seen or next_node<0:break
                seen.add(current);stem.append(receiving.copy());receiving=np.array(divmod(next_node,z.shape[1]));outlet=stem[-1]
            if chosen is not None:break
''' +body[end:]
body=body.replace('        source_indices=yy*z.shape[1]+xx;outlet_global=outlet@rotation.T+shift','        source_indices=points[:,0]*z.shape[1]+points[:,1];outlet_global=outlet@rotation.T+shift')
body=body.replace("            source_cells=len(points),source_area_km2=", "            source_cells=len(points),complete_branch_cells=int(feature['cells']),receiving_stem_indices=[int(p[0]*z.shape[1]+p[1]) for p in stem],source_area_km2=")
anchor="        junctions.append(dict(unit_id=uid,parent_unit=parent_id,source=outlet_global.tolist(),receiver=target.tolist()))"
body=body.replace(anchor,anchor+"\n        if observer:observer(dict(completed_units=len(units),units=units.copy(),evaluated_layouts=evaluated,rejected_overlaps=rejected))")
body=body.replace("selection='Largest geometrically feasible complete source tree; minimum 3x3 receiving-context squared height mismatch; deterministic ties.'", "selection='Largest compatible complete source tree; shortest feasible original-source receiving course; minimum 3x3 receiving-context squared height mismatch; deterministic ties.'")
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='compose_earth_branch_units')
data=('# REUSE CHECK v41: explicit source receiving courses; see patcher.\n'+body).encode();p=here/'l3_plains_stage_v41.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
check=(here/'_scratch/earth_branch_composition_check_20261101.py').read_text().replace('import l3_plains_stage_v40 as F','import l3_plains_stage_v41 as F').replace("out=ev/'branch_composition_20261101'","out=ev/'branch_composition_20261101_v2'")
old="graph,composition=F.compose_earth_branch_units(banks,'rolling_dendritic:connected_source_proof:20261101')"
new="""progress={}
try:
 graph,composition=F.compose_earth_branch_units(banks,'rolling_dendritic:connected_source_proof:20261101',observer=lambda event:progress.update(event))
except Exception as exc:
 save('FAILURE.json',dict(error=repr(exc),progress=progress,producer_sha256=sha(F.__file__)));raise"""
assert old in check;check=check.replace(old,new)
check=check.replace("np.flatnonzero(bank['labels'].ravel()==unit['source_label']))", "np.sort(np.r_[np.flatnonzero(bank['labels'].ravel()==unit['source_label']),unit['receiving_stem_indices']]))")
cp=here/'_scratch/earth_branch_composition_check_20261101_v2.py'
if cp.exists():assert cp.read_text()==check
else:cp.write_text(check,encoding='utf-8')
print(p.name,hashlib.sha256(data).hexdigest())
