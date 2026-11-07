"""Qualify source branch contacts over their full shared boundary.
REUSE CHECK: F42 complete branch compositor and source coordinate identities.
The point-stencil choice ignores simultaneous contacts elsewhere on a branch.
Retain its default; opt in to the measured full source contact profile.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v42.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='af590726e3f64bb7a5335abc2392d27c24a713be08daf26310f3d941a6b81521'
body=raw.decode();body=body.replace('def compose_earth_branch_units(banks, feature_key, *, root_height_m=100., observer=None):','def compose_earth_branch_units(banks, feature_key, *, root_height_m=100., observer=None, junction_metric="point_stencil"):')
anchor="    if not 6<=len(banks)<=12 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Distinct 6-12 references required')"
assert body.count(anchor)==1;body=body.replace(anchor,"    if junction_metric not in ('point_stencil','contact_profile'):raise ValueError('Unknown branch junction metric')\n"+anchor)
anchor='                            cost=float(np.mean((a-b)**2))'
addition=r'''
                            if junction_metric=='contact_profile':
                                # Compare every actual shared cardinal contact,
                                # using both source one-sided differences. The
                                # residual is the joined-gradient objective at
                                # the datum-aligned source seed, in metres.
                                child=np.zeros(z.shape,bool);child[points[:,0],points[:,1]]=True;residuals=[]
                                for prior,known in zip(units,unit_nodes):
                                    pz=banks[prior['bank_index']]['height_m'];pr=np.asarray(prior['rotation']);pq=known['coordinates_yx'];psi=known['source_indices'];py,px=np.divmod(psi,pz.shape[1])
                                    for delta in ((-1,0),(0,-1),(0,1),(1,0)):
                                        cp=(pq+delta-shift)@rotation;cy,cx=cp[:,0],cp[:,1]
                                        inside=(cy>=1)&(cx>=1)&(cy<z.shape[0]-1)&(cx<z.shape[1]-1);take=np.flatnonzero(inside)
                                        take=take[child[cy[take],cx[take]]]
                                        if not len(take):continue
                                        qdy,qdx=np.asarray(delta)@rotation;pdy,pdx=np.asarray(delta)@pr
                                        child_p=z[cy[take],cx[take]]+offset;child_q=z[cy[take]-qdy,cx[take]-qdx]+offset
                                        parent_q=pz[py[take],px[take]]+prior['datum_shift_m'];parent_p=pz[py[take]+pdy,px[take]+pdx]+prior['datum_shift_m']
                                        residuals.extend((.5*(parent_p+parent_q-child_p-child_q)).tolist())
                                if residuals:cost=float(np.mean(np.square(residuals)))
'''
assert body.count(anchor)==1;body=body.replace(anchor,anchor+addition)
anchor="junction_stencil_mean_square_m2=cost)";assert body.count(anchor)==1
body=body.replace(anchor,"junction_stencil_mean_square_m2=cost)\n        if junction_metric!='point_stencil':record['junction_metric']=junction_metric;record['junction_contact_mean_square_m2']=record.pop('junction_stencil_mean_square_m2')")
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)};after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='compose_earth_branch_units')
p=here/'l3_plains_stage_v43.py';data=body.encode()
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
