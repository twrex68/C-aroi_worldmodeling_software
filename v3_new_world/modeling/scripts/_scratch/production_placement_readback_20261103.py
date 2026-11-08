"""Independent saved placement readback, raw routing and repetition evidence.
Existing I14/E7/RD2 line; no filling, carving, bank-mask adoption or terrain pass.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,runpy,subprocess,itertools
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_placement_readback_20261103';work=ev/'_w_ppr_20261103'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def fail(kind,value,tb):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(kind,value,tb,file=f)
sys.excepthook=fail
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy import ndimage
 from numba import njit
 import cearoi_s12_sheet_geom_v3 as G
 import cearoi_erosion_v7 as E
 import l3_drainage_integrity_v14 as I
 src=ev/'production_holistic_seed_20261103_r2';r=read(src/'READBACK.json');ctx=read(src/'CONTEXT.json')
 for name,key in (('seed.npz','seed_sha256'),('unbound_seed.npz','unbound_seed_sha256'),('source_context.npz','context_sha256'),('comparison_samples.npz','comparison_sha256')):assert sha(src/name)==r[key]
 assert sha(r['support_path'])==r['support_sha256']
 manifest=read(src/'SAMPLE_MANIFEST.json');assert manifest['inputs_sha256']==sha(src/'INPUTS.json')
 assert len(manifest['samples'])==len(ctx['placements'])
 for row in manifest['samples']:
  path=src/row['path'];assert sha(path)==row['sha256']
  with np.load(path) as d:
   p=ctx['placements'][row['unit_id']-1];record=json.loads(str(d['record_json']));sample=d['sampled_m']
   assert all(record[k]==p[k] for k in p) and 'rng_state_after_selection' in record
   y0,y1,x0,x1=p['bbox_yxyx'];assert sample.shape==(y1-y0+2,x1-x0+2) and np.isfinite(sample).all()
 print('all durable sample identities/readbacks passed',flush=True)
 with np.load(src/'seed.npz') as d:z=d['seed_m'];analysis=d['analysis'];mutable=d['mutable']
 with np.load(src/'unbound_seed.npz') as d:raw=d['seed_m']
 offset=r['datum_alignment']['offset_m'];translation_error=0.
 for a in range(0,z.shape[0],64):translation_error=max(translation_error,float(np.max(abs((z[a:a+64]-raw[a:a+64])-offset))))
 assert translation_error<1e-9;del raw
 ay,ax=r['datum_alignment']['anchor_yx'];assert z[ay,ax]==r['datum_alignment']['anchor_height_m']
 with np.load(r['support_path']) as d:
  assert np.array_equal(analysis,d['native_basin_locator']) and d['valid'].all() and not d['authored_protected'].any() and not d['water'].any()
  floor=d['minimum_m']
 assert z.size<=64000000 and np.isfinite(z).all();below=int(np.sum(z<floor));del floor
 h,w=z.shape;g=G.sheet_geom('lp',frame=r['frame']);seed=np.zeros(z.shape,bool)
 provider=lambda a,b,c,d:g.geom_grid(np.arange(a,b),np.arange(c,d))
 arrays={}
 for key,dtype in (('d8','int32'),('r1','int32'),('r2','int32'),('w1','float64'),('w2','float64'),('area','float64'),('acc','float64')):
  arrays[key]=np.lib.format.open_memmap(out/(key+'.npy'),mode='w+',dtype=dtype,shape=z.shape)
 started=time.perf_counter();blocks=0
 for box,d8,dinf in I.iter_raw_route_blocks(z,seed,provider,(384,640)):
  a,b,c,d=box;sl=np.s_[a:b,c:d];arrays['d8'][sl]=d8
  for key,value in zip(('r1','r2','w1','w2'),dinf[:4]):arrays[key][sl]=value
  arrays['area'][sl]=provider(a,b,c,d)['area_km2'];blocks+=1
  has=(dinf[0]>=0)|(dinf[1]>=0)
  assert np.allclose((dinf[2]+dinf[3])[has],1.,rtol=0,atol=1e-12)
  for rec,weight in zip(dinf[:2],dinf[2:4]):
   active=(rec>=0)&(weight>0);assert np.all(z[sl][active]>z.ravel()[rec[active]])
 graph_seconds=time.perf_counter()-started
 for value in arrays.values():value.flush()
 del value;arrays.clear()
 for key in ('d8','r1','r2','w1','w2','area','acc'):
  with (out/(key+'.npy')).open('r+b') as f:f.flush();os.fsync(f.fileno())
  arrays[key]=np.load(out/(key+'.npy'),mmap_mode='r+' if key=='acc' else 'r')
 order=np.argsort(z.ravel(),kind='stable');acc=arrays['acc'].ravel();acc[:]=0
 kernel=njit(cache=False)(E.accumulate_area_dinf.py_func);kernel(order,*[arrays[k].ravel() for k in ('r1','r2','w1','w2','area')],acc);arrays['acc'].flush()
 terminal=(arrays['r1']<0)&(arrays['r2']<0);edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
 total=float(arrays['area'].sum());terminal_total=float(acc[terminal.ravel()].sum());assert np.isclose(total,terminal_total,rtol=1e-11)
 @njit(cache=False)
 def upstream(order,r1,r2,w1,w2,obligation):
  result=obligation.copy()
  for p in order:
   a,b=r1[p],r2[p]
   if (a>=0 and w1[p]>0 and result[a]) or (b>=0 and w2[p]>0 and result[b]):result[p]=True
  return result
 ancestors=upstream(order,*[arrays[k].ravel() for k in ('r1','r2','w1','w2')],analysis.ravel()).reshape(z.shape)
 flow=dict(seeds_forced=0,blocks=blocks,graph_seconds=graph_seconds,total_area_km2=total,terminal_area_km2=terminal_total,
  locator_internal_pits=int(np.sum(analysis&terminal&~edge)),whole_frame_internal_pits=int(np.sum(terminal&~edge)),
  locator_upstream_cells=int(ancestors.sum()),locator_ancestors_on_frame_edge=int(np.sum(ancestors&edge)),
  physical_anchor_actual_d8_receiver=int(arrays['d8'][ay,ax]),physical_anchor_dinf_receivers=[int(arrays[k][ay,ax]) for k in ('r1','r2')],
  physical_anchor_dinf_weights=[float(arrays[k][ay,ax]) for k in ('w1','w2')],
  limitations=['Raw bed only; no routing fill or forced outlet was used.',
   'Frame-edge terminations are not certified receiving waters; opposite banks and external flows remain to be qualified.',
   'No assertion that the whole parent must flow through the smaller accepted pilot outlet.'])
 del order,ancestors,acc,terminal,edge
 graph_files={key:dict(path=str(out/(key+'.npy')),sha256=sha(out/(key+'.npy')),bytes=(out/(key+'.npy')).stat().st_size) for key in arrays}
 arrays.clear()
 print(json.dumps(flow),flush=True)
 # Reuse the earlier rotation-aligned height-correlation diagnostic, now map
 # each sampled scalar back onto its actual common source footprint. Remove
 # a plane for the organization diagnostic so a regional tilt cannot hide a
 # repeated valley. These are descriptive observations, not acceptance scores.
 with np.load(src/'source_context.npz') as d:owner=d['context_owner']
 turns=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
 lat,_=g.latlon(np.arange(h),np.zeros(h));dy,dx=g.nt.step_km(lat);dy=float(np.max(np.asarray(dy)))*1000
 dx=np.broadcast_to(dx,lat.shape)*1000;pair_rows=[];pair_arrays={}
 def placed_on_source(p,sy,sx):
  oy,ox=p['source_window_yx'];cy,cx=p['centre_yx'];y0,y1,x0,x1=p['bbox_yxyx']
  source=np.stack(((sx-ox)*25.-239*25./2.,-(sy-oy)*25.+239*25./2.),axis=-1)
  xy=source@turns[p['quarter_turn']];ty=cy-xy[...,1]/dy
  tx=cx+xy[...,0]/np.interp(ty,np.arange(h),dx)
  coords=np.array((ty-y0,tx-x0));sl=np.s_[y0:y1,x0:x1]
  inside=ndimage.minimum_filter((owner[sl]==p['unit_id']).astype(np.uint8),size=3,mode='constant',cval=0)
  good=ndimage.map_coordinates(inside,coords,order=0,mode='constant',cval=0)>0
  values=ndimage.map_coordinates(z[sl],coords,order=1,mode='constant',cval=np.nan,prefilter=False)
  return values,good&np.isfinite(values)
 for ident in r['reference_ids']:
  group=[p for p in ctx['placements'] if p['reference_id']==ident];pairs=[]
  for p,q in itertools.combinations(group,2):
   py,px=p['source_window_yx'];qy,qx=q['source_window_yx'];y0=max(py,qy)+2;y1=min(py,qy)+238;x0=max(px,qx)+2;x1=min(px,qx)+238
   if y1>y0 and x1>x0:pairs.append(((y1-y0)*(x1-x0),p['unit_id'],q['unit_id'],y0,y1,x0,x1))
  candidates=[]
  for _,i,j,y0,y1,x0,x1 in sorted(pairs,reverse=True)[:5]:
   sy,sx=np.meshgrid(np.arange(y0,y1),np.arange(x0,x1),indexing='ij')
   first,ma=placed_on_source(ctx['placements'][i-1],sy,sx);second,mb=placed_on_source(ctx['placements'][j-1],sy,sx);mask=ma&mb
   if mask.sum()<64:continue
   a=first[mask];b=second[mask];design=np.column_stack((np.ones(len(a)),sx[mask]-sx[mask].mean(),sy[mask]-sy[mask].mean()))
   aa=a-design@np.linalg.lstsq(design,a,rcond=None)[0];bb=b-design@np.linalg.lstsq(design,b,rcond=None)[0]
   if min(np.std(aa),np.std(bb))<1e-9:continue
   row=dict(reference_id=ident,first_unit=i,second_unit=j,source_overlap_box_yxyx=[y0,y1,x0,x1],supported_samples=int(mask.sum()),
    height_correlation=float(np.corrcoef(a,b)[0,1]),plane_removed_correlation=float(np.corrcoef(aa,bb)[0,1]),
    plane_removed_difference_rms_m=float(np.sqrt(np.mean((aa-bb)**2))),first_relief_rms_m=float(np.std(aa)),
    comparison='Same source coordinates, physical rigid transforms inverted; bilinear scalar readback; one-cell ownership margin.')
   candidates.append((row,first,second,mask))
  if not candidates:pair_rows.append(dict(reference_id=ident,status='INSUFFICIENT_COMMON_OWNED_SUPPORT'));continue
  row,first,second,mask=max(candidates,key=lambda t:t[0]['plane_removed_correlation']);row['candidate_pairs_measured']=len(candidates);pair_rows.append(row)
  pair_arrays.update({ident+'_first':first,ident+'_second':second,ident+'_mask':mask})
 with (out/'repetition_samples.npz').open('xb') as f:np.savez_compressed(f,**pair_arrays);f.flush();os.fsync(f.fileno())
 ledger=read(ev/'repair25_approved_cycle_20261101.json');accepted=ledger['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
 report=dict(status='INDEPENDENT_PLACEMENT_READBACK_NOT_TERRAIN_ADMISSION',source_directory=str(src),seed_sha256=r['seed_sha256'],
  samples_checked=len(manifest['samples']),translation_reconstruction_max_m=translation_error,physical_anchor_exact=True,frame_cells=z.size,
  below_floor_cells=below,actual_raw_flow=flow,graph_files=graph_files,repetition_pairs=pair_rows,
  repetition_samples_sha256=sha(out/'repetition_samples.npz'),source_use=ctx['source_spatial_uses'],comparisons=r['comparisons'],
  accepted_pilot_unchanged=True,source_contributor_mask_adopted=False,layouts=0,terrain_attempts=0,
  limitations=['Initial source detail is separate from complete natural banks, connected fit, final novelty and terrain acceptance.',
   'Repetition measurements inspect five largest overlapping-source pairs per reference, not an exhaustive no-copy proof.',
   'All source height, DTM/DSM, land-cover and datum limitations remain.'])
 write('READBACK.json',report)
 runpy.run_path(str(root/'v3_new_world/modeling/scripts/_s12_patchers/make_earth_source_inspection_v47.py'))
 subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v47','--production-placement',str(src),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
 print('independent placement readback and view ready',flush=True)
