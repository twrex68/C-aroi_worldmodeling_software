"""Bounded whole-tributary recomposition through the existing F43/F104 line.
REUSE CHECK: F43 contact-profile compositor and source-gradient field; F105
adds explicit parent-tributary replacement, retaining original GIS gradients.
The original 75m fixture is ONLY a default-path regression; new inputs are25m.
No target terrain, erosion, source filling, scaling or final novelty claim.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,runpy,ast
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts';out=ev/'source_branch_replacement_20261106_r2';work=ev/'_w_sbr_20261106_r2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,arrays):
 p=out/name
 with p.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 with np.load(p) as f:
  for k,v in arrays.items():assert np.array_equal(f[k],v,equal_nan=True)
 return sha(p)
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 import l3_plains_stage_v104 as old
 assert (s/'l3_plains_stage_v105.py').is_file()
 import l3_plains_stage_v105 as F
 start=time.monotonic();oldpath=ev/'branch_profile_20261101/composition';oldmeta=read(oldpath/'SOURCE_BINDINGS.json');assert sha(oldmeta['source_path'])==oldmeta['source_sha256'];assert sha(oldpath/'source_bindings.npz')==oldmeta['payload_sha256'];banks=[]
 with np.load(oldmeta['source_path']) as heights,np.load(oldpath/'source_bindings.npz') as binding:
  for ref in oldmeta['references']:
   ident=ref['id'];banks.append(dict(id=ident,height_m=heights[ref['source_key']],labels=binding[ident+'_labels'],receivers=binding[ident+'_receivers'],step_m=75.,features=ref['inventory']['features']))
 graph,comp=F.compose_earth_branch_units(banks,'rolling_dendritic:connected_source_proof:20261101',junction_metric='contact_profile')
 prior=read(oldpath/'COMPOSITION.json');oldgraph,oldcomp=old.compose_earth_branch_units(banks,'rolling_dendritic:connected_source_proof:20261101',junction_metric='contact_profile');save('NULL_DIAGNOSIS.json',dict(historical_differing_keys=[k for k in comp if comp[k]!=prior[k]],default_differing_keys=[k for k in comp if comp[k]!=oldcomp[k]],current_default=comp,prior_default=oldcomp));assert comp==oldcomp and all(np.array_equal(graph[k],oldgraph[k]) for k in graph)
 with np.load(oldpath/'branch_graph.npz') as p:assert all(np.array_equal(graph[k],p[k]) for k in p.files)
 aa,qa=old.prepare_earth_branch_field(banks,graph,comp);bb,qb=F.prepare_earth_branch_field(banks,graph,comp);assert qa==qb and all(np.array_equal(aa[k],bb[k],equal_nan=True) for k in aa);del aa,bb
 func=lambda m:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(Path(m.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
 a,b=func(old),func(F);assert all(a[k]==b[k] for k in a if k not in ('compose_earth_branch_units','prepare_earth_branch_field'))
 save('NULL.json',dict(status='PASS',old_composition_graph_exact=True,old_field_arrays_receipts_exact=True,unchanged_functions=len(a)-2,producer_sha256=sha(F.__file__)));print('null passed',time.monotonic()-start,flush=True)
 banks=[];references=read(ev/'source_route_inventory_20261106/READBACK.json')['references'];inputs=[]
 for ref in references:
  assert sha(ref['report'])==ref['report_sha256'];r=read(ref['report']);inv=read(r['original_inventory']);assert sha(inv['grid'])==inv['grid_sha256'] and sha(r['routing_payload'])==r['routing_payload_sha256']
  with np.load(inv['grid']) as f:z=f['height_m']
  with np.load(inv['binding']) as f:eligible=f['eligible']
  with np.load(r['routing_payload']) as f:labels=f['labels'];receivers=f['receivers'];routing=f['routing_height_m']
  permitted={x['label'] for x in r['whole_contexts']};features=[f for f in r['features']['features'] if f['label'] in permitted];assert features
  banks.append(dict(id=ref['id'],height_m=z,eligible=eligible,labels=labels,receivers=receivers,routing_height_m=routing,step_m=25.,features=features));inputs.append(dict(id=ref['id'],grid=inv['grid'],grid_sha256=inv['grid_sha256'],routing=r['routing_payload'],routing_sha256=r['routing_payload_sha256'],binding=inv['binding'],binding_sha256=inv['binding_sha256']))
 save('INPUTS.json',dict(references=inputs,original_heights_used=True,routing_surface_is_not_terrain=True))
 def observe(event):save('unit_%02d.json'%event['completed_units'],event);print('unit',event['completed_units'],'evaluated',event['evaluated_layouts'],time.monotonic()-start,flush=True)
 graph,comp=F.compose_earth_branch_units(banks,'rolling_dendritic:whole_tributary_replacement:20261106',junction_metric='contact_profile',branch_replacement=True,context_collar_cells=48,observer=observe)
 graph_sha=pack('branch_graph.npz',graph);save('COMPOSITION.json',dict(**comp,payload_sha256=graph_sha))
 # Independent graph closure and no duplicated physical source cell per bank.
 coords=graph['coordinates_yx'];assert len(set(map(tuple,coords)))==len(coords);r=graph['receivers'];ends=np.arange(len(r));ends[r>=0]=r[r>=0]
 for _ in range(len(r).bit_length()+1):ends=ends[ends]
 assert (ends==comp['terminal_index']).all();rows=[]
 for unit in comp['units']:
  take=graph['unit_ids']==unit['unit_id'];src=graph['source_indices'][take];bank=banks[unit['bank_index']];assert len(np.unique(src))==len(src) and bank['eligible'].ravel()[src].all();yy,xx=np.divmod(src,bank['height_m'].shape[1]);assert np.array_equal(np.column_stack((yy,xx))@np.array(unit['rotation']).T+unit['shift_yx'],coords[take]);rows.append(dict(id=bank['id'],original_branch_cells=unit['complete_branch_cells'],retained_source_cells=len(src),original_branch_area_km2=unit['source_area_km2']))
 field,freport=F.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48);field_sha=pack('source_field.npz',field)
 save('READBACK.json',dict(status='RECOMPOSED_SOURCE_FIELD_NOT_TERRAIN_OR_NOVELTY_ADMISSION',references=rows,graph_sha256=graph_sha,field_sha256=field_sha,field=freport,parent_branch_replacements=len(comp['branch_replacement_history']),source_cells_not_repeated=True,all_nodes_reach_compound_terminal=True,original_heights_used=True,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Original source depressions remain in gradient targets; routing-only fill is not terrain.','Whole-context survival, natural joins, constrained drainage and actual repetition still require saved-array qualification.','This is a source-method fixture, not authored Cëaroi placement or final terrain.']))
 print('source recomposition saved',time.monotonic()-start,flush=True)

