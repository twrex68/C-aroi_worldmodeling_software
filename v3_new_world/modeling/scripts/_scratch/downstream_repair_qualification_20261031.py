"""Read-only qualification using installed seam and source-route repairs.
REUSE CHECK: saved route trace/final hydrology supply failures; reuse seam
edge-fill/receiver support and source v16 exact operation dependency stencil.
No output terrain or parallel producer. Complete-sheet route support required.
"""
import ast,json,sys,time,os,hashlib,gc
from pathlib import Path
import numpy as np
import l3_seam_grade_v13 as P
import l3_seam_grade_v15 as N
import l3_source_support_v16 as S
import l3_mountain_lem_v62 as D
import cearoi_s12_sheet_geom_v1 as SG
t=time.perf_counter();root=Path(__file__).resolve().parents[4];cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'));out=Path(sys.argv[2]);assert not out.exists()
rows=cfg['stages'];row=lambda name:next(r for r in rows if r['stage']==name)
field=Path(rows[0]['command'][rows[0]['command'].index('--field')+1])/'lp_uplift_field.npz'
zi=np.load(row('seam')['before'],mmap_mode='r');zo=np.load(row('seam')['height_output'],mmap_mode='r');geo=SG.sheet_geom('lp',*zi.shape)
with np.load(field) as f:wet=f['source_selected_water']|np.isin(f['source_cls'],(0,1,2,3))|(f['source_lake_id']>0);held=f['protect']|f['outlets']|f['source_fixed_bank']|f['source_valley_active']|f['source_water_island'];minimum=f['source_minimum_land_height_m']
seam=[]
for pad in (48,96,128):
 a,b,c,d=3714-pad,3691-pad,3786+pad,3785+pad;ss=np.s_[a:c,b:d];before=np.array(zi[ss]);after=np.array(zo[ss]);original=after.copy()
 seeds=wet[ss].copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True;frozen=held[ss]|(before==after);dy,dx=geo.step_at(3754,3724)
 # Null repair kernel comparison uses identical actual crop/bounds.
 x=after.copy();y=after.copy();args=(before,after!=before,wet[ss],frozen,np.maximum(before,after),dy,dx)
 r1=P.repair_drainage(x,*args,minimum=minimum[ss],input_descent=True);r2=N.repair_drainage(y,*args,minimum=minimum[ss],input_descent=True)
 assert np.array_equal(x,y) and r1==r2
 passes=[]
 for k in range(1,9):
  after,r=N.restore_raised_spills(before,after,seeds,frozen,dy,dx,k);passes.append(r)
  if not r['raised_spill_cells']:break
 print(json.dumps(dict(pad=pad,passes=passes,held_exact=bool(np.array_equal(after[frozen],original[frozen])),minimum_bad=int(np.count_nonzero(after<minimum[ss])))),flush=True)
 assert not passes[-1]['raised_spill_cells'] and np.array_equal(after[frozen],original[frozen]) and not np.any(after<minimum[ss])
 dep=D._fill_from_edge(after.astype(float),np.ones(after.shape,bool))-after
 inp=D._fill_from_edge(before.astype(float),np.ones(before.shape,bool))-before
 p=(3734-a,3768-b);accepted=(3754-a,3724-b)
 assert dep[p]<=inp[p]+.01 and dep[accepted]<.01
 seam.append(dict(pad=pad,passes=passes,changed_cells=int(np.count_nonzero(after!=original)),prior_closure_m=float(inp[p]),corrected_closure_m=float(dep[p]),accepted_outlet_closure_m=float(dep[accepted]),null_kernel_exact=True,held_exact=True))
del zi,zo,wet,held,minimum;gc.collect()
frow=row('stageF');before=np.load(frow['before'],mmap_mode='r');proposal=np.load(frow['height_output'],mmap_mode='r')
with np.load(field) as f:
 native=S.native_downstream_field(f,np.s_[:,:],before)
 S.bind_native_routes(native,f,np.s_[:,:],before,'lp')
 sources=f['source_valley_active']|f['outlets']
support=native['route_support'];reference=native['route_report'];negative=int(np.count_nonzero(proposal[support]!=before[support]));assert negative>0
# Simulate an arbitrary proposed operation restricted to the declared writable
# domain, not a production end-of-stage repair; production must bind before work.
trial=np.array(before);writable=~support;trial[writable]=proposal[writable]
geom=geo.geom_grid(np.arange(before.shape[0]),np.arange(before.shape[1]));_,check=S.source_route_support(trial,native['water'],sources,geom)
expected={r['source_index']:r['terminal_index'] for r in reference['routes']};actual={r['source_index']:r['terminal_index'] for r in check['routes']}
assert all(actual.get(k)==v for k,v in expected.items()) and np.array_equal(trial[support],before[support])
route=dict(connected_sources=len(expected),dependency_cells=int(support.sum()),negative_failed_F_changed_dependency_cells=negative,bounded_proposal_exact_terminals=True,report=reference)
for module,parent in [(S,'l3_source_support_v15.py')]:
 old=ast.parse((Path(module.__file__).parent/parent).read_text(encoding='utf8'));new=ast.parse(Path(module.__file__).read_text(encoding='utf8'))
 funcs=lambda tr:{n.name:ast.dump(n,include_attributes=False) for n in tr.body if isinstance(n,ast.FunctionDef)}
 o,n=funcs(old),funcs(new);assert all(n[k]==v for k,v in o.items())
out.mkdir();result=dict(passed=True,seam=seam,route=route,seconds=time.perf_counter()-t,code={Path(m.__file__).name:hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in (P,N,S)},limitation='In-memory real-input qualification; full producers, join gates and saved readback still required.')
with (out/'READBACK.json').open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps({**result,'route':{k:v for k,v in route.items() if k!='report'}}))
