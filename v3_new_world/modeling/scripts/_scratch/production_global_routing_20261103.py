"""Persist existing block routes and verify global accumulation on saved terrain.
REUSE CHECK: integrity13/E7 kernels and NumPy NPY maps; no new routing algorithm.
Global sort remains resident; disk maps are not a claimed external-memory sort.
"""
from pathlib import Path
import os,json,hashlib,contextlib,time
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'production_global_routing_20261103';work=ev/'_w_pgacc_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
import l3_drainage_integrity_v13 as I
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 accepted=read(ev/'repair25_approved_cycle_20261101.json')['profile_repair_review'];src=root/accepted['surface'];assert sha(src)==accepted['surface_sha256']
 with np.load(src) as d:z=d['height_m']
 h,w=z.shape;n=z.size;ar=read(ev/'holistic_alignment_20261102/READBACK.json');g=G.sheet_geom('lp',frame=ar['frame']);seed=np.zeros(z.shape,bool);seed[tuple(ar['anchor_yx'])]=True
 provider=lambda a,b,c,d:g.geom_grid(np.arange(a,b),np.arange(c,d))
 arrays={}
 for key,dtype in (('d8','int32'),('r1','int32'),('r2','int32'),('w1','float64'),('w2','float64'),('area','float64'),('acc','float64')):
  arrays[key]=np.lib.format.open_memmap(out/(key+'.npy'),mode='w+',dtype=dtype,shape=z.shape)
 start=time.perf_counter();blocks=0
 for box,d8,dinf in I.iter_raw_route_blocks(z,seed,provider,(384,640)):
  a,b,c,d=box;sl=np.s_[a:b,c:d];arrays['d8'][sl]=d8
  for key,v in zip(('r1','r2','w1','w2'),dinf[:4]):arrays[key][sl]=v
  arrays['area'][sl]=provider(a,b,c,d)['area_km2'];blocks+=1
  for q,weight in zip(dinf[:2],dinf[2:4]):
   active=(q>=0)&(weight>0);assert np.all(z[sl][active]>z.ravel()[q[active]])
 graph_seconds=time.perf_counter()-start
 for a in arrays.values():a.flush()
 # Force durable close/reopen and SHA records, then accumulate using unchanged E7.
 del a;arrays.clear()
 for key in ('d8','r1','r2','w1','w2','area','acc'):
  with (out/(key+'.npy')).open('r+b') as f:f.flush();os.fsync(f.fileno())
  arrays[key]=np.load(out/(key+'.npy'),mmap_mode='r+' if key=='acc' else 'r')
 start=time.perf_counter();order=np.argsort(z.ravel(),kind='stable');sort_seconds=time.perf_counter()-start
 acc=arrays['acc'].ravel();acc[:]=0;kernel=njit(cache=False)(E.accumulate_area_dinf.py_func)
 start=time.perf_counter();kernel(order,*[arrays[k].ravel() for k in ('r1','r2','w1','w2','area')],acc);mapped_seconds=time.perf_counter()-start;arrays['acc'].flush()
 memory=[np.array(arrays[k].ravel()) for k in ('r1','r2','w1','w2','area')];expected=np.zeros(n)
 start=time.perf_counter();kernel(order,*memory,expected);resident_seconds=time.perf_counter()-start;assert np.array_equal(acc,expected)
 terminal=(arrays['r1'].ravel()<0)&(arrays['r2'].ravel()<0);total=float(arrays['area'].sum());terminal_total=float(acc[terminal].sum());assert np.isclose(total,terminal_total,rtol=1e-11)
 assert sha(src)==accepted['surface_sha256']
 files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in out.glob('*.npy')}
 # Registration diagnosis only: a new rectangular frame has a different x lattice.
 inventory=read(ev/'production_geography_inventory_20261103/READBACK.json')
 registration=[dict(id=row['id'],proposed_dlon=row['fine_frame_geometry_only']['dlon_deg'],accepted_dlon=ar['frame']['dlon_deg'],
  same_x_spacing=bool(row['fine_frame_geometry_only']['dlon_deg']==ar['frame']['dlon_deg'])) for row in inventory['scopes']]
 with np.load(ev/'production_geography_review_20261103/native_inventory.npz') as d:
  from scipy import ndimage
  path=d['receiving_path_yx']-d['origin_yx'];pm=np.zeros(d['height_m'].shape,bool);pm[tuple(path.T)]=True
  near=ndimage.binary_dilation(pm,np.ones((3,3)))&d['protect'];py,px=np.nonzero(near)
  controls=[dict(native_yx=(np.array([y,x])+d['origin_yx']).tolist(),legacy_bits=int(d['legacy_protection_bits'][y,x]),outlet=bool(d['outlets'][y,x]),
   district=int(d['district'][y,x]),instance=int(d['instance'][y,x])) for y,x in zip(py,px)]
 report=dict(status='DISK_GRAPH_AND_GLOBAL_ACCUMULATION_PASS_NOT_FULL_PRODUCTION',shape=[h,w],cells=n,blocks=blocks,accepted_surface_sha256=sha(src),graph_seconds=graph_seconds,
  sort_seconds=sort_seconds,mapped_accumulation_seconds=mapped_seconds,resident_accumulation_seconds=resident_seconds,exact_resident_comparison=True,
  total_area_km2=total,terminal_area_km2=terminal_total,durable_arrays=files,resident_sort_index_bytes=order.nbytes,layouts=0,terrain_attempts=0,
  expanded_grid_registration=registration,protected_full_raw_route_neighbors=controls,
  limitations=['Height and sort index remain resident; OS can cache mapped pages. This is not proof of constant resident memory.',
  'Graph partition invariance was independently proved earlier; this check adds durable storage and exact global accumulation.',
  'No natural bank/profile completeness, larger extent, full solver or chain release certified.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)

